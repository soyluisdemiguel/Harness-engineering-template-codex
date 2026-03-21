# Template Autoresearch Program

Goal: Improve repository workflow quality score while keeping changes reviewable and policy-safe.

## In-Scope Files

- `AGENTS.md`
- `WORKFLOW.md`
- `docs/PLANS.md`
- `docs/DOC_GARDENING.md`
- `docs/QUALITY_SCORE.md`
- `docs/SECURITY.md`
- `scripts/score_workflow_loop.py`

Do not modify runtime code or unrelated documentation.

## Setup

1. Create a branch `autoresearch/<tag>`.
2. Run baseline score:
   - `python3 scripts/run_autoresearch_iteration.py --baseline`
3. Record baseline score in local `autoresearch/results.tsv` (leave it untracked):
   - `python3 scripts/run_autoresearch_iteration.py --record --description "baseline"`

TSV format:

```tsv
timestamp	commit	score	status	description
```

## Experiment Loop

1. Apply one bounded change to in-scope files.
2. Commit.
3. Re-run and compare:
   - `python3 scripts/run_autoresearch_iteration.py --record --description "<change-summary>"`
   - `python3 scripts/run_autoresearch_iteration.py --compare`
4. Log token cost for each improvement:
   - `python3 scripts/log_improvement_cost.py --improvement-id "<id>" --branch "<branch>" --prompt-tokens <n> --completion-tokens <n> --notes "<summary>"`
   - if total tokens are high, include `--review-reason "<why expensive>"`
5. Keep change if score improves and quality remains coherent.
6. Discard change if score does not improve or readability regresses.
7. Log result in `autoresearch/results.tsv`.

## Keep/Discard Rule

- Keep: score higher and docs remain clear.
- Discard: score equal/worse with extra complexity, broken links, or policy drift.

## Guardrails

- Never introduce secrets or private keys.
- Preserve frontmatter integrity in governed docs.
- Keep `WORKFLOW.md` and `AGENTS.md` aligned.
- Prefer small diffs that can be reviewed quickly.
