from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.run_agent_eval import run_eval


class RunAgentEvalTest(unittest.TestCase):
    def test_run_eval_writes_json_and_tsv(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            dataset = root / "dataset.jsonl"
            rubric = root / "rubric.md"
            out_json = root / "out.json"
            out_tsv = root / "out.tsv"

            dataset.write_text(
                "\n".join(
                    [
                        json.dumps({"id": "b", "prompt": "p2", "score": 0.8, "tokens": 10, "cost_usd": 0.01}),
                        json.dumps({"id": "a", "prompt": "p1", "score": 0.9, "tokens": 20, "cost_usd": 0.02}),
                    ]
                ),
                encoding="utf-8",
            )
            rubric.write_text("# rubric\n", encoding="utf-8")

            summary = run_eval(dataset, rubric, out_json, out_tsv)

            self.assertEqual(summary["count"], 2)
            self.assertAlmostEqual(summary["mean_score"], 0.85, places=6)
            self.assertEqual(summary["total_tokens"], 30)
            self.assertAlmostEqual(summary["total_cost_usd"], 0.03, places=6)

            written = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(written["count"], 2)
            self.assertEqual(written["total_tokens"], 30)

            lines = out_tsv.read_text(encoding="utf-8").splitlines()
            self.assertEqual(lines[0], "id\tscore\ttokens\tcost_usd\tprompt\tnotes")
            self.assertTrue(lines[1].startswith("a\t"))  # deterministic by id sort
            self.assertTrue(lines[2].startswith("b\t"))

    def test_run_eval_rejects_invalid_score(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            dataset = root / "dataset.jsonl"
            rubric = root / "rubric.md"
            out_json = root / "out.json"
            out_tsv = root / "out.tsv"
            dataset.write_text(json.dumps({"id": "x", "prompt": "p", "score": 1.5}) + "\n", encoding="utf-8")
            rubric.write_text("# rubric\n", encoding="utf-8")

            with self.assertRaises(ValueError):
                run_eval(dataset, rubric, out_json, out_tsv)


if __name__ == "__main__":
    unittest.main()
