---
Status: Completed
Owner: Engineering
Last Reviewed: 2026-03-21
Created At: 2026-03-21 17:10
Started At: 2026-03-21 17:12
Closed At: 2026-03-21 17:40
Branch: codex/secret-hygiene
Source of Truth For: Execution plan for adding secret hygiene checks to this template repository.
Related Docs: ../../design-docs/secret-hygiene-guardrails.md, ../../SECURITY.md, ../../../scripts/check_secret_hygiene.py
---

# Secret Hygiene Guardrails

## Summary

Add a focused repository guardrail that catches sensitive file naming and obvious token leakage in tracked and staged content.

## Goal and Success Criteria

- A dedicated script exists and exits non-zero on findings.
- Unit tests cover path and token detection behavior.
- Security documentation points to actionable local checks.

## Branch and Linked Docs

- Branch: `codex/secret-hygiene`
- Primary spec: `None`
- Supporting design docs: [../../design-docs/secret-hygiene-guardrails.md](../../design-docs/secret-hygiene-guardrails.md)
- Linked debt or follow-up item: `None`

## Out of Scope

- Full enterprise DLP policy implementation.
- Historical repository history scanning.
- External scanner service integrations.

## Current State

- Security policy exists but enforcement was mostly documentation-level.
- Basic ignore rules existed without runtime checking for staged content.

## Intended Implementation

- Create `scripts/check_secret_hygiene.py`.
- Add tests for sensitive paths, token detection, and placeholder exclusions.
- Update docs and ignore rules with minimal changes.

## Risks and Rollback

- Risk: false positives interrupt workflow.
- Rollback: narrow patterns and refine placeholder filtering.

## Verification Steps

- Automated checks: `python3 scripts/check_secret_hygiene.py`, `python3 -m unittest tests/test_secret_hygiene.py -v`
- Manual checks: stage a token-like value and verify detection
- Release or rollback checks: ensure strict docs validation still passes

## Completion Plan

- Close condition: script + tests + docs updates merged and validated
- Docs or indexes to update: design docs index, security docs
- Follow-up debt trigger: repeated false positives requiring pattern tuning

## Outcome

- Final status: `Completed`
- Validation evidence: `python3 scripts/check_secret_hygiene.py` and tests pass in repo context
- Follow-up debt: `None`

## Open Questions / Locked Assumptions

- Locked: placeholder filtering should prioritize reducing obvious false positives.
