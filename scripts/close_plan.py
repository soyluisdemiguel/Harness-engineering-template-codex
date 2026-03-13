#!/usr/bin/env python3

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from doc_tooling import (
    REPO_ROOT,
    append_debt_row,
    now_strings,
    parse_frontmatter,
    read_text,
    replace_frontmatter,
    replace_text_across_markdown,
    update_last_reviewed,
    write_text,
)


STATUS_MAP = {
    "completed": "Completed",
    "cancelled": "Cancelled",
    "superseded": "Superseded",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Close an active exec plan, move it to completed, and update links.",
    )
    parser.add_argument(
        "--plan",
        required=True,
        help="Path to an active plan, relative to the repo root.",
    )
    parser.add_argument(
        "--status",
        choices=tuple(STATUS_MAP),
        default="completed",
        help="Closing status for the plan.",
    )
    parser.add_argument(
        "--validation-evidence",
        default="Validated with python3 scripts/validate_docs.py",
        help="Short note stored in the plan outcome section.",
    )
    parser.add_argument(
        "--debt-title",
        help="Optional debt title to append to docs/exec-plans/tech-debt-tracker.md.",
    )
    parser.add_argument("--debt-why", help="Why the debt exists.")
    parser.add_argument("--debt-impact", help="User or ops impact.")
    parser.add_argument("--debt-priority", default="Medium", help="Debt priority.")
    parser.add_argument("--debt-owner", default="Engineering", help="Debt owner.")
    parser.add_argument("--debt-resolution", help="Expected resolution path.")
    return parser.parse_args()


def update_outcome_section(text: str, final_status: str, validation_evidence: str, follow_up_debt: str) -> str:
    replacements = {
        r"^- Final status: .*?$": f"- Final status: `{final_status}`",
        r"^- Validation evidence: .*?$": f"- Validation evidence: `{validation_evidence}`",
        r"^- Follow-up debt: .*?$": f"- Follow-up debt: `{follow_up_debt}`",
    }
    for pattern, replacement in replacements.items():
        text, count = re.subn(pattern, replacement, text, flags=re.MULTILINE)
        if count == 0:
            text = text.rstrip() + "\n" + replacement + "\n"
    return text


def main() -> int:
    args = parse_args()
    if args.debt_title:
        required_debt_fields = [args.debt_why, args.debt_impact, args.debt_resolution]
        if any(value is None for value in required_debt_fields):
            raise SystemExit(
                "--debt-title requires --debt-why, --debt-impact, and --debt-resolution."
            )

    active_path = REPO_ROOT / args.plan
    if not active_path.is_file():
        raise SystemExit(f"Active plan not found: {active_path}")
    if active_path.parent.name != "active":
        raise SystemExit("close_plan.py only accepts plans from docs/exec-plans/active.")

    completed_path = active_path.parent.parent / "completed" / active_path.name
    if completed_path.exists():
        raise SystemExit(f"Completed plan already exists: {completed_path}")
    today, timestamp = now_strings()
    final_status = STATUS_MAP[args.status]

    original_text = read_text(active_path)
    metadata, _ = parse_frontmatter(original_text)
    metadata["Status"] = final_status
    metadata["Last Reviewed"] = today
    metadata["Closed At"] = timestamp

    follow_up_debt = args.debt_title or "None"
    updated_text = replace_frontmatter(original_text, metadata)
    updated_text = update_outcome_section(
        updated_text,
        final_status=final_status,
        validation_evidence=args.validation_evidence,
        follow_up_debt=follow_up_debt,
    )

    write_text(completed_path, updated_text)
    active_path.unlink()

    old_fragment = f"exec-plans/active/{active_path.name}"
    new_fragment = f"exec-plans/completed/{active_path.name}"
    changed_paths = replace_text_across_markdown(old_fragment, new_fragment, REPO_ROOT)
    for path in changed_paths:
        if path.suffix == ".md":
            update_last_reviewed(path, today)

    if args.debt_title:
        append_debt_row(
            REPO_ROOT / "docs/exec-plans/tech-debt-tracker.md",
            debt=args.debt_title,
            why_it_exists=args.debt_why,
            impact=args.debt_impact,
            priority=args.debt_priority,
            owner=args.debt_owner,
            resolution_path=args.debt_resolution,
            linked_plan=f"[{active_path.name}](completed/{active_path.name})",
        )
        update_last_reviewed(REPO_ROOT / "docs/exec-plans/tech-debt-tracker.md", today)

    print(f"Closed plan: {completed_path.relative_to(REPO_ROOT)}")
    if changed_paths:
        print("Updated references in:")
        for path in changed_paths:
            print(f"- {path.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ValueError as exc:
        sys.stderr.write(str(exc) + "\n")
        raise
