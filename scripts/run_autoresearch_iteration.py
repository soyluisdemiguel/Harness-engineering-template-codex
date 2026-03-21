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
DEFAULT_RESULTS_PATH = REPO_ROOT / "autoresearch" / "results.tsv"
HEADER = ["timestamp", "commit", "score", "status", "description"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run and record autoresearch-style iterations using score_workflow_loop.py.",
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--baseline", action="store_true", help="Print current score payload.")
    mode.add_argument("--record", action="store_true", help="Record current score to a local TSV.")
    mode.add_argument("--compare", action="store_true", help="Compare current score against last recorded score.")
    parser.add_argument(
        "--results-path",
        default=str(DEFAULT_RESULTS_PATH),
        help=f"Path to results TSV (default: {DEFAULT_RESULTS_PATH})",
    )
    parser.add_argument(
        "--description",
        default="iteration",
        help="Short description for --record entries.",
    )
    parser.add_argument(
        "--status",
        default="keep",
        choices=("keep", "discard", "note"),
        help="Status label for --record entries.",
    )
    parser.add_argument(
        "--improvement-id",
        default="",
        help="Optional improvement id for token-cost tracking.",
    )
    parser.add_argument("--prompt-tokens", type=int, default=0)
    parser.add_argument("--completion-tokens", type=int, default=0)
    parser.add_argument(
        "--review-reason",
        default="",
        help="Optional reason when a high-token improvement should be reviewed.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit JSON payload for machine parsing.",
    )
    return parser.parse_args()


def run_score() -> dict:
    completed = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "score_workflow_loop.py"), "--json"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != 0:
        message = completed.stderr.strip() or completed.stdout.strip() or "unknown scoring error"
        raise RuntimeError(f"score_workflow_loop.py failed: {message}")
    try:
        return json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError("score_workflow_loop.py did not return valid JSON") from exc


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


def current_branch() -> str:
    completed = subprocess.run(
        ["git", "branch", "--show-current"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != 0:
        return "unknown"
    return completed.stdout.strip() or "unknown"


def ensure_results_file(results_path: Path) -> None:
    results_path.parent.mkdir(parents=True, exist_ok=True)
    if results_path.exists():
        return
    with results_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow(HEADER)


def append_record(
    results_path: Path,
    *,
    timestamp: str,
    commit: str,
    score: int,
    status: str,
    description: str,
) -> None:
    ensure_results_file(results_path)
    with results_path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow([timestamp, commit, str(score), status, description])


def read_rows(results_path: Path) -> list[dict[str, str]]:
    if not results_path.exists():
        return []
    with results_path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        return list(reader)


def emit(payload: dict, as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2, sort_keys=True))
        return
    print(payload["message"])
    details = payload.get("details", {})
    for key in sorted(details):
        print(f"- {key}: {details[key]}")


def main() -> int:
    args = parse_args()
    results_path = Path(args.results_path)
    score_payload = run_score()
    score_value = int(score_payload["score"])
    now_iso = datetime.now().isoformat(timespec="seconds")
    commit = current_commit_short()

    if args.baseline:
        emit(
            {
                "message": "Baseline score collected.",
                "details": {
                    "score": score_value,
                    "max_score": score_payload.get("max_score"),
                    "commit": commit,
                    "timestamp": now_iso,
                },
            },
            args.json,
        )
        return 0

    if args.record:
        append_record(
            results_path,
            timestamp=now_iso,
            commit=commit,
            score=score_value,
            status=args.status,
            description=args.description,
        )
        token_cost_logged = False
        token_cost_result = ""
        if args.improvement_id:
            cost_cmd = [
                sys.executable,
                str(REPO_ROOT / "scripts" / "log_improvement_cost.py"),
                "--improvement-id",
                args.improvement_id,
                "--branch",
                current_branch(),
                "--prompt-tokens",
                str(args.prompt_tokens),
                "--completion-tokens",
                str(args.completion_tokens),
                "--notes",
                args.description,
            ]
            if args.review_reason:
                cost_cmd.extend(["--review-reason", args.review_reason])
            completed = subprocess.run(
                cost_cmd,
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            token_cost_logged = completed.returncode == 0
            token_cost_result = (
                completed.stdout.strip() or completed.stderr.strip() or "log_improvement_cost.py failed"
            )
        emit(
            {
                "message": "Iteration recorded.",
                "details": {
                    "results_path": str(results_path),
                    "score": score_value,
                    "status": args.status,
                    "description": args.description,
                    "commit": commit,
                    "timestamp": now_iso,
                    "token_cost_logged": token_cost_logged,
                    "token_cost_result": token_cost_result,
                },
            },
            args.json,
        )
        return 0

    rows = read_rows(results_path)
    if not rows:
        emit(
            {
                "message": "No previous records found to compare.",
                "details": {"results_path": str(results_path), "current_score": score_value},
            },
            args.json,
        )
        return 1

    previous = rows[-1]
    try:
        previous_score = int(previous["score"])
    except (KeyError, ValueError) as exc:
        raise RuntimeError("Last record does not include a valid numeric score") from exc

    delta = score_value - previous_score
    trend = "improved" if delta > 0 else ("regressed" if delta < 0 else "unchanged")
    emit(
        {
            "message": "Comparison complete.",
            "details": {
                "results_path": str(results_path),
                "current_score": score_value,
                "previous_score": previous_score,
                "delta": delta,
                "trend": trend,
                "previous_commit": previous.get("commit", ""),
                "previous_timestamp": previous.get("timestamp", ""),
            },
        },
        args.json,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
