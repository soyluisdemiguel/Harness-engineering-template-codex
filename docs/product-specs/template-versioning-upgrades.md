---
Status: Active
Owner: Product + Engineering
Last Reviewed: 2026-03-21
Primary Branch: codex/template-versioning-upgrades
Primary Plan: ../exec-plans/completed/2026-03-21-1610-template-versioning-upgrades.md
Source of Truth For: How repositories created from this template track template versions and adopt upstream improvements safely.
Related Docs: index.md, ../PRODUCT_SENSE.md, ../../ARCHITECTURE.md, ../exec-plans/completed/2026-03-21-1610-template-versioning-upgrades.md
---

# Template Versioning And Upgrades

## Summary

Introduce explicit template versioning and a guided upgrade path so downstream projects can absorb improvements from the template without risky manual diffing.

## Problem

A template becomes less valuable when every child project diverges immediately and cannot safely pull in later improvements. Without a version contract, upgrade notes, and compatibility guidance, teams either stop updating or cherry-pick changes inconsistently, which weakens governance and multiplies maintenance cost.

## Target User

Teams maintaining multiple projects derived from this template who need a stable base but still want to benefit from new tooling, security fixes, and agent workflow improvements.

## Jobs To Be Done / Use Cases

- As a maintainer, I want to know which template version a project is based on.
- As an agent, I want machine-readable upgrade guidance so I can propose or apply safe template upgrades.
- As a platform owner, I want to ship improvements once and roll them out gradually across child repos.

## Scope

- Define a repository-level template version marker, such as `TEMPLATE_VERSION` or equivalent metadata.
- Add a semantic changelog for template releases with upgrade notes and breaking-change labels.
- Provide an upgrade assistant command that compares a repo against the current template contract and recommends changes.
- Classify template changes by compatibility level: patch, minor, major.
- Document how projects opt in or defer upgrades.

## Non-Goals

- Solving arbitrary three-way merges across heavily customized child repos.
- Forcing automatic upgrades without review.
- Replacing application-level versioning.

## UX Notes

The upgrade story should feel predictable and low-drama. Maintainers should see what changed, why it matters, and how risky adoption is before any file edits happen.

## Success Metrics

- Every derived project records its template version in a standard location.
- Template releases always publish upgrade notes with compatibility classification.
- A maintainer can assess upgrade impact for a child project in under 15 minutes.
- Adoption rate of template updates increases while upgrade regressions stay low.
- Autoresearch adoption metric is trackable: `repos_upgraded / repos_total` per template release.
- Autoresearch compatibility metric is trackable: `post-upgrade check pass rate` for upgraded repos.

## Delivery Plan

- Primary branch: `codex/template-versioning-upgrades`
- Active plan: `../exec-plans/completed/2026-03-21-1610-template-versioning-upgrades.md`
- Expected PR or handoff: Version contract, release notes format, and upgrade assistant workflow merged

## Validation Requirements

- Automated checks: tests for version parsing, compatibility classification, and upgrade recommendation output
- Manual validation: simulate upgrades from at least two older template snapshots
- Rollout or migration checks: ensure repositories without version metadata receive a safe migration path
- Observability or support checks: record upgrade recommendations and reasons for skipped changes

## Rollout Notes

Start with read-only upgrade reporting before enabling automated patch generation. The first release should optimize for trust and clarity, not maximum automation.

Track rollout quality in autoresearch loops by logging:

- number of repos upgraded for each release window;
- check pass/fail outcome after recommended actions are applied.

## Linked Design Docs / Plans

- Plan: [2026-03-21-1610-template-versioning-upgrades.md](../exec-plans/completed/2026-03-21-1610-template-versioning-upgrades.md)
