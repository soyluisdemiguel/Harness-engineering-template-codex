#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


DEFAULT_REPO_ROOT = Path(__file__).resolve().parents[1]


class BootstrapError(RuntimeError):
    pass


def run_git(repo_root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=False,
    )


def git_value(repo_root: Path, *args: str) -> str:
    completed = run_git(repo_root, *args)
    if completed.returncode != 0:
        detail = completed.stderr.strip() or completed.stdout.strip() or "git command failed"
        raise BootstrapError(detail)
    return completed.stdout.strip()


def collect_repository_state(
    repo_root: Path,
    *,
    expect_name: str | None = None,
) -> dict[str, Any]:
    try:
        resolved_root = repo_root.expanduser().resolve(strict=True)
    except FileNotFoundError as exc:
        raise BootstrapError(f"repository root not found: {repo_root}") from exc

    top_level_text = git_value(resolved_root, "rev-parse", "--show-toplevel")
    if not top_level_text:
        raise BootstrapError("git rev-parse returned no repository root")

    top_level = Path(top_level_text).resolve(strict=True)
    if top_level != resolved_root:
        raise BootstrapError(
            f"wrong repository root: expected {resolved_root}, git reported {top_level}"
        )
    if expect_name and resolved_root.name.casefold() != expect_name.casefold():
        raise BootstrapError(
            f"repository name mismatch: expected {expect_name}, got {resolved_root.name}"
        )

    branch = git_value(resolved_root, "branch", "--show-current") or "(detached)"
    head_sha = git_value(resolved_root, "rev-parse", "HEAD")
    status = git_value(resolved_root, "status", "--short", "--branch").splitlines()
    dirty = bool(git_value(resolved_root, "status", "--porcelain=v1"))
    gh_path = shutil.which("gh")

    return {
        "repo_root": str(resolved_root),
        "branch": branch,
        "head_sha": head_sha,
        "dirty": dirty,
        "status": status,
        "gh_available": gh_path is not None,
        "gh_path": gh_path,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Verify exact repository context before Codex performs mutations.",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=DEFAULT_REPO_ROOT,
        help="Exact repository root. Defaults to the parent of this script directory.",
    )
    parser.add_argument(
        "--expect-name",
        help="Optional exact repository directory name.",
    )
    parser.add_argument(
        "--require-clean",
        action="store_true",
        help="Return a blocked exit status when tracked or untracked changes exist.",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON.")
    return parser.parse_args()


def print_text(state: dict[str, Any]) -> None:
    print("Repository preflight: READY")
    print(f"- root: {state['repo_root']}")
    print(f"- branch: {state['branch']}")
    print(f"- HEAD: {state['head_sha']}")
    print(f"- dirty: {str(state['dirty']).lower()}")
    print(f"- gh_available: {str(state['gh_available']).lower()}")
    print("- status:")
    for line in state["status"]:
        print(f"  {line}")


def main() -> int:
    args = parse_args()
    try:
        state = collect_repository_state(args.repo_root, expect_name=args.expect_name)
    except BootstrapError as exc:
        print(f"Repository preflight: BLOCKED ({exc})", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(state, indent=2, sort_keys=True))
    else:
        print_text(state)

    if args.require_clean and state["dirty"]:
        print("Repository preflight: BLOCKED (worktree_not_clean)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
