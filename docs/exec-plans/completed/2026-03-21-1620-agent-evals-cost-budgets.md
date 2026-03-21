---
Status: Completed
Owner: Engineering
Last Reviewed: 2026-03-21
Created At: 2026-03-21 16:20
Started At: 2026-03-21 16:20
Closed At: 2026-03-21 16:38
Branch: codex/agent-evals-cost-budgets
Source of Truth For: Execution plan for agent eval and token budget standardization.
Related Docs: ../../product-specs/agent-evals-cost-budgets.md, ../../PLANS.md
---

# Agent Evals And Cost Budgets

## Summary

Plan the baseline evaluation and budget contract that all agent-enabled projects derived from this template can adopt early.

## Goal and Success Criteria

- Define a minimal but real eval contract.
- Introduce token and latency budget controls that are easy to adopt.
- Fit the new controls into the existing autoresearch-oriented workflow.

## Branch and Linked Docs

- Branch: `codex/agent-evals-cost-budgets`
- Primary spec: `../../product-specs/agent-evals-cost-budgets.md`
- Supporting design docs: `None`
- Linked debt or follow-up item: `None`

## Out of Scope

- A hosted monitoring backend.
- Domain-specific rubric generation for every downstream use case.

## Current State

The template already tracks some workflow quality and improvement cost, but it does not yet define a general-purpose eval contract for agent workflows in child projects.

## Intended Implementation

- Define the file and directory structure for eval assets and outputs.
- Standardize commands for running evals and recording budgets.
- Add example reports and review gates for regressions.
- Connect budget and quality signals to existing workflow checks where appropriate.

## Progress Updates

- 2026-03-21 16:45: Added eval contract assets under `autoresearch/evals/` (`README`, example dataset, rubric).
- 2026-03-21 16:45: Implemented `scripts/run_agent_eval.py` for deterministic aggregate scoring and JSON/TSV output.
- 2026-03-21 16:45: Implemented `scripts/enforce_agent_budget.py` to enforce configurable token/cost thresholds.
- 2026-03-21 16:45: Added unit tests for eval runner and budget enforcer.
- 2026-03-21 16:45: Updated autoresearch program instructions to include eval + budget checks in the iteration loop.

## Risks and Rollback

The risk is adding process weight before teams have a concrete agent workflow to evaluate. If the contract feels heavy, scope the first release to one example workflow and one simple budget threshold.

## Verification Steps

- Automated checks: add tests for eval metadata and budget threshold enforcement
- Manual checks: run one example workflow through the eval loop
- Release or rollback checks: confirm non-agent projects are unaffected

## Completion Plan

- Close condition: eval contract, budget policy, and one example workflow are documented and validated
- Docs or indexes to update: `docs/product-specs/index.md`, autoresearch docs, operational references
- Follow-up debt trigger: if teams need provider-specific cost policies before the generic contract is stable

## Outcome

- Final status: `Completed`
- Validation evidence: `Merged in main at 507b5d0; eval and budget scripts covered by tests and readiness checks.`
- Follow-up debt: `None`

## Open Questions / Locked Assumptions

- Locked assumption: a lightweight shared contract is better than a sophisticated platform in the first release.
