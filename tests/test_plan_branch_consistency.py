from __future__ import annotations

import unittest
from pathlib import Path

from scripts.check_plan_branch_consistency import ActivePlan, WorkstreamDoc, evaluate_plan_branch_consistency


class PlanBranchConsistencyTest(unittest.TestCase):
    def test_multiple_active_plans_require_flag(self) -> None:
        plans = [
            ActivePlan(path=Path("docs/exec-plans/active/2026-03-21-1000-a.md"), branch="codex/a"),
            ActivePlan(path=Path("docs/exec-plans/active/2026-03-21-1001-b.md"), branch="codex/b"),
        ]
        errors = evaluate_plan_branch_consistency(
            plans=plans,
            workstreams=[],
            local_branches={"codex/a", "codex/b"},
            current_branch="codex/a",
            expected_branch=None,
            allow_multiple=False,
            skip_current_branch_check=False,
        )
        self.assertTrue(any("Multiple active plans detected" in error for error in errors))

    def test_expected_branch_is_enforced(self) -> None:
        plans = [ActivePlan(path=Path("docs/exec-plans/active/2026-03-21-1000-a.md"), branch="codex/a")]
        errors = evaluate_plan_branch_consistency(
            plans=plans,
            workstreams=[],
            local_branches={"codex/a"},
            current_branch="codex/a",
            expected_branch="codex/expected",
            allow_multiple=True,
            skip_current_branch_check=False,
        )
        self.assertTrue(any("does not match expected" in error for error in errors))

    def test_single_plan_must_match_current_branch_by_default(self) -> None:
        plans = [ActivePlan(path=Path("docs/exec-plans/active/2026-03-21-1000-a.md"), branch="codex/a")]
        errors = evaluate_plan_branch_consistency(
            plans=plans,
            workstreams=[],
            local_branches={"codex/a"},
            current_branch="codex/other",
            expected_branch=None,
            allow_multiple=True,
            skip_current_branch_check=False,
        )
        self.assertTrue(any("does not match current branch" in error for error in errors))

    def test_skip_current_branch_check(self) -> None:
        plans = [ActivePlan(path=Path("docs/exec-plans/active/2026-03-21-1000-a.md"), branch="codex/a")]
        errors = evaluate_plan_branch_consistency(
            plans=plans,
            workstreams=[],
            local_branches={"codex/a"},
            current_branch="codex/other",
            expected_branch=None,
            allow_multiple=True,
            skip_current_branch_check=True,
        )
        self.assertFalse(any("current branch" in error for error in errors))

    def test_workstream_primary_branch_must_match_linked_plan_branch(self) -> None:
        plans = [ActivePlan(path=Path("docs/exec-plans/active/2026-03-21-1000-a.md"), branch="codex/a")]
        workstreams = [
            WorkstreamDoc(
                path=Path("docs/design-docs/example.md"),
                primary_branch="codex/mismatch",
                primary_plan="../exec-plans/active/2026-03-21-1000-a.md",
            )
        ]
        errors = evaluate_plan_branch_consistency(
            plans=plans,
            workstreams=workstreams,
            local_branches={"codex/a"},
            current_branch="codex/a",
            expected_branch=None,
            allow_multiple=True,
            skip_current_branch_check=True,
        )
        self.assertTrue(any("Primary Branch" in error for error in errors))

    def test_plan_branch_must_exist_locally(self) -> None:
        plans = [ActivePlan(path=Path("docs/exec-plans/active/2026-03-21-1000-a.md"), branch="codex/missing")]
        errors = evaluate_plan_branch_consistency(
            plans=plans,
            workstreams=[],
            local_branches={"main"},
            current_branch="main",
            expected_branch=None,
            allow_multiple=True,
            skip_current_branch_check=True,
        )
        self.assertTrue(any("does not exist locally" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
