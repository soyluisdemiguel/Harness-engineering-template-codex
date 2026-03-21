from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts import new_project


class NewProjectTest(unittest.TestCase):
    def test_parse_args_supports_dry_run_and_output_dir(self) -> None:
        args = new_project.parse_args(["api", "--dry-run", "--output-dir", "tmp", "--force"])
        self.assertEqual(args.mode, "api")
        self.assertTrue(args.dry_run)
        self.assertEqual(args.output_dir, "tmp")
        self.assertTrue(args.force)

    def test_build_generated_files_contains_env_example(self) -> None:
        files = new_project.build_generated_files("worker", "Demo Project", template_version="1.2.3")
        paths = {generated.path for generated in files}
        self.assertIn(".env.example", paths)
        self.assertIn("README.md", paths)
        self.assertIn("tests/test_smoke.py", paths)
        self.assertIn("TEMPLATE_VERSION", paths)

    def test_main_dry_run_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "demo"
            exit_code = new_project.main(["web", "--dry-run", "--output-dir", str(output_dir)])
            self.assertEqual(exit_code, 0)
            self.assertFalse(output_dir.exists())

    def test_main_generates_expected_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "agent-service-app"
            exit_code = new_project.main(
                ["agent-service", "--output-dir", str(output_dir), "--project-name", "Agent Service App"]
            )
            self.assertEqual(exit_code, 0)
            self.assertTrue((output_dir / ".env.example").is_file())
            self.assertTrue((output_dir / "TEMPLATE_VERSION").is_file())
            self.assertTrue((output_dir / "README.md").is_file())
            self.assertTrue((output_dir / "pyproject.toml").is_file())
            self.assertTrue((output_dir / "tests" / "test_smoke.py").is_file())
            self.assertTrue((output_dir / "src" / "agent_service_app" / "main.py").is_file())

    def test_json_payload_is_stable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "api-app"
            files = new_project.build_generated_files("api", "API App", template_version="1.0.0")
            payload = new_project.payload_for("api", "API App", output_dir, files, True, False)
            encoded = json.dumps(payload, sort_keys=True)
            self.assertIn('"mode": "api"', encoded)
            self.assertIn('"dry_run": true', encoded)

    def test_main_refuses_overwrite_without_force(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "worker-app"
            exit_code = new_project.main(["worker", "--output-dir", str(output_dir)])
            self.assertEqual(exit_code, 0)
            second_exit = new_project.main(["worker", "--output-dir", str(output_dir)])
            self.assertEqual(second_exit, 1)

    def test_main_allows_overwrite_with_force(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "worker-app"
            first_exit = new_project.main(["worker", "--output-dir", str(output_dir)])
            self.assertEqual(first_exit, 0)
            second_exit = new_project.main(["worker", "--output-dir", str(output_dir), "--force"])
            self.assertEqual(second_exit, 0)


if __name__ == "__main__":
    unittest.main()
