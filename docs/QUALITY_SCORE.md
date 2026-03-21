---
Status: Active
Owner: Engineering
Last Reviewed: 2026-03-21
Source of Truth For: Quality scorecard dimensions, scoring rubric, and evidence expectations.
Related Docs: RELIABILITY.md, SECURITY.md, ../WORKFLOW.md, ../ARCHITECTURE.md, exec-plans/tech-debt-tracker.md
---

# Quality Score

## Rubric

| Score | Meaning |
| --- | --- |
| 0 | Missing or unknown |
| 1 | Exists informally; not reliable |
| 2 | Defined but incomplete |
| 3 | Working and regularly used |
| 4 | Strong, measured, and low-friction |

## Scorecard

| Area | Dimension | Score | Evidence | Gap | Owner | Next Review |
| --- | --- | --- | --- | --- | --- | --- |
| Product | Specs and scope discipline | 2 | Product and planning docs exist | Product domain is still TBD | Product + Engineering | 2026-04-11 |
| Architecture | Boundaries and layering | 2 | [ARCHITECTURE.md](../ARCHITECTURE.md) and [DESIGN.md](DESIGN.md) define rules | Runtime shape not yet chosen | Engineering | 2026-04-11 |
| Delivery | Execution planning | 4 | [PLANS.md](PLANS.md), completed plan records, and `scripts/check_plan_branch_consistency.py` enforce plan/branch coherence | Still depends on disciplined closure of long-lived workstreams | Engineering | 2026-04-11 |
| Agent Workflow | Symphony and repository docs alignment | 4 | [../WORKFLOW.md](../WORKFLOW.md), [../AGENTS.md](../AGENTS.md), `scripts/github_project_sync.py`, `scripts/check_workflow_contract.py`, `scripts/check_pr_readiness.py`, `scripts/score_workflow_loop.py`, and autoresearch loop scripts provide measurable controls | Live project usage still depends on correct token scopes and project field hygiene | Engineering | 2026-04-21 |
| Security | Policy and review triggers | 3 | [SECURITY.md](SECURITY.md), `scripts/check_secret_hygiene.py`, and CI scoring guardrails reduce accidental secret exposure | Pattern-based secret checks are not exhaustive and need periodic tuning | Engineering | 2026-04-11 |
| Reliability | Operational readiness | 1 | [RELIABILITY.md](RELIABILITY.md) defines the rubric | No running service or SLOs yet | Engineering | 2026-04-11 |

## Usage

Update scores when a capability materially changes. Link evidence to real documents, checks, dashboards, or plans instead of relying on narrative confidence.
