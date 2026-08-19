#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from urllib import error, parse, request

try:
    from doc_tooling import REPO_ROOT, parse_frontmatter, read_text
except ModuleNotFoundError:  # pragma: no cover
    from scripts.doc_tooling import REPO_ROOT, parse_frontmatter, read_text


GOVERNED_DOC_MAX_AGE_DAYS = 180
ACTIVE_PLAN_MAX_AGE_DAYS = 14
TEXT_DOC_SUFFIXES = {".md"}


@dataclass(frozen=True)
class FreshnessEntry:
    path: str
    age_days: int
    max_age_days: int
    stale: bool


def list_governed_docs(repo_root: Path) -> list[str]:
    docs = ["AGENTS.md", "ARCHITECTURE.md"]
    for path in sorted((repo_root / "docs").rglob("*")):
        if not path.is_file():
            continue
        if path.name.startswith("."):
            continue
        if path.suffix not in TEXT_DOC_SUFFIXES:
            continue
        relative = path.relative_to(repo_root).as_posix()
        if relative.startswith("docs/generated/"):
            continue
        docs.append(relative)
    return sorted(set(docs))


def compute_freshness(repo_root: Path, today: date) -> tuple[list[FreshnessEntry], list[str]]:
    entries: list[FreshnessEntry] = []
    errors: list[str] = []
    for relative in list_governed_docs(repo_root):
        try:
            metadata, _ = parse_frontmatter(read_text(repo_root / relative))
        except ValueError as exc:
            errors.append(f"{relative}: {exc}")
            continue

        reviewed_raw = metadata.get("Last Reviewed")
        if not reviewed_raw:
            errors.append(f"{relative}: missing Last Reviewed")
            continue

        try:
            reviewed_on = datetime.strptime(reviewed_raw, "%Y-%m-%d").date()
        except ValueError:
            errors.append(f"{relative}: invalid Last Reviewed `{reviewed_raw}`")
            continue

        max_age = GOVERNED_DOC_MAX_AGE_DAYS
        if relative.startswith("docs/exec-plans/active/") and relative != "docs/exec-plans/active/README.md":
            max_age = ACTIVE_PLAN_MAX_AGE_DAYS
        age_days = (today - reviewed_on).days
        entries.append(
            FreshnessEntry(
                path=relative,
                age_days=age_days,
                max_age_days=max_age,
                stale=age_days > max_age,
            )
        )
    return entries, errors


def render_report(entries: list[FreshnessEntry], errors: list[str], today: date) -> str:
    stale_entries = [entry for entry in entries if entry.stale]
    lines = [
        "<!-- GENERATED DOCUMENT -->",
        "<!-- Do not edit manually. -->",
        "<!-- Source command: python3 scripts/report_doc_freshness.py --write-report -->",
        "",
        "# Documentation Freshness Report",
        "",
        f"Generated on: {today.isoformat()}",
        "",
        f"Stale docs: {len(stale_entries)}",
        f"Fresh docs: {len(entries) - len(stale_entries)}",
        f"Metadata errors: {len(errors)}",
        "",
        "| Path | Age (days) | Max Age | Status |",
        "| --- | --- | --- | --- |",
    ]
    for entry in sorted(entries, key=lambda item: (not item.stale, item.age_days), reverse=True):
        status = "STALE" if entry.stale else "OK"
        lines.append(f"| {entry.path} | {entry.age_days} | {entry.max_age_days} | {status} |")
    if errors:
        lines.extend(["", "## Metadata Errors", ""])
        lines.extend([f"- {err}" for err in errors])
    return "\n".join(lines) + "\n"


def github_request(url: str, token: str, *, method: str = "GET", body: dict | None = None) -> dict | list:
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "harness-doc-freshness-reporter",
    }
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
    req = request.Request(url, data=data, method=method, headers=headers)
    try:
        with request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except error.HTTPError as exc:  # pragma: no cover - network path
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API error {exc.code}: {detail}") from exc


def ensure_issue(
    *,
    token: str,
    repo_owner: str,
    repo: str,
    title: str,
    body: str,
) -> int:
    list_url = f"https://api.github.com/repos/{repo_owner}/{repo}/issues?state=open&per_page=100"
    issues = github_request(list_url, token)
    assert isinstance(issues, list)
    for issue in issues:
        if issue.get("title") == title:
            return int(issue["number"])

    create_url = f"https://api.github.com/repos/{repo_owner}/{repo}/issues"
    created = github_request(create_url, token, method="POST", body={"title": title, "body": body})
    assert isinstance(created, dict)
    return int(created["number"])


def attach_issue_to_project(
    *,
    issue_number: int,
    repo_owner: str,
    repo: str,
    project_number: int,
    status: str,
) -> None:
    subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts/github_project_sync.py"),
            "ensure-item",
            "--repo-owner",
            repo_owner,
            "--repo",
            repo,
            "--project-number",
            str(project_number),
            "--issue",
            str(issue_number),
        ],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts/github_project_sync.py"),
            "set-status",
            "--repo-owner",
            repo_owner,
            "--repo",
            repo,
            "--project-number",
            str(project_number),
            "--issue",
            str(issue_number),
            "--status",
            status,
        ],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate documentation freshness report and optional GitHub issue.")
    parser.add_argument(
        "--write-report",
        action="store_true",
        help="Write report to docs/generated/doc-freshness-report.md",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument("--create-issue", action="store_true", help="Create or reuse a GitHub issue for stale docs.")
    parser.add_argument("--repo-owner", help="GitHub repo owner for issue creation.")
    parser.add_argument("--repo", help="GitHub repo name for issue creation.")
    parser.add_argument(
        "--project-number",
        type=int,
        default=6,
        help="GitHub Project number to attach freshness issue (default: 6).",
    )
    parser.add_argument(
        "--project-status",
        default="Todo",
        help="Target project status when attaching issue (default: Todo).",
    )
    parser.add_argument("--token", help="GitHub token. Defaults to GITHUB_TOKEN env var.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    today = date.today()
    entries, errors = compute_freshness(REPO_ROOT, today)
    stale_entries = [entry for entry in entries if entry.stale]
    report = render_report(entries, errors, today)
    issue_number: int | None = None

    if args.write_report:
        out_path = REPO_ROOT / "docs/generated/doc-freshness-report.md"
        out_path.write_text(report, encoding="utf-8")

    if args.create_issue and stale_entries:
        token = (args.token or "") or os.environ.get("GITHUB_TOKEN", "")
        repo_owner = (args.repo_owner or "").strip()
        repo = (args.repo or "").strip()
        if not token:
            raise SystemExit("--create-issue requires --token or GITHUB_TOKEN.")
        if not repo_owner or not repo:
            raise SystemExit("--create-issue requires --repo-owner and --repo.")
        title = f"[Docs Freshness] stale docs {today.isoformat()}"
        body_lines = [
            "Automated freshness report detected stale governed docs.",
            "",
            f"Stale docs: {len(stale_entries)}",
            "",
            "Top stale docs:",
        ]
        for entry in sorted(stale_entries, key=lambda item: item.age_days, reverse=True)[:10]:
            body_lines.append(f"- `{entry.path}` ({entry.age_days} days, max {entry.max_age_days})")
        issue_number = ensure_issue(
            token=token,
            repo_owner=repo_owner,
            repo=repo,
            title=title,
            body="\n".join(body_lines),
        )
        attach_issue_to_project(
            issue_number=issue_number,
            repo_owner=repo_owner,
            repo=repo,
            project_number=args.project_number,
            status=args.project_status,
        )

    payload = {
        "generated_on": today.isoformat(),
        "total_docs": len(entries),
        "stale_docs": len(stale_entries),
        "metadata_errors": len(errors),
        "issue_number": issue_number,
    }

    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(f"Docs freshness report: {len(stale_entries)} stale / {len(entries)} total.")
        if errors:
            print(f"Metadata errors: {len(errors)}")
        if issue_number is not None:
            print(f"Freshness issue attached to project: #{issue_number}")

    return 1 if stale_entries or errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
