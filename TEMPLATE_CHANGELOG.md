# Template Changelog

This changelog tracks template-level releases and compatibility impact for downstream repositories.

## Compatibility Labels

- `PATCH`: safe, low-risk improvements; should not require behavior changes in child repos.
- `MINOR`: additive changes; child repos may need small adoption updates.
- `MAJOR`: breaking changes; manual review and explicit migration plan required.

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
