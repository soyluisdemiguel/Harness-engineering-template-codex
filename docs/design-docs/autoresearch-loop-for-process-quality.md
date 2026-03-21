---
Status: Active
Owner: Engineering
Last Reviewed: 2026-03-21
Primary Branch: codex/autoresearch-loop
Primary Plan: ../exec-plans/completed/2026-03-21-autoresearch-loop-for-process-quality.md
Source of Truth For: Operational loop that applies autoresearch-style keep/discard iterations to repository process quality.
Related Docs: index.md, ../QUALITY_SCORE.md, ../../autoresearch/program.md, ../../scripts/run_autoresearch_iteration.py
---

# Autoresearch Loop For Process Quality

## Summary

This design defines a reproducible autoresearch loop for this template repository. Instead of training metrics, we optimize a workflow quality score derived from `scripts/score_workflow_loop.py`.

## Goals

- Make process improvements measurable and iterative.
- Keep experiment logging simple and local.
- Support keep/discard decisions based on score deltas.

## Non-Goals

- Runtime performance tuning.
- Automatic git mutation (commit, reset, push).
- Replacing human review for risky process changes.

## Constraints

- Must run with repository-local Python tooling.
- Must not introduce new package dependencies.
- Must preserve documentation governance contracts.

## Proposed Design

- A new helper script, `scripts/run_autoresearch_iteration.py`, runs score collection and local results recording.
- Results are appended to `autoresearch/results.tsv` with stable columns:
  - `timestamp`
  - `commit`
  - `score`
  - `status`
  - `description`
- Three operation modes are supported:
  - `--baseline`: print current score payload.
  - `--record`: append a row with current score and metadata.
  - `--compare`: compare current score against the last recorded row.

## Risks

- Teams could over-optimize for score and reduce readability.
- Local-only logs can drift if not periodically curated.
- Incorrect assumptions about score interpretation can produce noisy iteration decisions.

## Acceptance Signals

- Baseline command returns a valid score payload.
- Record command writes a deterministic TSV row.
- Compare command returns trend and score delta.
- `python3 scripts/validate_docs.py --strict` still passes.

## Delivery Plan

- Primary branch: `codex/autoresearch-loop`
- Active plan: [2026-03-21-autoresearch-loop-for-process-quality.md](../exec-plans/completed/2026-03-21-autoresearch-loop-for-process-quality.md)

## Verification Strategy

- Automated checks: `python3 scripts/validate_docs.py --strict`
- Manual checks: run `--baseline`, `--record`, and `--compare` against local results
- Migration or rollout validation: confirm new workflow docs remain consistent with score script
- Observability checks: inspect recorded TSV history for stable column format

## Related Specs and Plans

- [2026-03-21-autoresearch-loop-for-process-quality.md](../exec-plans/completed/2026-03-21-autoresearch-loop-for-process-quality.md)
- [../../autoresearch/program.md](../../autoresearch/program.md)
