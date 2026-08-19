# Template Changelog

This changelog tracks template-level releases and compatibility impact for downstream repositories.

## Compatibility Labels

- `PATCH`: safe, low-risk improvements; should not require behavior changes in child repos.
- `MINOR`: additive changes; child repos may need small adoption updates.
- `MAJOR`: breaking changes; manual review and explicit migration plan required.

## [0.2.0] - 2026-08-19

Compatibility: MINOR

### Changes

- [MINOR] Add a generic worktree-aware Codex bootstrap and durable agent playbook.
- [MINOR] Add the Ponytail minimal-change skill and proportional risk/validation gates.
- [PATCH] Add exact-head publication, bugfix evidence, trust-boundary, isolation, and stop/handoff rules.
- [PATCH] Use an enforceable 180-day review cadence for stable governed docs while retaining immediate change-driven review.

### Upgrade Notes

- Read `docs/AGENT_PLAYBOOK.md` and adapt only project-specific risk surfaces and commands.
- Run `python3 scripts/codex_bootstrap.py` before repository mutations.
- Existing repositories can adopt the controls incrementally; no runtime application change is required.

## [0.1.0] - 2026-03-21

Compatibility: MINOR

### Changes

- [MINOR] Add explicit template version contract via `TEMPLATE_VERSION`.
- [MINOR] Add upgrade advisor (`scripts/template_upgrade_advisor.py`) in read-only mode.
- [PATCH] Add version consistency checker (`scripts/check_template_version.py`) and tests.
- [PATCH] Document autoresearch adoption/compatibility measurement hooks in template versioning spec.

### Upgrade Notes

- Establish baseline in child repos by recording current upstream template version.
- Run `python3 scripts/template_upgrade_advisor.py --baseline-version <child-version>` before applying template updates.
