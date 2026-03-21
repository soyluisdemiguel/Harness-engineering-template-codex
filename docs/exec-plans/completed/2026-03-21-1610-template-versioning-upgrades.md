---
Status: Completed
Owner: Engineering
Last Reviewed: 2026-03-21
Created At: 2026-03-21 16:10
Started At: 2026-03-21 16:10
Closed At: 2026-03-21 16:38
Branch: codex/template-versioning-upgrades
Source of Truth For: Execution plan for template versioning and upgrade support.
Related Docs: ../../product-specs/template-versioning-upgrades.md, ../../PLANS.md
---

# Template Versioning And Upgrades

## Summary

Plan the minimum viable versioning and upgrade workflow that lets child repositories adopt template changes safely over time.

## Goal and Success Criteria

- Define a version marker and release note format.
- Specify upgrade recommendation behavior before automating edits.
- Keep downstream adoption predictable and low-risk.

## Branch and Linked Docs

- Branch: `codex/template-versioning-upgrades`
- Primary spec: `../../product-specs/template-versioning-upgrades.md`
- Supporting design docs: `None`
- Linked debt or follow-up item: `None`

## Out of Scope

- Full auto-merge support for heavily diverged child repositories.
- Solving organization-wide release management beyond the template itself.

## Current State

The repository evolves quickly, but there is no canonical way for derived projects to know which upstream template state they are using or how to upgrade safely.

## Intended Implementation

- Define version metadata location and semantics.
- Add changelog and compatibility guidance.
- Prototype a read-only upgrade assistant.
- Document rollout strategy for downstream projects.

## Progress Updates

- 2026-03-21 16:25: Added `TEMPLATE_VERSION` and `TEMPLATE_CHANGELOG.md` with semver + compatibility labels.
- 2026-03-21 16:30: Implemented read-only validators/advisor scripts for version consistency and upgrade recommendations.
- 2026-03-21 16:35: Added tests for version contract and upgrade advisor logic.
- 2026-03-21 16:40: Updated product spec with autoresearch adoption/compatibility measurement hooks.

## Risks and Rollback

The main risk is inventing a release process that feels too heavy for early-stage teams. If adoption friction is high, reduce the first phase to version metadata and release notes only.

## Verification Steps

- Automated checks: tests for version parsing and upgrade recommendation logic
- Manual checks: simulate upgrades from older snapshots
- Release or rollback checks: confirm older repositories can remain on prior versions without breakage

## Completion Plan

- Close condition: version contract and upgrade guidance are documented and validated
- Docs or indexes to update: `docs/product-specs/index.md`, release notes location, upgrade runbook
- Follow-up debt trigger: if downstream repos need automated patch generation before read-only guidance is trusted

## Outcome

- Final status: `Completed`
- Validation evidence: `Merged in main at 507b5d0; template version checks and full readiness passed.`
- Follow-up debt: `None`

## Open Questions / Locked Assumptions

- Locked assumption: upgrade automation should start as advisory, not write-enabled.
