---
Status: Active
Owner: Engineering
Last Reviewed: 2026-03-13
Source of Truth For: Agent navigation and repository operating rules.
Related Docs: ARCHITECTURE.md, docs/PLANS.md, docs/DESIGN.md, docs/PRODUCT_SENSE.md
---

# AGENTS.md

`docs/` is the source of truth for this repository. This file stays short on purpose and points agents to the right document instead of duplicating policy.

## Start Here

- Read [ARCHITECTURE.md](ARCHITECTURE.md) for system boundaries and expected topology.
- Read [docs/PRODUCT_SENSE.md](docs/PRODUCT_SENSE.md) before proposing user-facing changes.
- Read [docs/DESIGN.md](docs/DESIGN.md) and [docs/FRONTEND.md](docs/FRONTEND.md) before making implementation decisions.
- Read [docs/SECURITY.md](docs/SECURITY.md) and [docs/RELIABILITY.md](docs/RELIABILITY.md) for release-impacting work.
- Read [docs/references/index.md](docs/references/index.md) when external tool behavior matters.

## Commands

- Validate the documentation scaffold: `python3 scripts/validate_docs.py`
- Scaffold a branch + spec + plan: `python3 scripts/create_workstream.py --help`
- Close an active plan and update links: `python3 scripts/close_plan.py --help`
- Until app code exists, there are no build, test, or deploy commands beyond docs validation.

## Planning Rules

- Create an ExecPlan for multi-hour, risky, or cross-cutting work.
- Create or switch to a dedicated branch before opening a new implementation plan.
- Draft active plans in [docs/exec-plans/active/README.md](docs/exec-plans/active/README.md) using the format in [docs/PLANS.md](docs/PLANS.md).
- Close plans with [scripts/close_plan.py](scripts/close_plan.py) so completed paths, linked specs, and debt references stay in sync.

## Guardrails

- Update metadata in every governed document you touch.
- Prefer links to the source document instead of restating policy.
- Keep architectural assumptions explicit while the product and stack are still open.
- Nested `AGENTS.md` files are allowed near future code, but this root file remains the global map.
