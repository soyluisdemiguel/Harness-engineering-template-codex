from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path

from scripts.enforce_agent_budget import (
    enforce_budget,
    load_eval_summary,
    resolve_float_threshold,
    resolve_int_threshold,
)


class EnforceAgentBudgetTest(unittest.TestCase):
    def test_enforce_budget_passes_when_within_thresholds(self) -> None:
        summary = {"total_tokens": 300, "total_cost_usd": 0.04}
        ok, violations = enforce_budget(summary, max_tokens=500, max_cost_usd=0.05)
        self.assertTrue(ok)
        self.assertEqual(violations, [])

    def test_enforce_budget_fails_on_token_overrun(self) -> None:
        summary = {"total_tokens": 700, "total_cost_usd": 0.03}
        ok, violations = enforce_budget(summary, max_tokens=500, max_cost_usd=0.05)
        self.assertFalse(ok)
        self.assertTrue(any("total_tokens" in item for item in violations))

    def test_enforce_budget_fails_on_cost_overrun(self) -> None:
        summary = {"total_tokens": 200, "total_cost_usd": 0.12}
        ok, violations = enforce_budget(summary, max_tokens=500, max_cost_usd=0.05)
        self.assertFalse(ok)
        self.assertTrue(any("total_cost_usd" in item for item in violations))

    def test_load_eval_summary_requires_expected_keys(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "eval.json"
            path.write_text(json.dumps({"mean_score": 0.9}) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_eval_summary(path)

    def test_invalid_env_threshold_is_handled(self) -> None:
        original = os.environ.get("AGENT_MAX_TOKENS")
        os.environ["AGENT_MAX_TOKENS"] = "not-an-int"
        try:
            value, error = resolve_int_threshold(None, "AGENT_MAX_TOKENS")
            self.assertEqual(value, 0)
            self.assertIsNotNone(error)
        finally:
            if original is None:
                os.environ.pop("AGENT_MAX_TOKENS", None)
            else:
                os.environ["AGENT_MAX_TOKENS"] = original

    def test_invalid_env_float_threshold_is_handled(self) -> None:
        original = os.environ.get("AGENT_MAX_COST_USD")
        os.environ["AGENT_MAX_COST_USD"] = "not-a-float"
        try:
            value, error = resolve_float_threshold(None, "AGENT_MAX_COST_USD")
            self.assertEqual(value, 0.0)
            self.assertIsNotNone(error)
        finally:
            if original is None:
                os.environ.pop("AGENT_MAX_COST_USD", None)
            else:
                os.environ["AGENT_MAX_COST_USD"] = original


if __name__ == "__main__":
    unittest.main()
