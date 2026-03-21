#!/usr/bin/env python3

from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TREND_PATH = REPO_ROOT / "autoresearch" / "quality_trend.tsv"
DEFAULT_COST_PATH = REPO_ROOT / "autoresearch" / "improvement_costs.tsv"
TREND_HEADER = [
    "timestamp",
    "commit",
    "score",
    "max_score",
    "delta_from_previous",
    "last_improvement_total_tokens",
    "last_improvement_id",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Append and summarize workflow quality score trend.")
    parser.add_argument("--trend-path", default=str(DEFAULT_TREND_PATH))
    parser.add_argument("--cost-path", default=str(DEFAULT_COST_PATH))
    parser.add_argument("--json", action="store_true")
    return parser.parse_args()


def run_score() -> dict:
    completed = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts/score_workflow_loop.py"), "--json"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip() or completed.stdout.strip() or "score script failed")
    return json.loads(completed.stdout)


def current_commit_short() -> str:
    completed = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != 0:
        return "unknown"
    return completed.stdout.strip() or "unknown"


def ensure_tsv(path: Path, header: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow(header)


def read_last_row(path: Path) -> dict[str, str] | None:
    if not path.exists():
        return None
    with path.open("r", newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    return rows[-1] if rows else None


def read_last_cost(cost_path: Path) -> tuple[str, str]:
    if not cost_path.exists():
        return ("0", "")
    with cost_path.open("r", newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    if not rows:
        return ("0", "")
    last = rows[-1]
    return (last.get("total_tokens", "0"), last.get("improvement_id", ""))


def main() -> int:
    args = parse_args()
    trend_path = Path(args.trend_path)
    cost_path = Path(args.cost_path)

    score_payload = run_score()
    score = int(score_payload["score"])
    max_score = int(score_payload.get("max_score", 100))
    commit = current_commit_short()
    timestamp = datetime.now().isoformat(timespec="seconds")

    ensure_tsv(trend_path, TREND_HEADER)
    previous = read_last_row(trend_path)
    previous_score = int(previous["score"]) if previous else score
    delta = score - previous_score
    last_tokens, last_improvement_id = read_last_cost(cost_path)

    with trend_path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow(
            [
                timestamp,
                commit,
                str(score),
                str(max_score),
                str(delta),
                last_tokens,
                last_improvement_id,
            ]
        )

    payload = {
        "trend_path": str(trend_path),
        "score": score,
        "max_score": max_score,
        "delta_from_previous": delta,
        "commit": commit,
        "last_improvement_total_tokens": int(last_tokens),
        "last_improvement_id": last_improvement_id,
    }

    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print("Quality trend updated.")
        for key, value in payload.items():
            print(f"- {key}: {value}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
