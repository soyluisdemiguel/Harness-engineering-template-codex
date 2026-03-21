from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.check_secret_hygiene import find_secret_values, path_is_sensitive, scan_repository


def run_git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    )


def init_repo() -> Path:
    temp_dir = Path(tempfile.mkdtemp(prefix="secret-hygiene-test-"))
    run_git(temp_dir, "init")
    run_git(temp_dir, "config", "user.email", "tests@example.com")
    run_git(temp_dir, "config", "user.name", "tests")
    (temp_dir / "README.md").write_text("baseline\n", encoding="utf-8")
    run_git(temp_dir, "add", "README.md")
    run_git(temp_dir, "commit", "-m", "baseline")
    return temp_dir


class SecretHygieneTest(unittest.TestCase):
    def test_path_pattern_detects_sensitive_names(self) -> None:
        self.assertTrue(path_is_sensitive(".env"))
        self.assertTrue(path_is_sensitive("keys/private.pem"))
        self.assertTrue(path_is_sensitive("id_ed25519"))
        self.assertFalse(path_is_sensitive("docs/notes.md"))

    def test_placeholder_token_is_ignored(self) -> None:
        text = "GITHUB_TOKEN=your_token_here\n"
        self.assertEqual(find_secret_values(text), [])

    def test_tracked_sensitive_path_is_reported(self) -> None:
        repo = init_repo()
        (repo / "secrets.pem").write_text("not-a-key\n", encoding="utf-8")
        run_git(repo, "add", "secrets.pem")
        run_git(repo, "commit", "-m", "add pem")

        findings = scan_repository(repo)
        self.assertTrue(any(f.path == "secrets.pem" and f.kind == "sensitive_path" for f in findings))

    def test_staged_secret_value_is_ignored_with_allow_marker(self) -> None:
        repo = init_repo()
        (repo / "notes.txt").write_text(
            "token=ghp_abcdefghijklmnopqrstuvwxyz12345 # secret-hygiene: allow-test-fixture\n",
            encoding="utf-8",
        )
        run_git(repo, "add", "notes.txt")

        findings = scan_repository(repo)
        self.assertFalse(any(f.path == "notes.txt" and f.kind == "ghp" for f in findings))

    def test_staged_secret_value_is_reported_without_allow_marker(self) -> None:
        repo = init_repo()
        token = "ghp_" + ("a" * 29)
        (repo / "notes.txt").write_text(f"token={token}\n", encoding="utf-8")
        run_git(repo, "add", "notes.txt")

        findings = scan_repository(repo)
        self.assertTrue(any(f.path == "notes.txt" and f.kind == "ghp" for f in findings))


if __name__ == "__main__":
    unittest.main()
