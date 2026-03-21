#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
PLACEHOLDER_MARKERS = {
    "your_token_here",
    "replace_with",
    "example",
    "placeholder",
    "dummy",
    "<redacted>",
    "secret-hygiene: allow",
}

SENSITIVE_PATH_PATTERNS = [
    re.compile(r"(^|/)\.env($|\.)", re.IGNORECASE),
    re.compile(r"\.pem$", re.IGNORECASE),
    re.compile(r"\.key$", re.IGNORECASE),
    re.compile(r"\.pfx$", re.IGNORECASE),
    re.compile(r"(^|/)id_rsa(\.|$)", re.IGNORECASE),
    re.compile(r"(^|/)id_ed25519(\.|$)", re.IGNORECASE),
]

SECRET_VALUE_PATTERNS = [
    ("github_pat", re.compile(r"github_pat_[A-Za-z0-9_]{20,}")),
    ("ghp", re.compile(r"ghp_[A-Za-z0-9]{20,}")),
    ("openai_sk", re.compile(r"sk-[A-Za-z0-9]{20,}")),
    ("private_key_block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]


@dataclass(frozen=True)
class SecretFinding:
    source: str
    path: str
    kind: str
    detail: str


def run_git(repo_root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=repo_root,
        check=True,
        capture_output=True,
        text=True,
    )


def path_is_sensitive(path: str) -> bool:
    normalized = path.replace("\\", "/")
    return any(pattern.search(normalized) for pattern in SENSITIVE_PATH_PATTERNS)


def is_placeholder_context(text: str) -> bool:
    lowered = text.lower()
    return any(marker in lowered for marker in PLACEHOLDER_MARKERS)


def find_secret_values(text: str) -> list[tuple[str, str]]:
    findings: list[tuple[str, str]] = []
    for kind, pattern in SECRET_VALUE_PATTERNS:
        for match in pattern.finditer(text):
            line_start = text.rfind("\n", 0, match.start()) + 1
            line_end = text.find("\n", match.end())
            if line_end == -1:
                line_end = len(text)
            line = text[line_start:line_end]
            if is_placeholder_context(line):
                continue
            findings.append((kind, match.group(0)))
    return findings


def read_tracked_text(repo_root: Path, path: str) -> str:
    full_path = repo_root / path
    if not full_path.is_file():
        return ""
    raw = full_path.read_bytes()
    if b"\x00" in raw:
        return ""
    return raw.decode("utf-8", errors="ignore")


def read_staged_text(repo_root: Path, path: str) -> str:
    try:
        completed = run_git(repo_root, "show", f":{path}")
    except subprocess.CalledProcessError:
        # Submodule entries and non-text staged objects are not readable via git show :path.
        return ""
    raw = completed.stdout.encode("utf-8", errors="ignore")
    if b"\x00" in raw:
        return ""
    return completed.stdout


def scan_repository(repo_root: Path) -> list[SecretFinding]:
    findings: list[SecretFinding] = []

    tracked_paths = run_git(repo_root, "ls-files").stdout.splitlines()
    staged_paths = run_git(repo_root, "diff", "--cached", "--name-only").stdout.splitlines()

    for path in tracked_paths:
        if path_is_sensitive(path):
            findings.append(
                SecretFinding(
                    source="tracked_path",
                    path=path,
                    kind="sensitive_path",
                    detail="Path name matches sensitive pattern.",
                )
            )

        content = read_tracked_text(repo_root, path)
        for kind, token in find_secret_values(content):
            findings.append(
                SecretFinding(
                    source="tracked_content",
                    path=path,
                    kind=kind,
                    detail=f"Detected possible secret value `{token[:24]}`.",
                )
            )

    for path in staged_paths:
        if path_is_sensitive(path):
            findings.append(
                SecretFinding(
                    source="staged_path",
                    path=path,
                    kind="sensitive_path",
                    detail="Path name matches sensitive pattern.",
                )
            )

        content = read_staged_text(repo_root, path)
        for kind, token in find_secret_values(content):
            findings.append(
                SecretFinding(
                    source="staged_content",
                    path=path,
                    kind=kind,
                    detail=f"Detected possible secret value `{token[:24]}`.",
                )
            )

    deduped: list[SecretFinding] = []
    seen: set[tuple[str, str, str, str]] = set()
    for finding in findings:
        key = (finding.source, finding.path, finding.kind, finding.detail)
        if key in seen:
            continue
        seen.add(key)
        deduped.append(finding)
    return deduped


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Detect sensitive paths and probable credential values in tracked and staged files.",
    )
    parser.add_argument(
        "--repo-root",
        default=str(REPO_ROOT),
        help="Repository root path. Defaults to this script's repo.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON output.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    repo_root = Path(args.repo_root).resolve()

    findings = scan_repository(repo_root)
    payload = {
        "repo_root": str(repo_root),
        "finding_count": len(findings),
        "findings": [
            {
                "source": finding.source,
                "path": finding.path,
                "kind": finding.kind,
                "detail": finding.detail,
            }
            for finding in findings
        ],
    }

    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        if not findings:
            print("Secret hygiene check passed: no sensitive paths or secret-like values found.")
        else:
            print(f"Secret hygiene check failed with {len(findings)} finding(s):")
            for finding in findings:
                print(f"- [{finding.source}] {finding.path} ({finding.kind}): {finding.detail}")

    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
