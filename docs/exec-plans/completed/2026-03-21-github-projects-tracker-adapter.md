---
Status: Completed
Owner: Engineering
Last Reviewed: 2026-03-21
Created At: 2026-03-21 16:30
Started At: 2026-03-21 16:35
Closed At: 2026-03-21 18:10
Branch: codex/github-projects-sync
Source of Truth For: Execution plan for adding a GitHub Projects tracker adapter to the template repository.
Related Docs: ../../design-docs/github-projects-tracker-adapter.md, ../../PLANS.md, ../../../scripts/github_project_sync.py
---

# GitHub Projects Tracker Adapter

## Summary

Implement a repo-local helper that reads and updates GitHub Project v2 items through GraphQL without requiring the `gh` CLI.

## Goal and Success Criteria

- A local script can inspect project status contract and issue-item state.
- The script can ensure an issue is attached and set status values.
- Offline helper tests validate parsing and contract behavior.

## Branch and Linked Docs

- Branch: `codex/github-projects-sync`
- Primary spec: `None`
- Supporting design docs: [../../design-docs/github-projects-tracker-adapter.md](../../design-docs/github-projects-tracker-adapter.md)
- Linked debt or follow-up item: `None`

## Out of Scope

- Upstream Symphony runtime changes.
- GitHub automation rules beyond this helper.
- PR approvals and merge protection management.

## Current State

- The workflow contract referenced GitHub Projects but lacked a local helper for direct status sync commands.

## Intended Implementation

- Add `scripts/github_project_sync.py` with bounded commands for project and issue operations.
- Add helper tests in `tests/test_github_project_sync.py`.
- Update workflow and agent docs with command examples.

## Risks and Rollback

- Risk: token scopes can block read/write operations.
- Rollback: keep workflow docs while disabling live helper usage until credentials are fixed.

## Verification Steps

- Automated checks: `python3 -m unittest tests/test_github_project_sync.py -v`
- Manual checks: `python3 scripts/github_project_sync.py show-project`, `python3 scripts/github_project_sync.py check-project-contract`
- Release or rollback checks: confirm docs contract and command list remain aligned

## Completion Plan

- Close condition: helper script, tests, and docs are integrated and validated.
- Docs or indexes to update: design docs index, AGENTS workflow command list.
- Follow-up debt trigger: GraphQL schema drift or recurring token-scope failures.

## Outcome

- Final status: `Completed`
- Validation evidence: unit tests and strict docs validation passed after cross-skill integration.
- Follow-up debt: `None`

## Open Questions / Locked Assumptions

- Locked: template users will provide `GITHUB_TOKEN` and project env vars when invoking live commands.
