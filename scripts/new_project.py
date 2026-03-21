#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path


MODE_CHOICES = ("api", "web", "worker", "agent-service")
REPO_ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class GeneratedFile:
    path: str
    content: str


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scaffold a minimal project layout from this repository template.",
    )
    parser.add_argument("mode", choices=MODE_CHOICES, help="Starter archetype to scaffold.")
    parser.add_argument(
        "--output-dir",
        default=".",
        help="Target directory for the generated project layout.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the planned file structure without writing files.",
    )
    parser.add_argument(
        "--project-name",
        help="Optional display name used in generated files. Defaults to output directory name.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable output.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Allow overwriting files that already exist in the target directory.",
    )
    return parser.parse_args(argv)


def normalize_project_name(output_dir: Path, explicit_name: str | None) -> str:
    if explicit_name:
        return explicit_name.strip()
    return output_dir.resolve().name or "new-project"


def mode_description(mode: str) -> str:
    return {
        "api": "HTTP API service scaffold.",
        "web": "Frontend web application scaffold.",
        "worker": "Background worker scaffold.",
        "agent-service": "Agent-oriented service scaffold.",
    }[mode]


def current_template_version() -> str:
    version_file = REPO_ROOT / "TEMPLATE_VERSION"
    if not version_file.is_file():
        return "0.0.0"
    return version_file.read_text(encoding="utf-8").strip() or "0.0.0"


def build_generated_files(mode: str, project_name: str, template_version: str) -> list[GeneratedFile]:
    package_name = project_name.lower().replace(" ", "_").replace("-", "_")
    main_body = {
        "api": (
            'def main() -> None:\n'
            f'    print("Starting {project_name} API service")\n'
        ),
        "web": (
            'def main() -> None:\n'
            f'    print("Starting {project_name} web app")\n'
        ),
        "worker": (
            'def main() -> None:\n'
            f'    print("Starting {project_name} worker")\n'
        ),
        "agent-service": (
            'def main() -> None:\n'
            f'    print("Starting {project_name} agent service")\n'
        ),
    }[mode]

    readme = f"""# {project_name}

Mode: `{mode}`

## What You Got

- Minimal reproducible scaffold for `{mode}`
- `.env.example` with starter variables
- `src/{package_name}/main.py` entrypoint
- `tests/test_smoke.py` smoke test

## Time-to-First-Green Proxy

Measure time from scaffold command start until this passes:

```bash
python -m unittest discover -s tests -v
```

Record:

- scaffold start timestamp
- first successful test timestamp
- mode used
- whether any generated file needed manual fixes
"""

    env_example = f"""APP_NAME={project_name}
APP_MODE={mode}
LOG_LEVEL=INFO
PORT=8000
"""

    smoke_test = f"""from src.{package_name}.main import main


def test_smoke() -> None:
    main()
"""

    pyproject = f"""[project]
name = "{project_name.lower().replace(' ', '-')}"
version = "0.1.0"
description = "{mode_description(mode)}"
requires-python = ">=3.10"
"""

    return [
        GeneratedFile("README.md", readme),
        GeneratedFile(".env.example", env_example),
        GeneratedFile("TEMPLATE_VERSION", f"{template_version}\n"),
        GeneratedFile("pyproject.toml", pyproject),
        GeneratedFile(f"src/{package_name}/__init__.py", ""),
        GeneratedFile(f"src/{package_name}/main.py", main_body),
        GeneratedFile("tests/test_smoke.py", smoke_test),
    ]


def materialize(files: list[GeneratedFile], output_dir: Path, *, force: bool) -> None:
    for generated in files:
        target = output_dir / generated.path
        if target.exists() and not force:
            raise FileExistsError(
                f"Refusing to overwrite existing file: {target}. Re-run with --force to overwrite."
            )
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(generated.content, encoding="utf-8")


def payload_for(
    mode: str,
    project_name: str,
    output_dir: Path,
    files: list[GeneratedFile],
    dry_run: bool,
    force: bool,
) -> dict:
    return {
        "mode": mode,
        "project_name": project_name,
        "output_dir": str(output_dir.resolve()),
        "dry_run": dry_run,
        "force": force,
        "file_count": len(files),
        "files": [generated.path for generated in files],
    }


def emit(payload: dict, as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2, sort_keys=True))
        return
    action = "Planned" if payload["dry_run"] else "Generated"
    print(f"{action} {payload['file_count']} files for `{payload['mode']}` in {payload['output_dir']}")
    for path in payload["files"]:
        print(f"- {path}")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    output_dir = Path(args.output_dir)
    project_name = normalize_project_name(output_dir, args.project_name)
    files = build_generated_files(
        args.mode,
        project_name,
        template_version=current_template_version(),
    )
    if not args.dry_run:
        try:
            materialize(files, output_dir, force=args.force)
        except FileExistsError as exc:
            print(f"ERROR: {exc}")
            return 1
    emit(
        payload_for(args.mode, project_name, output_dir, files, args.dry_run, args.force),
        args.json,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
