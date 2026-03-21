#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Enforce token/cost budget thresholds using eval summary JSON output.",
    )
    parser.add_argument(
        "--eval-json",
        default="autoresearch/evals/last_eval.json",
        help="Path to eval summary JSON.",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=None,
        help="Maximum allowed token count; 0 disables this check.",
    )
    parser.add_argument(
        "--max-cost-usd",
        type=float,
        default=None,
        help="Maximum allowed USD cost; 0 disables this check.",
    )
    return parser.parse_args()


def resolve_int_threshold(cli_value: int | None, env_name: str) -> tuple[int, str | None]:
    if cli_value is not None:
        return cli_value, None
    raw = os.getenv(env_name, "").strip()
    if not raw:
        return 0, None
    try:
        return int(raw), None
    except ValueError:
        return 0, f"{env_name} must be an integer; got `{raw}`."


def resolve_float_threshold(cli_value: float | None, env_name: str) -> tuple[float, str | None]:
    if cli_value is not None:
        return cli_value, None
    raw = os.getenv(env_name, "").strip()
    if not raw:
        return 0.0, None
    try:
        return float(raw), None
    except ValueError:
        return 0.0, f"{env_name} must be a float; got `{raw}`."


def load_eval_summary(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise ValueError(f"Eval summary not found: {path}")
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Eval summary is not valid JSON: {exc}") from exc

    for key in ("total_tokens", "total_cost_usd"):
        if key not in payload:
            raise ValueError(f"Eval summary missing required key `{key}`.")
    return payload


def enforce_budget(summary: dict[str, Any], *, max_tokens: int, max_cost_usd: float) -> tuple[bool, list[str]]:
    violations: list[str] = []
    total_tokens = int(summary["total_tokens"])
    total_cost_usd = float(summary["total_cost_usd"])

    if max_tokens > 0 and total_tokens > max_tokens:
        violations.append(f"total_tokens {total_tokens} exceeds max_tokens {max_tokens}")
    if max_cost_usd > 0 and total_cost_usd > max_cost_usd:
        violations.append(f"total_cost_usd {total_cost_usd:.6f} exceeds max_cost_usd {max_cost_usd:.6f}")

    return (len(violations) == 0, violations)


def main() -> int:
    args = parse_args()
    max_tokens, max_tokens_error = resolve_int_threshold(args.max_tokens, "AGENT_MAX_TOKENS")
    if max_tokens_error:
        print(f"ERROR: {max_tokens_error}")
        return 2
    max_cost_usd, max_cost_error = resolve_float_threshold(args.max_cost_usd, "AGENT_MAX_COST_USD")
    if max_cost_error:
        print(f"ERROR: {max_cost_error}")
        return 2

    summary = load_eval_summary(Path(args.eval_json))
    ok, violations = enforce_budget(summary, max_tokens=max_tokens, max_cost_usd=max_cost_usd)

    print(
        json.dumps(
            {
                "eval_json": args.eval_json,
                "max_tokens": max_tokens,
                "max_cost_usd": max_cost_usd,
                "total_tokens": int(summary["total_tokens"]),
                "total_cost_usd": float(summary["total_cost_usd"]),
                "budget_ok": ok,
                "violations": violations,
            },
            indent=2,
            sort_keys=True,
        )
    )

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
