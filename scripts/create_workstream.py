#!/usr/bin/env python3

from __future__ import annotations

import argparse
import subprocess
import sys

from doc_tooling import (
    REPO_ROOT,
    git_branch_exists,
    git_is_clean,
    insert_markdown_table_row,
    now_strings,
    slugify,
    update_last_reviewed,
    write_text,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a branch, scaffold a spec, and open a matching exec plan.",
    )
    parser.add_argument("--title", required=True, help="Human-readable workstream title.")
    parser.add_argument(
        "--kind",
        choices=("product", "design"),
        default="product",
        help="Which document type to scaffold.",
    )
    parser.add_argument(
        "--owner",
        default="Engineering",
        help="Owner value for the generated frontmatter.",
    )
    parser.add_argument(
        "--slug",
        help="Optional slug override. Defaults to a slugified title.",
    )
    parser.add_argument(
        "--branch",
        help="Optional branch override. Defaults to codex/<slug>.",
    )
    parser.add_argument(
        "--allow-dirty",
        action="store_true",
        help="Allow running even when the current worktree has uncommitted changes.",
    )
    return parser.parse_args()


def run_git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=REPO_ROOT,
        check=True,
        text=True,
        capture_output=True,
    )


def ensure_clean_worktree(allow_dirty: bool) -> None:
    if allow_dirty or git_is_clean(REPO_ROOT):
        return
    raise SystemExit(
        "Refusing to scaffold a new workstream with a dirty worktree. "
        "Commit or stash changes first, or rerun with --allow-dirty."
    )


def ensure_branch_available(branch: str) -> None:
    if git_branch_exists(branch, REPO_ROOT):
        raise SystemExit(f"Branch already exists locally: {branch}")


def build_spec(
    title: str,
    owner: str,
    branch: str,
    plan_name: str,
    relative_plan_path: str,
    spec_kind: str,
    today: str,
) -> str:
    source_of_truth = (
        f"Product specification for {title}."
        if spec_kind == "product"
        else f"Design document for {title}."
    )
    related_docs = (
        "index.md, ../PRODUCT_SENSE.md, ../PLANS.md, ../../ARCHITECTURE.md"
        if spec_kind == "product"
        else "index.md, ../DESIGN.md, ../PLANS.md, ../../ARCHITECTURE.md"
    )

    if spec_kind == "product":
        body = f"""# {title}

## Summary

Working specification for {title}.

## Problem

TBD

## Target User

TBD

## Jobs To Be Done / Use Cases

- TBD

## Scope

- TBD

## Non-Goals

- TBD

## UX Notes

- TBD

## Success Metrics

- TBD

## Delivery Plan

- Primary branch: `{branch}`
- Active plan: [{plan_name}]({relative_plan_path})
- Expected PR or handoff: `TBD`

## Validation Requirements

- Automated checks: `python3 scripts/validate_docs.py`
- Manual validation: review linked docs and plan state
- Rollout or migration checks: `None yet`
- Observability or support checks: `None yet`

## Rollout Notes

- TBD

## Linked Design Docs / Plans

- [{plan_name}]({relative_plan_path})
"""
    else:
        body = f"""# {title}

## Metadata

Copy the standard metadata block from this file and update it for the new document.

## Summary

Design document for {title}.

## Goals

- TBD

## Non-Goals

- TBD

## Constraints

- TBD

## Proposed Design

TBD

## Alternatives Considered

- TBD

## Risks

- TBD

## Acceptance Signals

- `python3 scripts/validate_docs.py`

## Delivery Plan

- Primary branch: `{branch}`
- Active plan: [{plan_name}]({relative_plan_path})

## Verification Strategy

- Automated checks: `python3 scripts/validate_docs.py`
- Manual checks: review linked docs and plan state
- Migration or rollout validation: `None yet`
- Observability checks: `None yet`

## Related Specs and Plans

- [{plan_name}]({relative_plan_path})
"""

    return f"""---
Status: Draft
Owner: {owner}
Last Reviewed: {today}
Primary Branch: {branch}
Primary Plan: {relative_plan_path}
Source of Truth For: {source_of_truth}
Related Docs: {related_docs}
---

{body}"""


def build_plan(
    title: str,
    owner: str,
    branch: str,
    spec_relative_from_plan: str,
    spec_name: str,
    timestamp: str,
    today: str,
) -> str:
    return f"""---
Status: Planned
Owner: {owner}
Last Reviewed: {today}
Created At: {timestamp}
Started At: {timestamp}
Closed At: TBD
Branch: {branch}
Source of Truth For: Execution plan for {title}.
Related Docs: {spec_relative_from_plan}, None, None
---

# {title}

## Summary

Execute the initial workstream for {title}.

## Goal and Success Criteria

- Spec and plan stay linked to the same branch.
- Validation steps are defined before implementation starts.

## Branch and Linked Docs

- Branch: `{branch}`
- Primary spec: [{spec_name}]({spec_relative_from_plan})
- Supporting design docs: `None`
- Linked debt or follow-up item: `None`

## Out of Scope

- Unrelated product or architecture changes.

## Current State

- Workstream was scaffolded from the repository template.

## Intended Implementation

- Keep the spec current.
- Implement the scoped changes on the linked branch.
- Close the plan through `scripts/close_plan.py`.

## Risks and Rollback

- Risk: branch, spec, and plan metadata drift apart.
- Rollback: close or supersede the plan before broadening scope.

## Verification Steps

- Automated checks: `python3 scripts/validate_docs.py`
- Manual checks: confirm index rows and linked paths resolve
- Release or rollback checks: confirm the close script updates references

## Completion Plan

- Close condition: implementation is done or explicitly superseded
- Docs or indexes to update: spec index, plan paths, tech debt when needed
- Follow-up debt trigger: unresolved work after closure

## Outcome

- Final status: `TBD`
- Validation evidence: `TBD`
- Follow-up debt: `None`

## Open Questions / Locked Assumptions

- None yet
"""


def main() -> int:
    args = parse_args()
    ensure_clean_worktree(args.allow_dirty)

    slug = args.slug or slugify(args.title)
    branch = args.branch or f"codex/{slug}"
    ensure_branch_available(branch)
    today, timestamp = now_strings()
    plan_file_name = f"{today}-{timestamp[-5:].replace(':', '')}-{slug}.md"

    spec_dir = REPO_ROOT / ("docs/product-specs" if args.kind == "product" else "docs/design-docs")
    index_path = spec_dir / "index.md"
    spec_path = spec_dir / f"{slug}.md"
    plan_path = REPO_ROOT / "docs/exec-plans/active" / plan_file_name

    if spec_path.exists():
        raise SystemExit(f"Spec already exists: {spec_path}")
    if plan_path.exists():
        raise SystemExit(f"Plan already exists: {plan_path}")

    run_git("checkout", "-b", branch)

    relative_plan_path = (
        f"../exec-plans/active/{plan_file_name}"
        if args.kind == "product"
        else f"../exec-plans/active/{plan_file_name}"
    )
    spec_relative_from_plan = (
        f"../../product-specs/{spec_path.name}"
        if args.kind == "product"
        else f"../../design-docs/{spec_path.name}"
    )

    spec_text = build_spec(
        title=args.title,
        owner=args.owner,
        branch=branch,
        plan_name=plan_file_name,
        relative_plan_path=relative_plan_path,
        spec_kind=args.kind,
        today=today,
    )
    plan_text = build_plan(
        title=args.title,
        owner=args.owner,
        branch=branch,
        spec_relative_from_plan=spec_relative_from_plan,
        spec_name=spec_path.name,
        timestamp=timestamp,
        today=today,
    )

    write_text(spec_path, spec_text)
    write_text(plan_path, plan_text)

    index_row = (
        f"| [{spec_path.name}]({spec_path.name}) | "
        f"{'Specification' if args.kind == 'product' else 'Design doc'} for {args.title} | "
        f"Draft | {args.owner} | {today} | `{branch}` | "
        f"[../exec-plans/active/{plan_file_name}](../exec-plans/active/{plan_file_name}) |"
    )
    insert_markdown_table_row(index_path, index_row, spec_path.name)
    update_last_reviewed(index_path, today)

    print(f"Created branch: {branch}")
    print(f"Created spec: {spec_path.relative_to(REPO_ROOT)}")
    print(f"Created plan: {plan_path.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as exc:
        sys.stderr.write(exc.stderr or str(exc) + "\n")
        raise
