#!/usr/bin/env python3

from __future__ import annotations

import argparse
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Bootstrap WORKFLOW.md placeholders for a concrete repository setup.",
    )
    parser.add_argument("--repo-owner", required=True)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--project-owner")
    parser.add_argument("--project-number", required=True)
    parser.add_argument("--status-field", default="Status")
    parser.add_argument("--source-repo-url", required=True)
    parser.add_argument("--workspace-root", default="$SYMPHONY_WORKSPACE_ROOT")
    parser.add_argument("--codex-bin", default="$CODEX_BIN")
    parser.add_argument("--write", action="store_true", help="Persist changes to WORKFLOW.md")
    return parser.parse_args()


def bootstrap_workflow_text(
    text: str,
    *,
    repo_owner: str,
    repo: str,
    project_owner: str,
    project_number: str,
    status_field: str,
    source_repo_url: str,
    workspace_root: str,
    codex_bin: str,
) -> str:
    replacements = {
        '"REPLACE_WITH_GITHUB_OWNER"': f'"{repo_owner}"',
        '"REPLACE_WITH_GITHUB_REPO"': f'"{repo}"',
        '"REPLACE_WITH_GITHUB_PROJECT_OWNER_OR_OWNER"': f'"{project_owner}"',
        '"REPLACE_WITH_GITHUB_PROJECT_NUMBER"': f'"{project_number}"',
        "$SYMPHONY_WORKSPACE_ROOT": workspace_root,
        '$SOURCE_REPO_URL': source_repo_url,
        '$CODEX_BIN': codex_bin,
        'status_field: "Status"': f'status_field: "{status_field}"',
    }
    updated = text
    for old, new in replacements.items():
        updated = updated.replace(old, new)
    return updated


def main() -> int:
    args = parse_args()
    workflow_path = REPO_ROOT / "WORKFLOW.md"
    text = workflow_path.read_text(encoding="utf-8")
    updated = bootstrap_workflow_text(
        text,
        repo_owner=args.repo_owner,
        repo=args.repo,
        project_owner=args.project_owner or args.repo_owner,
        project_number=args.project_number,
        status_field=args.status_field,
        source_repo_url=args.source_repo_url,
        workspace_root=args.workspace_root,
        codex_bin=args.codex_bin,
    )
    if args.write:
        workflow_path.write_text(updated, encoding="utf-8")
        print(f"Updated {workflow_path.relative_to(REPO_ROOT)}")
    else:
        print(updated)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
