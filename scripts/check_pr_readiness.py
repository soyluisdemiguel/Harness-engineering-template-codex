#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


def run_command(label: str, command: list[str]) -> dict[str, object]:
    completed = subprocess.run(
        command,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    output = "\n".join(
        part.strip() for part in [completed.stdout, completed.stderr] if part.strip()
    )
    return {
        "label": label,
        "command": " ".join(command),
        "ok": completed.returncode == 0,
        "returncode": completed.returncode,
        "output": output,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run a PR readiness checklist for docs/process changes.",
    )
    parser.add_argument(
        "--min-score",
        type=int,
        default=80,
        help="Minimum score threshold for score_workflow_loop.py",
    )
    parser.add_argument(
        "--run-tests",
        action="store_true",
        help="Run skill unit tests as part of readiness checks.",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    checks: list[dict[str, object]] = []
    checks.append(
        run_command(
            "docs_strict",
            [sys.executable, "scripts/validate_docs.py", "--strict"],
        )
    )
    checks.append(
        run_command(
            "workflow_contract",
            [sys.executable, "scripts/check_workflow_contract.py"],
        )
    )
    checks.append(
        run_command(
            "secret_hygiene",
            [sys.executable, "scripts/check_secret_hygiene.py"],
        )
    )
    checks.append(
        run_command(
            "score_gate",
            [sys.executable, "scripts/score_workflow_loop.py", "--min-score", str(args.min_score)],
        )
    )

    if args.run_tests:
        checks.append(
            run_command(
                "test_github_project_sync",
                [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_github_project_sync.py", "-v"],
            )
        )
        checks.append(
            run_command(
                "test_secret_hygiene",
                [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_secret_hygiene.py", "-v"],
            )
        )
        checks.append(
            run_command(
                "test_plan_branch_consistency",
                [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_plan_branch_consistency.py", "-v"],
            )
        )
        checks.append(
            run_command(
                "test_new_project",
                [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_new_project.py", "-v"],
            )
        )
        checks.append(
            run_command(
                "test_run_agent_eval",
                [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_run_agent_eval.py", "-v"],
            )
        )
        checks.append(
            run_command(
                "test_enforce_agent_budget",
                [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_enforce_agent_budget.py", "-v"],
            )
        )
        checks.append(
            run_command(
                "test_check_template_version",
                [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_check_template_version.py", "-v"],
            )
        )
        checks.append(
            run_command(
                "test_template_upgrade_advisor",
                [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_template_upgrade_advisor.py", "-v"],
            )
        )

    ok = all(bool(check["ok"]) for check in checks)
    payload = {"ok": ok, "checks": checks}

    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print("PR readiness: PASS" if ok else "PR readiness: FAIL")
        for check in checks:
            status = "OK" if check["ok"] else "FAIL"
            print(f"- {check['label']}: {status} ({check['command']})")
            if not check["ok"] and check["output"]:
                print(check["output"])

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
