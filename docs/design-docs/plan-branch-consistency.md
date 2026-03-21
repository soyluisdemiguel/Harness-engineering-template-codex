---
Status: Active
Owner: Engineering
Last Reviewed: 2026-03-21
Source of Truth For: Standalone consistency checks between active ExecPlans, local branches, and workstream metadata.
Related Docs: index.md, ../PLANS.md, ../DOC_GARDENING.md, ../../scripts/check_plan_branch_consistency.py
---

# Plan-Branch Consistency

## Summary

This design defines a repository-local consistency check that detects drift between:

- active execution plans and their declared `Branch`;
- local git branch topology;
- workstream docs that point to active plans.

## Goals

- Fail fast when active plans reference non-existent local branches.
- Catch mismatches between a workstream doc `Primary Branch` and its linked active plan branch.
- Provide a standalone script that can run manually and from higher-level validators.

## Non-Goals

- Replacing full docs validation.
- Enforcing GitHub Project state transitions.
- Performing network calls.

## Proposed Design

Use `scripts/check_plan_branch_consistency.py` as the single local checker with options:

- `--expected-branch`
- `--allow-multiple`
- `--skip-current-branch-check`

Behavior:

1. Discover active plans under `docs/exec-plans/active/` except `README.md`.
2. Parse `Branch` metadata and ensure those branches exist locally.
3. Validate branch alignment rules for single-plan and expected-branch modes.
4. Parse workstream docs (`product-specs` and non-special `design-docs`) and ensure linked active plan branch equals `Primary Branch`.

## Risks

- Strict single-plan branch matching can be noisy during broad repo maintenance.
- Active plan hygiene still depends on teams closing stale plans.

## Acceptance Signals

- `python3 scripts/check_plan_branch_consistency.py` exits zero when aligned.
- Unit tests cover mismatch scenarios and option behavior.
- `scripts/validate_docs.py --strict` invokes the checker without regressions.
