---
Status: Draft
Owner: Engineering
Last Reviewed: 2026-03-21
Primary Branch: codex/github-projects-sync
Primary Plan: ../exec-plans/completed/2026-03-21-github-projects-tracker-adapter.md
Source of Truth For: GitHub Projects tracker adapter contract for this repository template.
Related Docs: index.md, ../../WORKFLOW.md, ../../AGENTS.md, ../PLANS.md
---

# GitHub Projects Tracker Adapter

## Summary

This template adds a repo-local helper script (`scripts/github_project_sync.py`) to inspect and update GitHub Project v2 state using GraphQL.

## Goals

- Keep issue intake and status transitions inside GitHub.
- Avoid hard dependency on the `gh` CLI.
- Provide deterministic commands that can be called from human or agent workflows.

## Non-Goals

- Replacing upstream Symphony runtime behavior.
- Recreating every GitHub Project field type or automation feature.
- Managing pull request approvals or branch protection rules.

## Constraints

- GitHub Projects v2 operations require GraphQL, not only REST endpoints.
- Project owner may differ from repository owner.
- Local tests should stay offline-safe and focus on helper logic.

## Proposed Design

The helper script supports:

- `show-project`
- `check-project-contract`
- `show-item --issue <number-or-url>`
- `ensure-item --issue <number-or-url>`
- `set-status --issue <number-or-url> --status "<state>"`

Configuration comes from env vars or CLI overrides:

- `GITHUB_TOKEN`
- `GITHUB_OWNER`
- `GITHUB_REPO`
- `GITHUB_PROJECT_OWNER`
- `GITHUB_PROJECT_NUMBER`
- `GITHUB_PROJECT_STATUS_FIELD`

Expected status options:

- `Todo`
- `In Progress`
- `Human Review`
- `Rework`
- `Merging`
- `Done`
- `Cancelled`
- `Duplicate`

## Alternatives Considered

- Rely exclusively on `gh project`.
- Keep tracker updates fully manual.
- Keep Linear terminology in template docs.

## Risks

- GitHub schema changes can break GraphQL query shape.
- Missing token scopes can fail mutations.
- Status options drift can block workflow transitions.

## Acceptance Signals

- Script can show project and contract state with valid credentials.
- Offline unit tests verify parsing and contract helper behavior.
- `WORKFLOW.md` and `AGENTS.md` include the command surface.

## Delivery Plan

- Primary branch: `codex/github-projects-sync`
- Active plan: [2026-03-21-github-projects-tracker-adapter.md](../exec-plans/completed/2026-03-21-github-projects-tracker-adapter.md)

## Verification Strategy

- Automated checks: `python3 -m unittest tests/test_github_project_sync.py -v`
- Manual checks: run `show-project` and `check-project-contract` with a configured token
- Migration or rollout validation: n/a for template-only scaffolding
- Observability checks: inspect CLI output and error messages for missing config

## Related Specs and Plans

- [2026-03-21-github-projects-tracker-adapter.md](../exec-plans/completed/2026-03-21-github-projects-tracker-adapter.md)
- [../../WORKFLOW.md](../../WORKFLOW.md)
- [../../AGENTS.md](../../AGENTS.md)
- [../PLANS.md](../PLANS.md)
