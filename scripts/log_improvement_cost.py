#!/usr/bin/env python3

from __future__ import annotations

import argparse
import csv
from datetime import datetime
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TSV = REPO_ROOT / "autoresearch" / "improvement_costs.tsv"
DEFAULT_HIGH_COST = REPO_ROOT / "autoresearch" / "token_cost_review.md"
HEADER = [
    "timestamp",
    "improvement_id",
    "branch",
    "prompt_tokens",
    "completion_tokens",
    "total_tokens",
    "cost_level",
    "review_reason",
    "notes",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Record token cost per improvement and mark high-cost items for later review.",
    )
    parser.add_argument("--improvement-id", required=True, help="Stable id, e.g. workflow-contract-guard")
    parser.add_argument("--branch", required=True, help="Owning branch for the improvement")
    parser.add_argument("--prompt-tokens", type=int, default=0)
    parser.add_argument("--completion-tokens", type=int, default=0)
    parser.add_argument("--high-threshold", type=int, default=12000)
    parser.add_argument("--review-reason", default="", help="Reason to review expensive improvements")
    parser.add_argument("--notes", default="")
    parser.add_argument("--cost-path", default=str(DEFAULT_TSV))
    parser.add_argument("--high-cost-path", default=str(DEFAULT_HIGH_COST))
    return parser.parse_args()


def ensure_tsv(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow(HEADER)


def append_high_cost(path: Path, row: dict[str, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(
            "# Token Cost Review\n\n"
            "Entries here need post-mortem review to understand token-heavy execution.\n\n",
            encoding="utf-8",
        )
    with path.open("a", encoding="utf-8") as handle:
        handle.write(
            f"- {row['timestamp']} | `{row['improvement_id']}` | `{row['branch']}` | "
            f"{row['total_tokens']} tokens | reason: {row['review_reason'] or 'reason_pending'}\n"
        )


def main() -> int:
    args = parse_args()
    cost_path = Path(args.cost_path)
    high_cost_path = Path(args.high_cost_path)
    timestamp = datetime.now().isoformat(timespec="seconds")
    total_tokens = args.prompt_tokens + args.completion_tokens
    high_cost = total_tokens >= args.high_threshold
    cost_level = "high" if high_cost else "normal"
    review_reason = args.review_reason.strip()
    if high_cost and not review_reason:
        review_reason = "reason_pending"

    row = {
        "timestamp": timestamp,
        "improvement_id": args.improvement_id,
        "branch": args.branch,
        "prompt_tokens": str(args.prompt_tokens),
        "completion_tokens": str(args.completion_tokens),
        "total_tokens": str(total_tokens),
        "cost_level": cost_level,
        "review_reason": review_reason,
        "notes": args.notes,
    }

    ensure_tsv(cost_path)
    with cost_path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow([row[key] for key in HEADER])

    if high_cost:
        append_high_cost(high_cost_path, row)

    print(
        f"Recorded improvement cost: {args.improvement_id} ({total_tokens} tokens, level={cost_level})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
