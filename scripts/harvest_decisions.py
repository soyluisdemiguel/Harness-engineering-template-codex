#!/usr/bin/env python3

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path

try:
    from doc_tooling import REPO_ROOT, parse_frontmatter, read_text
except ModuleNotFoundError:  # pragma: no cover
    from scripts.doc_tooling import REPO_ROOT, parse_frontmatter, read_text


FINAL_STATUS_RE = re.compile(r"^- Final status:\s*`?([^`]+)`?\s*$", re.MULTILINE)
VALIDATION_RE = re.compile(r"^- Validation evidence:\s*`?([^`]+)`?\s*$", re.MULTILINE)


@dataclass(frozen=True)
class DecisionRow:
    plan: str
    branch: str
    status: str
    validation_evidence: str
    closed_at: str


def discover_completed_plans() -> list[Path]:
    return sorted(
        path
        for path in (REPO_ROOT / "docs/exec-plans/completed").glob("*.md")
        if path.name != "README.md"
    )


def parse_plan(path: Path) -> DecisionRow:
    text = read_text(path)
    metadata, _ = parse_frontmatter(text)
    status_match = FINAL_STATUS_RE.search(text)
    validation_match = VALIDATION_RE.search(text)
    status = status_match.group(1).strip() if status_match else metadata.get("Status", "Unknown")
    validation = (
        validation_match.group(1).strip()
        if validation_match
        else "Not specified"
    )
    return DecisionRow(
        plan=path.name,
        branch=metadata.get("Branch", "Unknown"),
        status=status,
        validation_evidence=validation,
        closed_at=metadata.get("Closed At", "Unknown"),
    )


def render(rows: list[DecisionRow]) -> str:
    lines = [
        "<!-- GENERATED DOCUMENT -->",
        "<!-- Do not edit manually. -->",
        "<!-- Source command: python3 scripts/harvest_decisions.py --write -->",
        "",
        "# Decision Log",
        "",
        "This file summarizes outcomes from completed execution plans.",
        "",
        "| Plan | Branch | Final Status | Closed At | Validation Evidence |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        lines.append(
            f"| [{row.plan}](../exec-plans/completed/{row.plan}) | `{row.branch}` | {row.status} | {row.closed_at} | {row.validation_evidence} |"
        )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Harvest decisions from completed exec plans.")
    parser.add_argument("--write", action="store_true", help="Write report to docs/generated/decision-log.md")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    rows = [parse_plan(path) for path in discover_completed_plans()]
    output = render(rows)
    if args.write:
        out_path = REPO_ROOT / "docs/generated/decision-log.md"
        out_path.write_text(output, encoding="utf-8")
        print(f"Wrote {out_path.relative_to(REPO_ROOT)}")
    else:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
