#!/usr/bin/env python3

from __future__ import annotations

import argparse
import re
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SEMVER_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
ENTRY_RE = re.compile(r"^## \[(\d+\.\d+\.\d+)\] - (\d{4}-\d{2}-\d{2})$")
COMPAT_RE = re.compile(r"^Compatibility:\s*(PATCH|MINOR|MAJOR)\s*$")


def parse_semver(value: str) -> tuple[int, int, int]:
    match = SEMVER_RE.match(value.strip())
    if not match:
        raise ValueError(f"invalid semver `{value}`")
    return tuple(int(part) for part in match.groups())


def extract_changelog_entries(changelog_text: str) -> dict[str, dict[str, str]]:
    entries: dict[str, dict[str, str]] = {}
    lines = changelog_text.splitlines()
    for idx, line in enumerate(lines):
        header_match = ENTRY_RE.match(line.strip())
        if not header_match:
            continue
        version = header_match.group(1)
        compat = None
        for next_idx in range(idx + 1, len(lines)):
            candidate = lines[next_idx].strip()
            if candidate.startswith("## ["):
                break
            compat_match = COMPAT_RE.match(candidate)
            if compat_match:
                compat = compat_match.group(1)
                break
        entries[version] = {"compatibility": compat or ""}
    return entries


def validate_template_version(
    *,
    version_path: Path,
    changelog_path: Path,
) -> list[str]:
    errors: list[str] = []
    if not version_path.exists():
        return [f"Missing version file: {version_path}"]
    if not changelog_path.exists():
        return [f"Missing changelog file: {changelog_path}"]

    version_text = version_path.read_text(encoding="utf-8").strip()
    changelog_text = changelog_path.read_text(encoding="utf-8")

    try:
        parse_semver(version_text)
    except ValueError as exc:
        errors.append(str(exc))

    if not changelog_text.lstrip().startswith("# Template Changelog"):
        errors.append("TEMPLATE_CHANGELOG.md must start with `# Template Changelog`.")

    entries = extract_changelog_entries(changelog_text)
    if not entries:
        errors.append("No valid changelog entries found. Expected `## [x.y.z] - YYYY-MM-DD`.")
        return errors

    if version_text not in entries:
        errors.append(f"Current TEMPLATE_VERSION `{version_text}` has no matching changelog entry.")
    else:
        compatibility = entries[version_text]["compatibility"]
        if compatibility not in {"PATCH", "MINOR", "MAJOR"}:
            errors.append(
                f"Entry `{version_text}` must define `Compatibility: PATCH|MINOR|MAJOR`."
            )

    for version in entries:
        try:
            parse_semver(version)
        except ValueError:
            errors.append(f"Invalid changelog version: {version}")

    return errors


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate TEMPLATE_VERSION and TEMPLATE_CHANGELOG consistency.",
    )
    parser.add_argument(
        "--version-file",
        default=str(REPO_ROOT / "TEMPLATE_VERSION"),
        help="Path to template version file.",
    )
    parser.add_argument(
        "--changelog-file",
        default=str(REPO_ROOT / "TEMPLATE_CHANGELOG.md"),
        help="Path to template changelog file.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    errors = validate_template_version(
        version_path=Path(args.version_file),
        changelog_path=Path(args.changelog_file),
    )
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("Template version contract validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
