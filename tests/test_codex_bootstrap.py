from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.codex_bootstrap import BootstrapError, collect_repository_state


def run(*args: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        list(args),
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    )


def initialize_repository(path: Path) -> None:
    path.mkdir()
    run("git", "init", "-b", "main", cwd=path)
    run("git", "config", "user.email", "template-test@example.invalid", cwd=path)
    run("git", "config", "user.name", "Template Test", cwd=path)
    (path / "README.md").write_text("# Test\n", encoding="utf-8")
    run("git", "add", "README.md", cwd=path)
    run("git", "commit", "-m", "initial", cwd=path)


class CodexBootstrapTest(unittest.TestCase):
    def test_reports_exact_clean_repository_state(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo = Path(temp_dir) / "template"
            initialize_repository(repo)

            state = collect_repository_state(repo, expect_name="template")

            self.assertEqual(state["repo_root"], str(repo.resolve()))
            self.assertEqual(state["branch"], "main")
            self.assertRegex(state["head_sha"], r"^[0-9a-f]{40}$")
            self.assertFalse(state["dirty"])

    def test_rejects_a_subdirectory_as_the_repository_root(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo = Path(temp_dir) / "template"
            initialize_repository(repo)
            nested = repo / "scripts"
            nested.mkdir()

            with self.assertRaisesRegex(BootstrapError, "wrong repository root"):
                collect_repository_state(nested)

    def test_accepts_a_clean_linked_worktree_without_hardcoded_name(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            repo = root / "template"
            worktree = root / "template-feature-01"
            initialize_repository(repo)
            run("git", "worktree", "add", "--detach", str(worktree), "HEAD", cwd=repo)

            state = collect_repository_state(worktree)

            self.assertEqual(state["repo_root"], str(worktree.resolve()))
            self.assertEqual(state["branch"], "(detached)")
            self.assertFalse(state["dirty"])

    def test_reports_dirty_state_without_modifying_it(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo = Path(temp_dir) / "template"
            initialize_repository(repo)
            (repo / "notes.txt").write_text("untracked\n", encoding="utf-8")

            state = collect_repository_state(repo)

            self.assertTrue(state["dirty"])
            self.assertTrue((repo / "notes.txt").exists())


if __name__ == "__main__":
    unittest.main()
