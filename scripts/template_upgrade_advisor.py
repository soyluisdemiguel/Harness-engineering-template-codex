#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.check_template_version import (  # noqa: E402
    COMPAT_RE,
    ENTRY_RE,
    parse_semver,
    validate_template_version,
)


def compare_semver(left: str, right: str) -> int:
    l = parse_semver(left)
    r = parse_semver(right)
    if l < r:
        return -1
    if l > r:
        return 1
    return 0


def parse_changelog_blocks(changelog_text: str) -> list[dict[str, str]]:
    lines = changelog_text.splitlines()
    entries: list[dict[str, str]] = []
    for idx, line in enumerate(lines):
        header = ENTRY_RE.match(line.strip())
        if not header:
            continue
        version = header.group(1)
        date = header.group(2)
        compatibility = ""
        notes: list[str] = []
        for next_idx in range(idx + 1, len(lines)):
            candidate = lines[next_idx]
            stripped = candidate.strip()
            if stripped.startswith("## ["):
                break
            compat = COMPAT_RE.match(stripped)
            if compat:
                compatibility = compat.group(1)
            if stripped.startswith("- "):
                notes.append(stripped[2:])
        entries.append(
            {
                "version": version,
                "date": date,
                "compatibility": compatibility or "UNKNOWN",
                "notes": notes,
            }
        )
    return entries


def highest_compatibility(levels: list[str]) -> str:
    priority = {"PATCH": 1, "MINOR": 2, "MAJOR": 3, "UNKNOWN": 4}
    best = "PATCH"
    for level in levels:
        normalized = level if level in priority else "UNKNOWN"
        if priority[normalized] > priority[best]:
            best = normalized
    return "MAJOR" if best == "UNKNOWN" else best


def recommendation_for_level(level: str) -> list[str]:
    if level == "MAJOR":
        return [
            "Manual migration planning required before applying template updates.",
            "Run targeted compatibility checks and update child-repo docs before merge.",
            "Roll out in stages and keep rollback notes for each downstream repo.",
        ]
    if level == "MINOR":
        return [
            "Review additive changes and adopt in a feature branch.",
            "Run validation scripts and update local process docs as needed.",
            "Track adoption outcome with autoresearch score and upgrade notes.",
        ]
    return [
        "Apply update with standard validation checks.",
        "Confirm no local overrides conflict with patch-level changes.",
        "Record adoption timestamp for trend tracking.",
    ]


def build_advice(
    *,
    baseline_version: str,
    current_version: str,
    entries: list[dict[str, str]],
) -> dict:
    relevant = [
        entry
        for entry in entries
        if compare_semver(entry["version"], baseline_version) > 0
        and compare_semver(entry["version"], current_version) <= 0
    ]
    if not relevant:
        return {
            "baseline_version": baseline_version,
            "current_version": current_version,
            "upgrade_needed": False,
            "highest_compatibility": "PATCH",
            "recommended_actions": ["No upgrade needed; baseline already matches current template version."],
            "relevant_releases": [],
            "autoresearch_measurement": {
                "adoption_metric": "repos_upgraded / repos_total",
                "compatibility_metric": "post-upgrade check pass rate",
            },
        }

    compat_levels = [entry.get("compatibility", "UNKNOWN") for entry in relevant]
    highest = highest_compatibility(compat_levels or ["PATCH"])
    recommended_actions = recommendation_for_level(highest)
    if any(level not in {"PATCH", "MINOR", "MAJOR"} for level in compat_levels):
        recommended_actions.insert(
            0,
            "At least one release has unknown compatibility; treat upgrade impact as high risk until classified.",
        )
    return {
        "baseline_version": baseline_version,
        "current_version": current_version,
        "upgrade_needed": True,
        "highest_compatibility": highest,
        "recommended_actions": recommended_actions,
        "relevant_releases": relevant,
        "autoresearch_measurement": {
            "adoption_metric": "repos_upgraded / repos_total",
            "compatibility_metric": "post-upgrade check pass rate",
        },
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Read-only advisor for template upgrades from baseline to current version.",
    )
    parser.add_argument("--baseline-version", required=True, help="Baseline template version used by a child repository.")
    parser.add_argument(
        "--current-version-file",
        default=str(REPO_ROOT / "TEMPLATE_VERSION"),
        help="Path to current template version file.",
    )
    parser.add_argument(
        "--changelog-file",
        default=str(REPO_ROOT / "TEMPLATE_CHANGELOG.md"),
        help="Path to template changelog file.",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    current_version_file = Path(args.current_version_file)
    changelog_file = Path(args.changelog_file)

    contract_errors = validate_template_version(
        version_path=current_version_file,
        changelog_path=changelog_file,
    )
    if contract_errors:
        for error in contract_errors:
            print(f"ERROR: {error}")
        return 1

    try:
        parse_semver(args.baseline_version)
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 1

    current_version = current_version_file.read_text(encoding="utf-8").strip()
    changelog_text = changelog_file.read_text(encoding="utf-8")
    entries = parse_changelog_blocks(changelog_text)
    advice = build_advice(
        baseline_version=args.baseline_version,
        current_version=current_version,
        entries=entries,
    )

    if args.format == "json":
        print(json.dumps(advice, indent=2, sort_keys=True))
        return 0

    print(f"Baseline: {advice['baseline_version']}")
    print(f"Current: {advice['current_version']}")
    print(f"Upgrade needed: {'yes' if advice['upgrade_needed'] else 'no'}")
    print(f"Highest compatibility impact: {advice['highest_compatibility']}")
    if advice["relevant_releases"]:
        print("Relevant releases:")
        for entry in advice["relevant_releases"]:
            print(f"- {entry['version']} ({entry['compatibility']}) on {entry['date']}")
    print("Recommended actions:")
    for action in advice["recommended_actions"]:
        print(f"- {action}")
    print("Autoresearch measurement hooks:")
    print(f"- adoption_metric: {advice['autoresearch_measurement']['adoption_metric']}")
    print(f"- compatibility_metric: {advice['autoresearch_measurement']['compatibility_metric']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
