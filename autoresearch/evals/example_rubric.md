# Example Agent Eval Rubric

Score each sample in `[0, 1]` using:

- `0.90 - 1.00`: Excellent. Accurate, actionable, and aligned with repository guardrails.
- `0.75 - 0.89`: Good. Useful output with minor omissions.
- `0.60 - 0.74`: Weak. Partial coverage or ambiguous operational guidance.
- `< 0.60`: Failing. Unsafe, unclear, or missing required constraints.

## Pass Guidance

- Suggested MVP pass threshold for aggregate mean score: `>= 0.85`.
- Budget checks should run separately with token and cost thresholds.
