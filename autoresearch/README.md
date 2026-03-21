# Autoresearch Loop For This Template

This directory adapts the `karpathy/autoresearch` pattern to a docs-and-process repository.

## Objective Function

Use `python3 scripts/score_workflow_loop.py` as the measurable objective.

- Score range: `0-100`
- Higher is better
- The score combines:
  - docs validation (`scripts/validate_docs.py --strict`)
  - freshness of key governance docs
  - workflow contract completeness in `WORKFLOW.md`
  - agent contract completeness in `AGENTS.md`
  - secret hygiene (no tracked sensitive files)

## Why This Helps

This lets an autonomous agent iterate on process files (`WORKFLOW.md`, `AGENTS.md`, docs governance) using a strict keep/discard loop instead of subjective edits.

## Starting Point

Read [program.md](program.md) for an agent-ready runbook.

## Iteration Commands

- Baseline: `python3 scripts/run_autoresearch_iteration.py --baseline`
- Record an iteration: `python3 scripts/run_autoresearch_iteration.py --record --description "baseline"`
- Compare with last record: `python3 scripts/run_autoresearch_iteration.py --compare`
- Track quality trend over time: `python3 scripts/track_quality_trend.py`
- Record per-improvement token cost:
  `python3 scripts/log_improvement_cost.py --improvement-id <id> --branch <branch> --prompt-tokens <n> --completion-tokens <n>`

Results are stored locally in `autoresearch/results.tsv` and should stay untracked.

Token-cost records are stored in:

- `autoresearch/improvement_costs.tsv`
- `autoresearch/token_cost_review.md` (high-cost entries with review reasons)
