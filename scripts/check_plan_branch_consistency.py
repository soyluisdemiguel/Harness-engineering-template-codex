#!/usr/bin/env python3

from __future__ import annotations

import argparse
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

try:
    from doc_tooling import REPO_ROOT, parse_frontmatter, read_text
except ModuleNotFoundError:  # pragma: no cover - support package-style imports in tests
    from scripts.doc_tooling import REPO_ROOT, parse_frontmatter, read_text


SPECIAL_DESIGN_DOCS = {"core-beliefs.md", "template.md", "index.md", "plan-branch-consistency.md"}


@dataclass(frozen=True)
class ActivePlan:
    path: Path
    branch: str


@dataclass(frozen=True)
class WorkstreamDoc:
    path: Path
    primary_branch: str
    primary_plan: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate consistency between active plans, branches, and linked workstream docs.",
    )
    parser.add_argument(
        "--expected-branch",
        help="If set, all active plans must use this branch.",
    )
    parser.add_argument(
        "--allow-multiple",
        action="store_true",
        help="Allow more than one active plan.",
    )
    parser.add_argument(
        "--skip-current-branch-check",
        action="store_true",
        help="Skip checking single active-plan branch against current git branch.",
    )
    return parser.parse_args()


def relative(path: Path) -> str:
    if path.is_absolute():
        return str(path.relative_to(REPO_ROOT))
    return str(path)


def git_current_branch(repo_root: Path = REPO_ROOT) -> str:
    completed = subprocess.run(
        ["git", "branch", "--show-current"],
        cwd=repo_root,
        text=True,
        capture_output=True,
        check=True,
    )
    return completed.stdout.strip()


def git_local_branches(repo_root: Path = REPO_ROOT) -> set[str]:
    completed = subprocess.run(
        ["git", "for-each-ref", "--format=%(refname:short)", "refs/heads"],
        cwd=repo_root,
        text=True,
        capture_output=True,
        check=True,
    )
    return {line.strip() for line in completed.stdout.splitlines() if line.strip()}


def discover_active_plan_paths(repo_root: Path = REPO_ROOT) -> list[Path]:
    return sorted(
        path
        for path in (repo_root / "docs/exec-plans/active").glob("*.md")
        if path.name != "README.md"
    )


def load_active_plans(plan_paths: list[Path]) -> tuple[list[ActivePlan], list[str]]:
    plans: list[ActivePlan] = []
    errors: list[str] = []
    for path in plan_paths:
        try:
            metadata, _ = parse_frontmatter(read_text(path))
        except ValueError as exc:
            errors.append(f"{relative(path)}: {exc}")
            continue
        branch = (metadata.get("Branch") or "").strip()
        if not branch:
            errors.append(f"{relative(path)}: missing `Branch` metadata.")
            continue
        plans.append(ActivePlan(path=path, branch=branch))
    return plans, errors


def discover_workstream_docs(repo_root: Path = REPO_ROOT) -> list[Path]:
    product_docs = sorted(
        path
        for path in (repo_root / "docs/product-specs").glob("*.md")
        if path.name not in {"index.md", "template.md"}
    )
    design_docs = sorted(
        path
        for path in (repo_root / "docs/design-docs").glob("*.md")
        if path.name not in SPECIAL_DESIGN_DOCS
    )
    return [*product_docs, *design_docs]


def load_workstream_docs(doc_paths: list[Path]) -> tuple[list[WorkstreamDoc], list[str]]:
    docs: list[WorkstreamDoc] = []
    errors: list[str] = []
    for path in doc_paths:
        try:
            metadata, _ = parse_frontmatter(read_text(path))
        except ValueError as exc:
            errors.append(f"{relative(path)}: {exc}")
            continue
        primary_branch = (metadata.get("Primary Branch") or "").strip()
        primary_plan = (metadata.get("Primary Plan") or "").strip()
        if not primary_branch or not primary_plan:
            continue
        docs.append(
            WorkstreamDoc(
                path=path,
                primary_branch=primary_branch,
                primary_plan=primary_plan,
            )
        )
    return docs, errors


def evaluate_plan_branch_consistency(
    plans: list[ActivePlan],
    workstreams: list[WorkstreamDoc],
    local_branches: set[str],
    current_branch: str,
    *,
    expected_branch: str | None,
    allow_multiple: bool,
    skip_current_branch_check: bool,
) -> list[str]:
    errors: list[str] = []

    if len(plans) > 1 and not allow_multiple:
        errors.append(
            "Multiple active plans detected; use --allow-multiple or close stale plans."
        )

    for plan in plans:
        if plan.branch not in local_branches:
            errors.append(
                f"{relative(plan.path)}: Branch `{plan.branch}` does not exist locally."
            )

    if expected_branch:
        for plan in plans:
            if plan.branch != expected_branch:
                errors.append(
                    f"{relative(plan.path)}: Branch `{plan.branch}` does not match expected `{expected_branch}`."
                )
    elif len(plans) == 1 and not skip_current_branch_check and current_branch:
        only_plan = plans[0]
        if only_plan.branch != current_branch:
            errors.append(
                f"{relative(only_plan.path)}: Branch `{only_plan.branch}` does not match current branch `{current_branch}`."
            )

    active_plan_by_name = {plan.path.name: plan for plan in plans}
    for doc in workstreams:
        plan_name = Path(doc.primary_plan).name
        linked_active_plan = active_plan_by_name.get(plan_name)
        if not linked_active_plan:
            continue
        if doc.primary_branch != linked_active_plan.branch:
            errors.append(
                f"{relative(doc.path)}: Primary Branch `{doc.primary_branch}` does not match linked active plan branch `{linked_active_plan.branch}`."
            )

    return errors


def main() -> int:
    args = parse_args()

    active_plan_paths = discover_active_plan_paths(REPO_ROOT)
    plans, plan_errors = load_active_plans(active_plan_paths)

    workstream_paths = discover_workstream_docs(REPO_ROOT)
    workstreams, workstream_errors = load_workstream_docs(workstream_paths)

    current_branch = git_current_branch(REPO_ROOT)
    local_branches = git_local_branches(REPO_ROOT)
    evaluation_errors = evaluate_plan_branch_consistency(
        plans=plans,
        workstreams=workstreams,
        local_branches=local_branches,
        current_branch=current_branch,
        expected_branch=args.expected_branch,
        allow_multiple=args.allow_multiple,
        skip_current_branch_check=args.skip_current_branch_check,
    )

    all_errors = [*plan_errors, *workstream_errors, *evaluation_errors]
    if all_errors:
        for error in all_errors:
            print(f"ERROR: {error}")
        return 1

    print("Plan-branch consistency checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
