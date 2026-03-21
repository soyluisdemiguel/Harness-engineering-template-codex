#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n?", re.DOTALL)
MAX_DOC_AGE_DAYS = 45

CORE_DOCS_WITH_REVIEW = [
    "AGENTS.md",
    "ARCHITECTURE.md",
    "docs/PLANS.md",
    "docs/DOC_GARDENING.md",
    "docs/QUALITY_SCORE.md",
    "docs/RELIABILITY.md",
    "docs/SECURITY.md",
]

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

REQUIRED_AGENTS_SNIPPETS = [
    "[WORKFLOW.md](WORKFLOW.md)",
    "python3 scripts/validate_docs.py",
    "python3 scripts/create_workstream.py --help",
    "python3 scripts/score_workflow_loop.py",
]

REQUIRED_OPERATION_SCRIPTS = [
    "scripts/check_workflow_contract.py",
    "scripts/check_pr_readiness.py",
    "scripts/report_doc_freshness.py",
    "scripts/harvest_decisions.py",
    "scripts/bootstrap_template.py",
    "scripts/track_quality_trend.py",
    "scripts/log_improvement_cost.py",
]

SENSITIVE_PATH_PATTERNS = [
    re.compile(r"(^|/)\.env($|\.)", re.IGNORECASE),
    re.compile(r"\.pem$", re.IGNORECASE),
    re.compile(r"\.key$", re.IGNORECASE),
    re.compile(r"(^|/)id_rsa(\.|$)", re.IGNORECASE),
    re.compile(r"(^|/)id_ed25519(\.|$)", re.IGNORECASE),
]


@dataclass
class ScoreBreakdown:
    docs_validation: int
    freshness: int
    workflow_contract: int
    agents_contract: int
    secret_hygiene: int
    operations_tooling: int

    @property
    def total(self) -> int:
        return (
            self.docs_validation
            + self.freshness
            + self.workflow_contract
            + self.agents_contract
            + self.secret_hygiene
            + self.operations_tooling
        )


def read_text(relative_path: str) -> str:
    return (REPO_ROOT / relative_path).read_text(encoding="utf-8")


def parse_frontmatter_metadata(relative_path: str) -> dict[str, str]:
    text = read_text(relative_path)
    match = FRONTMATTER_RE.match(text)
    if not match:
        raise ValueError(f"{relative_path}: missing frontmatter")
    metadata: dict[str, str] = {}
    for raw_line in match.group(1).splitlines():
        if ":" not in raw_line:
            continue
        key, value = raw_line.split(":", 1)
        metadata[key.strip()] = value.strip()
    return metadata


def run_validate_docs() -> tuple[bool, str]:
    completed = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "validate_docs.py"), "--strict"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    output = "\n".join(part for part in [completed.stdout, completed.stderr] if part).strip()
    return completed.returncode == 0, output


def compute_freshness() -> tuple[int, list[str]]:
    stale_docs: list[str] = []
    today = date.today()
    for relative_path in CORE_DOCS_WITH_REVIEW:
        metadata = parse_frontmatter_metadata(relative_path)
        reviewed_raw = metadata.get("Last Reviewed")
        if not reviewed_raw:
            stale_docs.append(f"{relative_path}: missing Last Reviewed")
            continue
        try:
            reviewed_date = datetime.strptime(reviewed_raw, "%Y-%m-%d").date()
        except ValueError:
            stale_docs.append(f"{relative_path}: invalid Last Reviewed `{reviewed_raw}`")
            continue
        age_days = (today - reviewed_date).days
        if age_days > MAX_DOC_AGE_DAYS:
            stale_docs.append(f"{relative_path}: stale ({age_days} days)")
    score = max(0, 10 - 2 * len(stale_docs))
    return score, stale_docs


def score_workflow_contract() -> tuple[int, dict[str, list[str]]]:
    workflow_text = read_text("WORKFLOW.md")
    missing_states = [state for state in REQUIRED_WORKFLOW_STATES if state not in workflow_text]
    missing_snippets = [snippet for snippet in REQUIRED_WORKFLOW_SNIPPETS if snippet not in workflow_text]

    state_points = max(0, 10 - 2 * len(missing_states))
    snippet_points = max(0, 10 - 3 * len(missing_snippets))
    score = state_points + snippet_points
    return score, {
        "missing_states": missing_states,
        "missing_snippets": missing_snippets,
    }


def score_agents_contract() -> tuple[int, list[str]]:
    agents_text = read_text("AGENTS.md")
    missing = [snippet for snippet in REQUIRED_AGENTS_SNIPPETS if snippet not in agents_text]
    score = max(0, 15 - 4 * len(missing))
    return score, missing


def tracked_sensitive_paths() -> list[str]:
    completed = subprocess.run(
        ["git", "ls-files"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    tracked = [line.strip() for line in completed.stdout.splitlines() if line.strip()]
    flagged: list[str] = []
    for path in tracked:
        normalized = path.replace("\\", "/")
        if any(pattern.search(normalized) for pattern in SENSITIVE_PATH_PATTERNS):
            flagged.append(path)
    return sorted(set(flagged))


def score_operations_tooling() -> tuple[int, dict[str, object]]:
    missing_scripts = [path for path in REQUIRED_OPERATION_SCRIPTS if not (REPO_ROOT / path).is_file()]
    script_points = max(0, 14 - 2 * len(missing_scripts))

    workflow_contract_ok = False
    if (REPO_ROOT / "scripts/check_workflow_contract.py").is_file():
        completed = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts/check_workflow_contract.py")],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        workflow_contract_ok = completed.returncode == 0
    bonus_points = 6 if workflow_contract_ok else 0

    return script_points + bonus_points, {
        "missing_operation_scripts": missing_scripts,
        "workflow_contract_check_passed": workflow_contract_ok,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Score repo workflow quality using an autoresearch-style objective function.",
    )
    parser.add_argument(
        "--min-score",
        type=int,
        help="Exit non-zero when score is below this threshold.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON output.",
    )
    parser.add_argument(
        "--score-only",
        action="store_true",
        help="Print only the integer score for quick optimization loops.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    docs_ok, docs_output = run_validate_docs()
    docs_score = 25 if docs_ok else 0

    freshness_score, stale_docs = compute_freshness()
    workflow_score, workflow_missing = score_workflow_contract()
    agents_score, missing_agents = score_agents_contract()
    sensitive_paths = tracked_sensitive_paths()
    secret_score = 10 if not sensitive_paths else 0
    operations_score, operations_details = score_operations_tooling()

    breakdown = ScoreBreakdown(
        docs_validation=docs_score,
        freshness=freshness_score,
        workflow_contract=workflow_score,
        agents_contract=agents_score,
        secret_hygiene=secret_score,
        operations_tooling=operations_score,
    )

    payload = {
        "score": breakdown.total,
        "max_score": 100,
        "breakdown": {
            "docs_validation": breakdown.docs_validation,
            "freshness": breakdown.freshness,
            "workflow_contract": breakdown.workflow_contract,
            "agents_contract": breakdown.agents_contract,
            "secret_hygiene": breakdown.secret_hygiene,
            "operations_tooling": breakdown.operations_tooling,
        },
        "details": {
            "validate_docs_passed": docs_ok,
            "stale_docs": stale_docs,
            "missing_workflow_states": workflow_missing["missing_states"],
            "missing_workflow_snippets": workflow_missing["missing_snippets"],
            "missing_agents_snippets": missing_agents,
            "tracked_sensitive_paths": sensitive_paths,
            "missing_operation_scripts": operations_details["missing_operation_scripts"],
            "workflow_contract_check_passed": operations_details["workflow_contract_check_passed"],
            "validate_docs_output": docs_output,
        },
    }

    if args.score_only:
        print(payload["score"])
    elif args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(f"Workflow Loop Score: {payload['score']}/100")
        print(f"- docs_validation: {breakdown.docs_validation}/25")
        print(f"- freshness: {breakdown.freshness}/10")
        print(f"- workflow_contract: {breakdown.workflow_contract}/20")
        print(f"- agents_contract: {breakdown.agents_contract}/15")
        print(f"- secret_hygiene: {breakdown.secret_hygiene}/10")
        print(f"- operations_tooling: {breakdown.operations_tooling}/20")
        if stale_docs:
            print("Stale docs:")
            for item in stale_docs:
                print(f"  - {item}")
        if workflow_missing["missing_states"] or workflow_missing["missing_snippets"]:
            print("Workflow contract gaps:")
            for state in workflow_missing["missing_states"]:
                print(f"  - Missing state: {state}")
            for snippet in workflow_missing["missing_snippets"]:
                print(f"  - Missing snippet: {snippet}")
        if missing_agents:
            print("AGENTS.md gaps:")
            for snippet in missing_agents:
                print(f"  - Missing snippet: {snippet}")
        if sensitive_paths:
            print("Tracked sensitive-looking paths:")
            for path in sensitive_paths:
                print(f"  - {path}")
        if operations_details["missing_operation_scripts"]:
            print("Missing operation scripts:")
            for path in operations_details["missing_operation_scripts"]:
                print(f"  - {path}")

    if args.min_score is not None and payload["score"] < args.min_score:
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
