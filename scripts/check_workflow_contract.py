#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]

REQUIRED_WORKFLOW_STATES = [
    "Todo",
    "In Progress",
    "Human Review",
    "Rework",
    "Merging",
    "Done",
    "Cancelled",
    "Duplicate",
]

REQUIRED_WORKFLOW_SNIPPETS = [
    "kind: github_projects",
    "token: $GITHUB_TOKEN",
    "after_create",
    "SOURCE_REPO_URL",
]

REQUIRED_AGENT_SNIPPETS = [
    "[WORKFLOW.md](WORKFLOW.md)",
    "python3 scripts/github_project_sync.py show-project",
]


def read_text(relative_path: str) -> str:
    return (REPO_ROOT / relative_path).read_text(encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate workflow contract coherence between WORKFLOW.md and AGENTS.md.",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    workflow_text = read_text("WORKFLOW.md")
    agents_text = read_text("AGENTS.md")

    missing_states = [state for state in REQUIRED_WORKFLOW_STATES if state not in workflow_text]
    missing_workflow_snippets = [
        snippet for snippet in REQUIRED_WORKFLOW_SNIPPETS if snippet not in workflow_text
    ]
    missing_agent_snippets = [snippet for snippet in REQUIRED_AGENT_SNIPPETS if snippet not in agents_text]
    missing_scripts = [
        path
        for path in [
            "scripts/github_project_sync.py",
            "scripts/score_workflow_loop.py",
            "scripts/check_secret_hygiene.py",
            "scripts/check_plan_branch_consistency.py",
        ]
        if not (REPO_ROOT / path).is_file()
    ]

    payload = {
        "ok": not (
            missing_states
            or missing_workflow_snippets
            or missing_agent_snippets
            or missing_scripts
        ),
        "missing_states": missing_states,
        "missing_workflow_snippets": missing_workflow_snippets,
        "missing_agent_snippets": missing_agent_snippets,
        "missing_scripts": missing_scripts,
    }

    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        if payload["ok"]:
            print("Workflow contract check passed.")
        else:
            print("Workflow contract check failed:")
            for state in missing_states:
                print(f"- missing state: {state}")
            for snippet in missing_workflow_snippets:
                print(f"- missing WORKFLOW snippet: {snippet}")
            for snippet in missing_agent_snippets:
                print(f"- missing AGENTS snippet: {snippet}")
            for path in missing_scripts:
                print(f"- missing script: {path}")

    return 0 if payload["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
