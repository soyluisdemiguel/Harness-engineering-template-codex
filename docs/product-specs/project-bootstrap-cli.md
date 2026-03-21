---
Status: Active
Owner: Product + Engineering
Last Reviewed: 2026-03-21
Primary Branch: codex/project-bootstrap-cli
Primary Plan: ../exec-plans/completed/2026-03-21-1600-project-bootstrap-cli.md
Source of Truth For: The default project bootstrap experience for new repositories created from this template.
Related Docs: index.md, ../PRODUCT_SENSE.md, ../../ARCHITECTURE.md, ../exec-plans/completed/2026-03-21-1600-project-bootstrap-cli.md
---

# Project Bootstrap CLI

## Summary

Ship a single `new-project` bootstrap flow that can create a ready-to-run application or service from this template in under 10 minutes, with opinionated defaults for agent-enabled development.

## Problem

Today the template is strong on governance and process, but it still requires manual interpretation to turn the repo into a concrete product codebase. That slows onboarding, creates inconsistent project layouts, and makes the first agent interactions more fragile because key files, commands, and environment expectations are not scaffolded uniformly.

## Target User

Engineering leads, solo builders, and agent operators who want to start a new product repository from this template without manually assembling folders, scripts, CI choices, and documentation links.

## Jobs To Be Done / Use Cases

- As a founder or tech lead, I want to choose a project mode such as `api`, `web`, `worker`, or `agent-service` and get a coherent starting structure.
- As an operator, I want environment examples, setup instructions, and CI defaults generated so a new teammate or agent can execute the project immediately.
- As an agent, I want a stable contract for where source code, tests, docs, and runtime entrypoints live so I can make reliable edits.

## Scope

- Add a bootstrap command such as `python3 scripts/new_project.py`.
- Support a small set of starter archetypes: `api`, `web`, `worker`, `agent-service`.
- Prompt or accept flags for repository name, runtime, package manager, deployment target, and whether agent eval tooling should be enabled.
- Generate project folders, starter commands, `.env.example`, and a first product spec / plan linkage where relevant.
- Update core docs so the bootstrap path becomes the primary onboarding flow for new repositories.

## Non-Goals

- Supporting every framework or language from day one.
- Generating production-grade business logic.
- Replacing deeper architecture design for domain-specific applications.

## UX Notes

The bootstrap should be fast, deterministic, and safe to re-run in preview mode. The happy path should feel like a guided setup wizard for humans and a strict CLI contract for agents.

## Success Metrics

- A new project can be scaffolded and pass baseline checks in under 10 minutes.
- `Time-to-first-green` proxy is measured from bootstrap command start until `python -m unittest discover -s tests -v` first passes in the generated output.
- Scaffolding success means the command exits `0`, creates the expected starter files, and needs no manual file repair before the first green test run.
- At least 90% of new repositories created from the template use the bootstrap instead of manual setup.
- New repositories created with the bootstrap pass `python3 scripts/check_pr_readiness.py` after minimal project-specific edits.
- The number of bootstrap-related setup questions in the first week of a project decreases materially versus manual setup.

## Delivery Plan

- Primary branch: `codex/project-bootstrap-cli`
- Active plan: `../exec-plans/completed/2026-03-21-1600-project-bootstrap-cli.md`
- Expected PR or handoff: Bootstrap CLI merged with one golden-path example and docs updates

## Validation Requirements

- Automated checks: bootstrap dry-run tests, generated-file contract tests, `python3 scripts/validate_docs.py --strict`
- Manual validation: scaffold one example repo for each supported archetype and confirm local developer setup works
- Rollout or migration checks: ensure existing repos can ignore the new bootstrap command without breaking
- Observability or support checks: log bootstrap choices and failure points in a local report for early tuning

## Rollout Notes

Start with one default runtime stack and keep other stacks behind explicit flags. Treat the initial release as a golden path, not a universal project generator.

## Linked Design Docs / Plans

- Plan: [2026-03-21-1600-project-bootstrap-cli.md](../exec-plans/completed/2026-03-21-1600-project-bootstrap-cli.md)
