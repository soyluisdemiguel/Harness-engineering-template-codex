---
Status: Active
Owner: Engineering
Last Reviewed: 2026-03-21
Primary Branch: codex/secret-hygiene
Primary Plan: ../exec-plans/completed/2026-03-21-secret-hygiene-guardrails.md
Source of Truth For: Secret hygiene path and token detection guardrails for this template repository.
Related Docs: index.md, ../SECURITY.md, ../DOC_GARDENING.md, ../../ARCHITECTURE.md
---

# Secret Hygiene Guardrails

## Summary

Add a repo-local secret hygiene check that scans tracked and staged content for sensitive path patterns and token-like values, with explicit placeholder exclusions.

## Goals

- Detect likely secret leaks before merge.
- Keep checks lightweight and dependency-free.
- Enforce the same guardrails in local runs and CI.

## Non-Goals

- Full secret scanning for every provider under the sun.
- Deep entropy-based detection or external SaaS integrations.
- Replacing incident response when leakage is already public.

## Constraints

- Must run with standard Python only.
- Must work in repositories where only git is guaranteed.
- Should avoid false positives for obvious placeholders.

## Proposed Design

- Introduce `scripts/check_secret_hygiene.py`.
- Scan `git ls-files` and `git diff --cached --name-only`.
- Flag sensitive paths (`.env`, key files, SSH key names).
- Flag probable credential values (`ghp_`, `github_pat_`, `sk-`, private-key headers).
- Skip placeholder contexts such as `your_token_here`, `replace_with`, and similar markers.
- Exit with non-zero code when findings exist.

## Alternatives Considered

- Rely only on `.gitignore`.
  This was rejected because ignored paths do not cover token leaks in tracked files.
- Add external scanner dependencies.
  This was rejected to keep the template lightweight and portable.

## Risks

- False positives may create friction if patterns are too broad.
- False negatives are possible for unknown token formats.
- Developers may assume this replaces all secure coding practices.

## Acceptance Signals

- `python3 scripts/check_secret_hygiene.py` passes on clean states.
- Unit tests cover path detection, placeholder exclusions, and staged token detection.
- Security docs and gardening docs reflect the new check.

## Delivery Plan

- Primary branch: `codex/secret-hygiene`
- Active plan: [2026-03-21-secret-hygiene-guardrails.md](../exec-plans/completed/2026-03-21-secret-hygiene-guardrails.md)

## Verification Strategy

- Automated checks: `python3 scripts/check_secret_hygiene.py`, `python3 -m unittest tests/test_secret_hygiene.py -v`
- Manual checks: stage a sample token and verify non-zero exit
- Migration or rollout validation: ensure CI includes the check
- Observability checks: review findings output for clarity

## Related Specs and Plans

- [../exec-plans/completed/2026-03-21-secret-hygiene-guardrails.md](../exec-plans/completed/2026-03-21-secret-hygiene-guardrails.md)
