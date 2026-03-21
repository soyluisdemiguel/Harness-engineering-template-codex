---
Status: In Progress
Owner: Engineering
Last Reviewed: 2026-03-21
Created At: 2026-03-21 16:00
Started At: 2026-03-21 16:00
Closed At: TBD
Branch: codex/project-bootstrap-cli
Source of Truth For: Execution plan for the project bootstrap CLI initiative.
Related Docs: ../../product-specs/project-bootstrap-cli.md, ../../PLANS.md
---

# Project Bootstrap CLI

## Summary

Define and deliver the initial golden-path bootstrap command so new repositories can be instantiated from this template with minimal manual setup.

## Goal and Success Criteria

- Create an implementation-ready plan for the bootstrap command and generated contract.
- Keep scope narrow enough for a first stable release.
- Ensure the linked spec and repository indexes remain consistent.

## Branch and Linked Docs

- Branch: `codex/project-bootstrap-cli`
- Primary spec: `../../product-specs/project-bootstrap-cli.md`
- Supporting design docs: `None`
- Linked debt or follow-up item: `None`

## Out of Scope

- Supporting multiple languages in the first release.
- Building a plugin ecosystem for generators.

## Current State

The repository contains process tooling and docs, but no single bootstrap entrypoint that converts the template into a concrete application starting point.

## Intended Implementation

- Design the CLI contract and archetype choices.
- Define generated files and minimum starter structure.
- Add tests for dry-run and output validation.
- Update onboarding docs to make the bootstrap flow canonical.

## Risks and Rollback

The biggest risk is over-scaffolding and locking projects into defaults that are too opinionated. If the first cut feels brittle, keep the command read-only or limited to one archetype until confidence improves.

## Verification Steps

- Automated checks: add unit tests for bootstrap configuration parsing and output generation
- Manual checks: scaffold one example project and confirm setup flow
- Release or rollback checks: ensure the command can be shipped without affecting existing repositories

## Completion Plan

- Close condition: bootstrap contract and first archetype are documented and implemented
- Docs or indexes to update: `docs/product-specs/index.md`, onboarding docs, script references
- Follow-up debt trigger: if archetype branching or framework support becomes complex before the base flow is stable

## Outcome

- Final status: `In Progress`
- Validation evidence: `CLI MVP implemented with mode parsing, dry-run support, output-dir support, and unit tests pending final repo-wide validation`
- Follow-up debt: `None`

## Open Questions / Locked Assumptions

- Locked assumption: the first release should optimize for one strong golden path rather than broad framework coverage.
- Locked assumption: `time-to-first-green` will use the first successful `python -m unittest discover -s tests -v` run in generated output as the MVP proxy metric.
