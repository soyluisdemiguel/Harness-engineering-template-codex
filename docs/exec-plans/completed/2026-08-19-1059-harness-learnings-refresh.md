---
Status: Completed
Owner: Engineering
Last Reviewed: 2026-08-19
Created At: 2026-08-19 10:59
Started At: 2026-08-19 10:59
Closed At: 2026-08-19 11:43
Branch: agent/refresh-codex-engineering-harness
Source of Truth For: Execution plan for the 0.2.0 Codex engineering harness refresh.
Related Docs: ../../product-specs/template-versioning-upgrades.md, ../../AGENT_PLAYBOOK.md, ../../../WORKFLOW.md
---

# Refresh The Codex Engineering Harness

## Summary

Promote proven repository-operating practices from a mature project into this generic template without copying product-specific deployment or application code.

## Goal and Success Criteria

- Release the template contract as `0.2.0` with migration notes.
- Add a worktree-aware repository preflight and durable agent operating contract.
- Add a minimal-change skill and durable evidence, risk, trust, validation, and handoff rules.
- Preserve existing Symphony, autoresearch, versioning, documentation, and secret-hygiene behavior.
- Pass the complete local readiness gate with a reviewable diff.

## Branch and Linked Docs

- Branch: `agent/refresh-codex-engineering-harness`
- Primary spec: `docs/product-specs/template-versioning-upgrades.md`
- Supporting design docs: `docs/design-docs/core-beliefs.md`
- Linked debt or follow-up item: `None`

## Out of Scope

- Product-specific InmoWiki code, deployment commands, schemas, or tenant rules.
- A general-purpose autonomous execution engine or operating-system sandbox.
- Merge, release publication, deployment, or downstream template migration.

## Current State

Version `0.1.0` has strong docs governance, secret hygiene, budgets, autoresearch, and project orchestration. It lacks exact repository preflight and a consolidated operational playbook for scoped agent work.

## Intended Implementation

- Add a generic preflight checker with unit tests.
- Add Ponytail and the agent playbook.
- Integrate the checks into CI and PR readiness.
- Repair the stale-on-arrival docs gate with a sustainable review cadence.
- Update the concise repository map, workflow contract, required-doc validation, ignore rules, and version artifacts.

## Risks and Rollback

- Overly specific source-project rules could reduce template portability; keep contracts generic and omit product implementation.
- Rollback is the removal of this branch or PR before merge; no runtime or production state is touched.

## Verification Steps

- Automated checks: `python3 scripts/check_pr_readiness.py --run-tests`
- Manual checks: inspect complete diff, action SHAs, skill validation, and exact branch status.
- Release or rollback checks: validate `TEMPLATE_VERSION` and `TEMPLATE_CHANGELOG.md`; no deployment.

## Completion Plan

- Close condition: draft PR exists with exact-head validation evidence and no unresolved local defect.
- Docs or indexes to update: template changelog and repository navigation.
- Follow-up debt trigger: downstream migration requires a separate consumer-owned plan.

## Outcome

- Final status: `Completed`
- Validation evidence: `Local readiness gate and source harness audit passed; draft PR #10 created.`
- Follow-up debt: `None`

## Open Questions / Locked Assumptions

- Locked: the template remains language-neutral except for dependency-free Python harness scripts.
- Locked: remote publication uses a draft PR; merge and release remain human decisions.
- Open: HTTPS publication may require refreshing the GitHub token with `workflow` scope.
