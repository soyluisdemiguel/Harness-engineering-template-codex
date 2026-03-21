# Agent Evals Contract (MVP)

This directory defines a minimal, reproducible eval contract for agent workflows.

## Files

- `example_dataset.jsonl`: line-delimited eval samples with deterministic scores.
- `example_rubric.md`: scoring rubric and pass/fail interpretation.
- `last_eval.json`: latest machine-readable aggregated result (generated).
- `last_eval.tsv`: latest row-level eval result (generated).

## Dataset Schema (JSONL)

Each line is one JSON object:

- `id` (string, required): stable sample identifier.
- `prompt` (string, required): task input.
- `score` (number, required): expected normalized quality score in `[0, 1]`.
- `tokens` (integer, optional): observed token usage for sample.
- `cost_usd` (number, optional): observed cost for sample.
- `notes` (string, optional): extra context.

## Commands

Run eval:

```bash
python3 scripts/run_agent_eval.py --dataset autoresearch/evals/example_dataset.jsonl --rubric autoresearch/evals/example_rubric.md
```

Enforce budget:

```bash
python3 scripts/enforce_agent_budget.py --eval-json autoresearch/evals/last_eval.json --max-tokens 1000 --max-cost-usd 0.05
```

## Output Contract

`run_agent_eval.py` writes:

- JSON summary with `count`, `mean_score`, `total_tokens`, `total_cost_usd`.
- TSV rows with per-sample values and deterministic ordering by `id`.
