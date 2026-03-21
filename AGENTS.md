---
Status: Active
Owner: Engineering
Last Reviewed: 2026-03-21
Source of Truth For: Agent navigation and repository operating rules.
Related Docs: ARCHITECTURE.md, WORKFLOW.md, docs/PLANS.md, docs/DESIGN.md, docs/PRODUCT_SENSE.md
---

# AGENTS.md

`docs/` is the source of truth for this repository. This file stays short on purpose and points agents to the right document instead of duplicating policy.

## Start Here

- Read [ARCHITECTURE.md](ARCHITECTURE.md) for system boundaries and expected topology.
- Read [docs/PRODUCT_SENSE.md](docs/PRODUCT_SENSE.md) before proposing user-facing changes.
- Read [docs/DESIGN.md](docs/DESIGN.md) and [docs/FRONTEND.md](docs/FRONTEND.md) before making implementation decisions.
- Read [docs/SECURITY.md](docs/SECURITY.md) and [docs/RELIABILITY.md](docs/RELIABILITY.md) for release-impacting work.
- Read [WORKFLOW.md](WORKFLOW.md) when work is orchestrated through Symphony with GitHub Issues and Projects.
- Read [docs/references/index.md](docs/references/index.md) when external tool behavior matters.
- Use [autoresearch/program.md](autoresearch/program.md) when running an autonomous process-optimization loop.

## Commands

- Validate the documentation scaffold: `python3 scripts/validate_docs.py`
- Score workflow quality for autoresearch loops: `python3 scripts/score_workflow_loop.py`
- Scaffold a starter project archetype: `python3 scripts/new_project.py --help`
- Inspect GitHub Project contract and status: `python3 scripts/github_project_sync.py show-project`
- Check workflow contract consistency: `python3 scripts/check_workflow_contract.py`
- Run PR readiness gate: `python3 scripts/check_pr_readiness.py --run-tests`
- Generate freshness report: `python3 scripts/report_doc_freshness.py --write-report`
- Harvest completed-plan decisions: `python3 scripts/harvest_decisions.py --write`
- Scaffold a branch + spec + plan: `python3 scripts/create_workstream.py --help`
- Close an active plan and update links: `python3 scripts/close_plan.py --help`
- Until app code exists, there are no build, test, or deploy commands beyond docs validation.

## Planning Rules

- Create an ExecPlan for multi-hour, risky, or cross-cutting work.
- For repo-local work, use the default branch policy for the repository.
- For Symphony-managed issue work, use a dedicated `codex/<topic>` branch and keep branch ownership visible in the linked ExecPlan.
- Draft active plans in [docs/exec-plans/active/README.md](docs/exec-plans/active/README.md) using the format in [docs/PLANS.md](docs/PLANS.md).
- Close plans with [scripts/close_plan.py](scripts/close_plan.py) so completed paths, linked specs, and debt references stay in sync.

## Guardrails

- Update metadata in every governed document you touch.
- Prefer links to the source document instead of restating policy.
- Keep architectural assumptions explicit while the product and stack are still open.
- Never commit secrets, personal tokens, or private keys used by automation.
- Nested `AGENTS.md` files are allowed near future code, but this root file remains the global map.
