#!/usr/bin/env python3

from __future__ import annotations

import re
import subprocess
from datetime import datetime
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n?", re.DOTALL)
LOCAL_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        raise ValueError("missing leading frontmatter block")

    metadata: dict[str, str] = {}
    for raw_line in match.group(1).splitlines():
        if not raw_line.strip():
            continue
        if ":" not in raw_line:
            raise ValueError(f"malformed metadata line `{raw_line}`")
        key, value = raw_line.split(":", 1)
        metadata[key.strip()] = value.strip()

    body = text[match.end() :].lstrip("\n")
    return metadata, body


def build_frontmatter(metadata: dict[str, str]) -> str:
    lines = [f"{key}: {value}" for key, value in metadata.items()]
    return "---\n" + "\n".join(lines) + "\n---\n\n"


def replace_frontmatter(text: str, metadata: dict[str, str]) -> str:
    _, body = parse_frontmatter(text)
    return build_frontmatter(metadata) + body.rstrip() + "\n"


def update_last_reviewed(path: Path, today: str) -> bool:
    text = read_text(path)
    try:
        metadata, _ = parse_frontmatter(text)
    except ValueError:
        return False
    if metadata.get("Last Reviewed") == today:
        return False
    metadata["Last Reviewed"] = today
    write_text(path, replace_frontmatter(text, metadata))
    return True


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "workstream"


def now_strings() -> tuple[str, str]:
    now = datetime.now()
    return now.strftime("%Y-%m-%d"), now.strftime("%Y-%m-%d %H:%M")


def git_current_branch(repo_root: Path = REPO_ROOT) -> str:
    result = subprocess.run(
        ["git", "branch", "--show-current"],
        cwd=repo_root,
        check=True,
        text=True,
        capture_output=True,
    )
    return result.stdout.strip()


def git_is_clean(repo_root: Path = REPO_ROOT) -> bool:
    result = subprocess.run(
        ["git", "status", "--short"],
        cwd=repo_root,
        check=True,
        text=True,
        capture_output=True,
    )
    return not result.stdout.strip()


def git_branch_exists(branch: str, repo_root: Path = REPO_ROOT) -> bool:
    result = subprocess.run(
        ["git", "show-ref", "--verify", "--quiet", f"refs/heads/{branch}"],
        cwd=repo_root,
        check=False,
        text=True,
        capture_output=True,
    )
    return result.returncode == 0


def insert_markdown_table_row(index_path: Path, row: str, key: str, match_text: str | None = None) -> bool:
    text = read_text(index_path)
    row_match = match_text or f"[{key}]({key})"
    if row_match in text:
        return False

    lines = text.splitlines()
    last_table_line = None
    for line_number, line in enumerate(lines):
        if line.startswith("|"):
            last_table_line = line_number

    if last_table_line is None:
        raise ValueError(f"{index_path}: could not find markdown table")

    lines.insert(last_table_line + 1, row)
    write_text(index_path, "\n".join(lines) + "\n")
    return True


def find_markdown_table_row(index_path: Path, key: str) -> str | None:
    row_link = f"[{key}]({key})"
    for line in read_text(index_path).splitlines():
        if line.startswith("|") and row_link in line:
            return line
    return None


def replace_text_across_markdown(old: str, new: str, repo_root: Path = REPO_ROOT) -> list[Path]:
    changed_paths: list[Path] = []
    for path in sorted(repo_root.rglob("*.md")):
        text = read_text(path)
        if old not in text:
            continue
        write_text(path, text.replace(old, new))
        changed_paths.append(path)
    return changed_paths


def append_debt_row(
    debt_path: Path,
    debt: str,
    why_it_exists: str,
    impact: str,
    priority: str,
    owner: str,
    resolution_path: str,
    linked_plan: str,
) -> None:
    row = (
        f"| {debt} | {why_it_exists} | {impact} | {priority} | "
        f"{owner} | {resolution_path} | {linked_plan} |"
    )
    insert_markdown_table_row(debt_path, row, debt, match_text=f"| {debt} |")
