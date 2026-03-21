#!/usr/bin/env python3

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run a deterministic agent eval over a JSONL dataset and emit JSON/TSV outputs.",
    )
    parser.add_argument(
        "--dataset",
        default="autoresearch/evals/example_dataset.jsonl",
        help="Path to JSONL dataset file.",
    )
    parser.add_argument(
        "--rubric",
        default="autoresearch/evals/example_rubric.md",
        help="Path to rubric document (kept for contract traceability).",
    )
    parser.add_argument(
        "--output-json",
        default="autoresearch/evals/last_eval.json",
        help="Path to aggregated JSON output.",
    )
    parser.add_argument(
        "--output-tsv",
        default="autoresearch/evals/last_eval.tsv",
        help="Path to per-sample TSV output.",
    )
    parser.add_argument(
        "--fail-under",
        type=float,
        default=None,
        help="Optional minimum aggregate score; exits non-zero when score is lower.",
    )
    return parser.parse_args()


def _read_dataset(dataset_path: Path) -> list[dict[str, Any]]:
    if not dataset_path.is_file():
        raise ValueError(f"Dataset file not found: {dataset_path}")

    records: list[dict[str, Any]] = []
    for line_number, raw_line in enumerate(dataset_path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        try:
            payload = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON in dataset line {line_number}: {exc}") from exc

        for key in ("id", "prompt", "score"):
            if key not in payload:
                raise ValueError(f"Dataset line {line_number} missing required key `{key}`.")

        score = float(payload["score"])
        if score < 0.0 or score > 1.0:
            raise ValueError(f"Dataset line {line_number} has score outside [0, 1]: {score}")

        payload["id"] = str(payload["id"])
        payload["prompt"] = str(payload["prompt"])
        payload["score"] = score
        payload["tokens"] = int(payload.get("tokens", 0))
        payload["cost_usd"] = float(payload.get("cost_usd", 0.0))
        payload["notes"] = str(payload.get("notes", ""))
        records.append(payload)

    if not records:
        raise ValueError("Dataset is empty.")

    return sorted(records, key=lambda item: item["id"])


def run_eval(dataset_path: Path, rubric_path: Path, output_json: Path, output_tsv: Path) -> dict[str, Any]:
    if not rubric_path.is_file():
        raise ValueError(f"Rubric file not found: {rubric_path}")

    records = _read_dataset(dataset_path)
    total_tokens = sum(row["tokens"] for row in records)
    total_cost = sum(row["cost_usd"] for row in records)
    mean_score = sum(row["score"] for row in records) / len(records)

    summary = {
        "dataset_path": str(dataset_path.as_posix()),
        "rubric_path": str(rubric_path.as_posix()),
        "count": len(records),
        "mean_score": round(mean_score, 6),
        "total_tokens": total_tokens,
        "total_cost_usd": round(total_cost, 6),
    }

    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_tsv.parent.mkdir(parents=True, exist_ok=True)

    output_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    with output_tsv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow(["id", "score", "tokens", "cost_usd", "prompt", "notes"])
        for row in records:
            writer.writerow(
                [
                    row["id"],
                    f"{row['score']:.6f}",
                    row["tokens"],
                    f"{row['cost_usd']:.6f}",
                    row["prompt"],
                    row["notes"],
                ]
            )

    return summary


def main() -> int:
    args = parse_args()

    summary = run_eval(
        dataset_path=Path(args.dataset),
        rubric_path=Path(args.rubric),
        output_json=Path(args.output_json),
        output_tsv=Path(args.output_tsv),
    )

    print(json.dumps(summary, indent=2, sort_keys=True))

    if args.fail_under is not None and summary["mean_score"] < args.fail_under:
        print(
            f"ERROR: aggregate score {summary['mean_score']:.6f} is below threshold {args.fail_under:.6f}",
        )
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
