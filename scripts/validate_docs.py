#!/usr/bin/env python3

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

from doc_tooling import (
    LOCAL_LINK_RE,
    REPO_ROOT,
    find_markdown_table_row,
    parse_frontmatter,
    read_text,
)


MAX_AGENTS_WORDS = 400
REVIEW_STALE_DAYS = 180
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TIMESTAMP_RE = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$")
ACTIVE_PLAN_FILE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-\d{4}-[a-z0-9-]+\.md$")
REQUIRED_METADATA_KEYS = {
    "Status",
    "Owner",
    "Last Reviewed",
    "Source of Truth For",
    "Related Docs",
}
STATIC_REQUIRED_FILES = [
    "AGENTS.md",
    "ARCHITECTURE.md",
    "docs/AGENT_PLAYBOOK.md",
    "docs/PLANS.md",
    "docs/DESIGN.md",
    "docs/FRONTEND.md",
    "docs/PRODUCT_SENSE.md",
    "docs/QUALITY_SCORE.md",
    "docs/RELIABILITY.md",
    "docs/SECURITY.md",
    "docs/DOC_GARDENING.md",
    "docs/design-docs/index.md",
    "docs/design-docs/core-beliefs.md",
    "docs/design-docs/template.md",
    "docs/product-specs/index.md",
    "docs/product-specs/template.md",
    "docs/exec-plans/active/README.md",
    "docs/exec-plans/completed/README.md",
    "docs/exec-plans/template.md",
    "docs/exec-plans/tech-debt-tracker.md",
    "docs/generated/db-schema.md",
    "docs/references/index.md",
    "docs/references/design-system-reference-llms.txt",
    "docs/references/nixpacks-llms.txt",
    "docs/references/uv-llms.txt",
    "scripts/create_workstream.py",
    "scripts/close_plan.py",
    "scripts/check_plan_branch_consistency.py",
    "scripts/codex_bootstrap.py",
    "scripts/doc_tooling.py",
    "scripts/validate_docs.py",
    ".github/workflows/docs-validation.yml",
    ".codex/skills/ponytail/SKILL.md",
]
STATIC_REQUIRED_DIRS = [
    "docs",
    "docs/design-docs",
    "docs/exec-plans",
    "docs/exec-plans/active",
    "docs/exec-plans/completed",
    "docs/generated",
    "docs/product-specs",
    "docs/references",
    "scripts",
    ".github/workflows",
]
STATIC_GOVERNED_DOCS = [
    "AGENTS.md",
    "ARCHITECTURE.md",
    "docs/AGENT_PLAYBOOK.md",
    "docs/PLANS.md",
    "docs/DESIGN.md",
    "docs/FRONTEND.md",
    "docs/PRODUCT_SENSE.md",
    "docs/QUALITY_SCORE.md",
    "docs/RELIABILITY.md",
    "docs/SECURITY.md",
    "docs/DOC_GARDENING.md",
    "docs/design-docs/index.md",
    "docs/design-docs/core-beliefs.md",
    "docs/design-docs/template.md",
    "docs/product-specs/index.md",
    "docs/product-specs/template.md",
    "docs/exec-plans/active/README.md",
    "docs/exec-plans/completed/README.md",
    "docs/exec-plans/template.md",
    "docs/exec-plans/tech-debt-tracker.md",
    "docs/references/index.md",
    "docs/references/design-system-reference-llms.txt",
    "docs/references/nixpacks-llms.txt",
    "docs/references/uv-llms.txt",
]
PLAN_REQUIRED_HEADINGS = [
    "## Summary",
    "## Goal and Success Criteria",
    "## Branch and Linked Docs",
    "## Out of Scope",
    "## Current State",
    "## Intended Implementation",
    "## Risks and Rollback",
    "## Verification Steps",
    "## Completion Plan",
    "## Outcome",
    "## Open Questions / Locked Assumptions",
]
PRODUCT_SPEC_REQUIRED_HEADINGS = [
    "## Summary",
    "## Problem",
    "## Target User",
    "## Jobs To Be Done / Use Cases",
    "## Scope",
    "## Non-Goals",
    "## Success Metrics",
    "## Delivery Plan",
    "## Validation Requirements",
]
DESIGN_DOC_REQUIRED_HEADINGS = [
    "## Summary",
    "## Goals",
    "## Non-Goals",
    "## Proposed Design",
    "## Risks",
    "## Acceptance Signals",
    "## Delivery Plan",
    "## Verification Strategy",
]
ACTIVE_PLAN_STATUSES = {"Planned", "In Progress", "Blocked"}
COMPLETED_PLAN_STATUSES = {"Completed", "Cancelled", "Superseded"}
SPECIAL_DESIGN_DOCS = {"core-beliefs.md", "template.md", "index.md", "plan-branch-consistency.md"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate documentation workflow integrity.")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat stale review dates as errors instead of warnings.",
    )
    return parser.parse_args()


def fail(message: str, errors: list[str]) -> None:
    errors.append(message)


def warn(message: str, warnings: list[str]) -> None:
    warnings.append(message)


def relative(path: Path) -> str:
    return str(path.relative_to(REPO_ROOT))


def discover_actual_specs() -> list[Path]:
    spec_dir = REPO_ROOT / "docs/product-specs"
    return sorted(
        path
        for path in spec_dir.glob("*.md")
        if path.name not in {"index.md", "template.md"}
    )


def discover_actual_design_docs() -> list[Path]:
    design_dir = REPO_ROOT / "docs/design-docs"
    return sorted(
        path
        for path in design_dir.glob("*.md")
        if path.name not in SPECIAL_DESIGN_DOCS
    )


def discover_active_plans() -> list[Path]:
    return sorted(
        path
        for path in (REPO_ROOT / "docs/exec-plans/active").glob("*.md")
        if path.name != "README.md"
    )


def discover_completed_plans() -> list[Path]:
    return sorted(
        path
        for path in (REPO_ROOT / "docs/exec-plans/completed").glob("*.md")
        if path.name != "README.md"
    )


def all_governed_docs() -> list[Path]:
    discovered = [
        *(REPO_ROOT / path for path in STATIC_GOVERNED_DOCS),
        *discover_actual_specs(),
        *discover_actual_design_docs(),
        *discover_active_plans(),
        *discover_completed_plans(),
    ]
    return sorted(dict.fromkeys(discovered))


def parse_frontmatter_file(path: Path, errors: list[str]) -> tuple[dict[str, str], str] | None:
    try:
        metadata, body = parse_frontmatter(read_text(path))
    except ValueError as exc:
        fail(f"{relative(path)}: {exc}", errors)
        return None

    missing = REQUIRED_METADATA_KEYS - set(metadata)
    if missing:
        fail(
            f"{relative(path)}: missing metadata keys {', '.join(sorted(missing))}",
            errors,
        )
    return metadata, body


def validate_date(value: str, label: str, path: Path, errors: list[str]) -> None:
    if not DATE_RE.match(value):
        fail(f"{relative(path)}: {label} must use YYYY-MM-DD", errors)
        return
    try:
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        fail(f"{relative(path)}: {label} is not a real calendar date", errors)


def validate_timestamp(value: str, label: str, path: Path, errors: list[str], allow_tbd: bool = False) -> None:
    if allow_tbd and value == "TBD":
        return
    if not TIMESTAMP_RE.match(value):
        fail(f"{relative(path)}: {label} must use YYYY-MM-DD HH:MM", errors)
        return
    try:
        datetime.strptime(value, "%Y-%m-%d %H:%M")
    except ValueError:
        fail(f"{relative(path)}: {label} is not a real timestamp", errors)


def validate_review_freshness(path: Path, metadata: dict[str, str], warnings: list[str], strict: bool, errors: list[str]) -> None:
    last_reviewed = metadata.get("Last Reviewed")
    if not last_reviewed or not DATE_RE.match(last_reviewed):
        return
    reviewed_on = datetime.strptime(last_reviewed, "%Y-%m-%d").date()
    age = (date.today() - reviewed_on).days
    if age <= REVIEW_STALE_DAYS:
        return
    message = f"{relative(path)}: Last Reviewed is stale at {age} days"
    if strict:
        fail(message, errors)
    else:
        warn(message, warnings)


def validate_required_headings(path: Path, body: str, headings: list[str], errors: list[str]) -> None:
    for heading in headings:
        if heading not in body:
            fail(f"{relative(path)}: missing required section `{heading}`", errors)


def validate_generated_doc(errors: list[str]) -> None:
    path = REPO_ROOT / "docs/generated/db-schema.md"
    text = read_text(path)
    if "Do not edit manually" not in text:
        fail("docs/generated/db-schema.md: missing manual edit warning", errors)
    if "Source command:" not in text:
        fail("docs/generated/db-schema.md: missing source command declaration", errors)
    if re.search(r"^(Status|Owner|Last Reviewed|Source of Truth For|Related Docs):", text, re.MULTILINE):
        fail(
            "docs/generated/db-schema.md: generated docs must not define manual metadata fields",
            errors,
        )


def check_required_paths(errors: list[str]) -> None:
    for relative_path in STATIC_REQUIRED_DIRS:
        if not (REPO_ROOT / relative_path).is_dir():
            fail(f"Missing required directory: {relative_path}", errors)
    for relative_path in STATIC_REQUIRED_FILES:
        if not (REPO_ROOT / relative_path).is_file():
            fail(f"Missing required file: {relative_path}", errors)


def check_agents_size(errors: list[str]) -> None:
    text = read_text(REPO_ROOT / "AGENTS.md")
    _, body = parse_frontmatter(text)
    words = re.findall(r"\b[\w`.-]+\b", body)
    if len(words) > MAX_AGENTS_WORDS:
        fail(
            f"AGENTS.md: too long at {len(words)} words; keep at or below {MAX_AGENTS_WORDS}",
            errors,
        )


def validate_index_rows(index_path: Path, docs: list[Path], metadata_by_path: dict[Path, dict[str, str]], errors: list[str]) -> None:
    for doc_path in docs:
        row = find_markdown_table_row(index_path, doc_path.name)
        if not row:
            fail(f"{relative(index_path)}: missing index row for {relative(doc_path)}", errors)
            continue

        branch = metadata_by_path[doc_path].get("Primary Branch")
        if branch and branch not in row:
            fail(
                f"{relative(index_path)}: row for {doc_path.name} does not show branch `{branch}`",
                errors,
            )
        plan_target = metadata_by_path[doc_path].get("Primary Plan")
        if plan_target and Path(plan_target).name not in row:
            fail(
                f"{relative(index_path)}: row for {doc_path.name} does not show linked plan `{Path(plan_target).name}`",
                errors,
            )


def split_related_docs(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def validate_related_docs(path: Path, metadata: dict[str, str], errors: list[str]) -> None:
    related_docs = split_related_docs(metadata.get("Related Docs", ""))
    for target in related_docs:
        if target in {"None", "TBD"}:
            continue
        resolved = (path.parent / target).resolve()
        if not resolved.exists():
            fail(f"{relative(path)}: Related Docs target does not exist -> {target}", errors)


def validate_workstream_doc(
    path: Path,
    metadata: dict[str, str],
    body: str,
    headings: list[str],
    errors: list[str],
) -> None:
    validate_required_headings(path, body, headings, errors)

    for key in ("Primary Branch", "Primary Plan"):
        if key not in metadata:
            fail(f"{relative(path)}: missing metadata key `{key}`", errors)

    plan_target = metadata.get("Primary Plan")
    if not plan_target:
        return

    resolved_plan = (path.parent / plan_target).resolve()
    if not resolved_plan.exists():
        fail(f"{relative(path)}: Primary Plan target does not exist -> {plan_target}", errors)
        return

    branch = metadata.get("Primary Branch", "")
    if branch and branch not in body:
        fail(
            f"{relative(path)}: delivery section must mention the primary branch `{branch}`",
            errors,
        )

    plan_data = parse_frontmatter_file(resolved_plan, errors)
    if not plan_data:
        return
    plan_metadata, _ = plan_data
    if plan_metadata.get("Branch") != branch:
        fail(
            f"{relative(path)}: Primary Branch `{branch}` does not match plan branch `{plan_metadata.get('Branch', '')}`",
            errors,
        )

    if Path(plan_target).name not in body:
        fail(
            f"{relative(path)}: document body must reference the linked plan `{Path(plan_target).name}`",
            errors,
        )

    linked_plan_fragment = "exec-plans/completed/" if "completed/" in plan_target else "exec-plans/active/"
    if linked_plan_fragment not in plan_target:
        fail(
            f"{relative(path)}: Primary Plan must point into docs/exec-plans/active or docs/exec-plans/completed",
            errors,
        )


def validate_plan(path: Path, metadata: dict[str, str], body: str, errors: list[str]) -> None:
    validate_required_headings(path, body, PLAN_REQUIRED_HEADINGS, errors)

    for key in ("Created At", "Started At", "Closed At", "Branch"):
        if key not in metadata:
            fail(f"{relative(path)}: missing metadata key `{key}`", errors)

    validate_timestamp(metadata.get("Created At", ""), "Created At", path, errors)
    validate_timestamp(metadata.get("Started At", ""), "Started At", path, errors)
    validate_related_docs(path, metadata, errors)

    if path.parent.name == "active":
        if not ACTIVE_PLAN_FILE_RE.match(path.name):
            fail(
                f"{relative(path)}: active plan filenames must use YYYY-MM-DD-HHMM-short-topic.md",
                errors,
            )
        if metadata.get("Status") not in ACTIVE_PLAN_STATUSES:
            fail(
                f"{relative(path)}: active plans must use status one of {sorted(ACTIVE_PLAN_STATUSES)}",
                errors,
            )
        if metadata.get("Closed At") != "TBD":
            fail(f"{relative(path)}: active plans must keep Closed At as TBD", errors)
    else:
        if metadata.get("Status") not in COMPLETED_PLAN_STATUSES:
            fail(
                f"{relative(path)}: completed plans must use status one of {sorted(COMPLETED_PLAN_STATUSES)}",
                errors,
            )
        validate_timestamp(metadata.get("Closed At", ""), "Closed At", path, errors)


def check_local_links(governed_docs: list[Path], errors: list[str]) -> None:
    doc_paths = governed_docs + [REPO_ROOT / "docs/generated/db-schema.md"]
    for path in doc_paths:
        text = read_text(path)
        for target in LOCAL_LINK_RE.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_path = target.split("#", 1)[0]
            if not target_path:
                continue
            resolved = (path.parent / target_path).resolve()
            try:
                resolved.relative_to(REPO_ROOT.resolve())
            except ValueError:
                fail(f"{relative(path)}: link escapes repository root -> {target}", errors)
                continue
            if not resolved.exists():
                fail(f"{relative(path)}: broken local link -> {target}", errors)


def check_workflow_configuration(errors: list[str]) -> None:
    text = read_text(REPO_ROOT / ".github/workflows/docs-validation.yml")
    if "run: python3 scripts/validate_docs.py" not in text:
        fail(".github/workflows/docs-validation.yml: must run scripts/validate_docs.py", errors)


def check_plan_branch_consistency(errors: list[str]) -> None:
    completed = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts/check_plan_branch_consistency.py"),
            "--allow-multiple",
            "--skip-current-branch-check",
        ],
        cwd=REPO_ROOT,
        check=False,
        text=True,
        capture_output=True,
    )
    if completed.returncode == 0:
        return
    output = "\n".join(
        line for line in [completed.stdout.strip(), completed.stderr.strip()] if line
    )
    if not output:
        fail("Plan-branch consistency check failed without output.", errors)
        return
    for line in output.splitlines():
        fail(line.replace("ERROR: ", "", 1), errors)


def main() -> int:
    args = parse_args()
    errors: list[str] = []
    warnings: list[str] = []

    check_required_paths(errors)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    metadata_by_path: dict[Path, dict[str, str]] = {}
    body_by_path: dict[Path, str] = {}

    governed_docs = all_governed_docs()
    for path in governed_docs:
        parsed = parse_frontmatter_file(path, errors)
        if not parsed:
            continue
        metadata, body = parsed
        metadata_by_path[path] = metadata
        body_by_path[path] = body
        validate_date(metadata.get("Last Reviewed", ""), "Last Reviewed", path, errors)
        validate_review_freshness(path, metadata, warnings, args.strict, errors)
        validate_related_docs(path, metadata, errors)

    validate_generated_doc(errors)
    check_agents_size(errors)
    check_workflow_configuration(errors)
    check_plan_branch_consistency(errors)

    actual_specs = discover_actual_specs()
    for path in actual_specs:
        validate_workstream_doc(
            path,
            metadata_by_path[path],
            body_by_path[path],
            PRODUCT_SPEC_REQUIRED_HEADINGS,
            errors,
        )

    actual_design_docs = discover_actual_design_docs()
    for path in actual_design_docs:
        validate_workstream_doc(
            path,
            metadata_by_path[path],
            body_by_path[path],
            DESIGN_DOC_REQUIRED_HEADINGS,
            errors,
        )

    active_plans = discover_active_plans()
    completed_plans = discover_completed_plans()
    for path in [*active_plans, *completed_plans]:
        validate_plan(path, metadata_by_path[path], body_by_path[path], errors)

    validate_index_rows(
        REPO_ROOT / "docs/product-specs/index.md",
        actual_specs,
        metadata_by_path,
        errors,
    )
    validate_index_rows(
        REPO_ROOT / "docs/design-docs/index.md",
        actual_design_docs,
        metadata_by_path,
        errors,
    )
    check_local_links(governed_docs, errors)

    for warning in warnings:
        print(f"WARNING: {warning}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("Documentation workflow validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
