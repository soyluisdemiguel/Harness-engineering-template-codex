---
Status: Active
Owner: Engineering
Last Reviewed: 2026-03-21
Source of Truth For: When and how to write ExecPlans in this template repository.
Related Docs: ../AGENTS.md, ../WORKFLOW.md, exec-plans/active/README.md, exec-plans/completed/README.md, exec-plans/tech-debt-tracker.md
---

# PLANS

Use an ExecPlan when work is expected to take more than one focused session, touches multiple subsystems, carries user or operational risk, or requires staged validation. Small, local, low-risk edits do not need a plan.

## Plan Lifecycle

1. Open or update a product spec or design doc if intent is not stable.
2. Create a dedicated branch before implementation starts. Prefer `codex/<topic>` for agent-created branches.
3. Scaffold the workstream with `python3 scripts/create_workstream.py ...` or create the spec and plan manually using [exec-plans/template.md](exec-plans/template.md).
4. Link the plan from the relevant spec, design doc, and index rows so branch ownership stays visible.
5. Keep the active plan current while work is in progress, including verification steps and closure conditions.
6. Close the plan with `python3 scripts/close_plan.py ...`, move it into [exec-plans/completed/README.md](exec-plans/completed/README.md), and record follow-up debt in [exec-plans/tech-debt-tracker.md](exec-plans/tech-debt-tracker.md) when needed.

## Symphony-Managed Work

- For issue-orchestrated work, align one issue, one active plan, and one owning branch.
- Reflect tracker lifecycle in the plan narrative (`Todo` -> `In Progress` -> `Human Review` -> `Done`).
- Do not mark a plan completed before merge or explicit cancellation/supersession is recorded.
- Run `python3 scripts/check_plan_branch_consistency.py` when updating active plans or branch metadata.

## Required Sections

- Summary
- Goal and success criteria
- Branch and linked docs
- Out of scope
- Current state
- Intended implementation
- Risks and rollback
- Verification steps
- Completion plan
- Outcome
- Open questions or locked assumptions

## Required Metadata For Active Plans

- `Status`: one of `Planned`, `In Progress`, or `Blocked`
- `Created At`: `YYYY-MM-DD HH:MM`
- `Started At`: `YYYY-MM-DD HH:MM`
- `Closed At`: `TBD` until the plan is closed
- `Branch`: the branch that owns the implementation
- Standard governed-doc metadata from the repository frontmatter contract

## Required Metadata For Completed Plans

- `Status`: one of `Completed`, `Cancelled`, or `Superseded`
- `Closed At`: `YYYY-MM-DD HH:MM`
- Keep the original `Created At`, `Started At`, and `Branch` values for traceability

## Template

Use [exec-plans/template.md](exec-plans/template.md) as the canonical plan template.

## Plan Hygiene

- Prefer one active plan per meaningful initiative.
- Include hour and minute precision in filenames: `YYYY-MM-DD-HHMM-short-topic.md`.
- Keep branch, spec, and plan references aligned in both the document body and frontmatter.
- Write verification steps before implementation starts and record the final outcome before closing the plan.
- Keep plans implementation-ready; avoid vague TODO lists.
- Close the loop by updating linked docs after execution.
- For template-versioning work, include `TEMPLATE_VERSION` and `TEMPLATE_CHANGELOG.md` checks in verification steps.
