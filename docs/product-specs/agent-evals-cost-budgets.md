---
Status: Active
Owner: Product + Engineering
Last Reviewed: 2026-03-21
Primary Branch: codex/agent-evals-cost-budgets
Primary Plan: ../exec-plans/completed/2026-03-21-1620-agent-evals-cost-budgets.md
Source of Truth For: Standardized evaluation, token budget, and quality controls for agent-driven work in repositories created from this template.
Related Docs: index.md, ../PRODUCT_SENSE.md, ../../ARCHITECTURE.md, ../QUALITY_SCORE.md, ../exec-plans/completed/2026-03-21-1620-agent-evals-cost-budgets.md
---

# Agent Evals And Cost Budgets

## Summary

Create a default evaluation and budget framework so agent-driven projects can measure output quality, latency, and token cost from the first meaningful workflow.

## Problem

Agent-enabled repositories often produce visible output before they produce trustworthy operating signals. Without a baseline for evals, token budgets, and regression tracking, teams can ship expensive or unreliable workflows and discover the problem only after usage grows.

## Target User

Teams building agent workflows, internal copilots, or automated engineering systems on top of this template who need predictable quality and cost controls.

## Jobs To Be Done / Use Cases

- As a builder, I want every core agent workflow to define what "good" looks like and how it is measured.
- As an operator, I want budget limits and cost review triggers before agent usage scales.
- As a maintainer, I want to compare iterations over time and reject changes that worsen quality or cost.

## Scope

- Define a standard directory and file contract for eval datasets, rubric definitions, and results.
- Add baseline commands for running offline evals and recording token or latency budgets per workflow.
- Establish score thresholds and review gates for high-cost or low-quality changes.
- Integrate budget and eval outputs with the existing autoresearch loop where practical.
- Document a minimum eval requirement for any new agent-facing feature added to a project.

## Non-Goals

- Building a fully hosted observability platform inside the template.
- Solving every domain-specific eval design challenge automatically.
- Enforcing real-time cost controls for third-party providers on day one.

## UX Notes

The framework should feel lightweight enough for early-stage projects but structured enough that an agent can inspect it and understand how to improve safely.

## Success Metrics

- Every new agent workflow includes at least one measurable eval and one explicit token or cost budget.
- High-cost changes above the defined threshold automatically produce a review artifact.
- Teams can compare two iterations of a workflow using a standard report format.
- Cost regressions and quality regressions are caught before merge more often than after release.

## Delivery Plan

- Primary branch: `codex/agent-evals-cost-budgets`
- Active plan: `../exec-plans/completed/2026-03-21-1620-agent-evals-cost-budgets.md`
- Expected PR or handoff: Shared eval contract, budget tracking commands, and example workflow documentation merged

## Validation Requirements

- Automated checks: `python3 scripts/run_agent_eval.py`, `python3 scripts/enforce_agent_budget.py`, schema tests for eval files, budget threshold tests, `python3 scripts/score_workflow_loop.py --json`
- Manual validation: run one example agent workflow through the full eval and budget loop
- Rollout or migration checks: ensure non-agent projects can leave eval directories unused without failing unrelated checks
- Observability or support checks: produce a human-readable report for failed evals and high-cost events

## Rollout Notes

Launch with one reference workflow and one simple rubric. Expand coverage only after the contract proves usable by both humans and agents.

## Linked Design Docs / Plans

- Plan: [2026-03-21-1620-agent-evals-cost-budgets.md](../exec-plans/completed/2026-03-21-1620-agent-evals-cost-budgets.md)

