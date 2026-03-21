---
Status: Draft
Owner: Engineering
Last Reviewed: 2026-03-21
Source of Truth For: Security policy, credential guardrails, and review triggers for this template repository.
Related Docs: RELIABILITY.md, QUALITY_SCORE.md, ../WORKFLOW.md, ../ARCHITECTURE.md, ../AGENTS.md
---

# Security

## Reporting

Until a dedicated security contact exists, do not disclose vulnerabilities publicly first. Prefer private reporting through the repository owners or GitHub private vulnerability reporting if it is enabled for this repository.

## Engineering Guardrails

- Never commit secrets, tokens, or production credentials
- Prefer least privilege for every future integration
- Document authentication and authorization boundaries before exposure
- Review data retention and deletion expectations before storing user data
- Track dependency update policy once a runtime stack exists

## Automation Credential Guardrails

- Keep `GITHUB_TOKEN` or equivalent tracker tokens in environment variables, never in markdown examples with real values.
- Prefer deploy keys scoped per repository when automation needs Git write access.
- Rotate automation credentials on ownership changes, suspected leakage, or access scope drift.
- Keep private key material outside the repository and verify ignore rules before first commit.
- Run `python3 scripts/check_secret_hygiene.py` before PR handoff.

## Security Review Triggers

Perform a security review when work:

- introduces authentication or authorization logic;
- stores sensitive or user-generated data;
- adds third-party integrations, webhooks, or file uploads;
- changes network exposure or deployment boundaries;
- introduces tracker automation that can mutate repository or project state.

## Supported Versions

| Version | Supported |
| --- | --- |
| `main` | Yes |

Update this table when release branches exist.
