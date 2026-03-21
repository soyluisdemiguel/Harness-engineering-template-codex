from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scripts.check_template_version import validate_template_version


def write_file(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


class CheckTemplateVersionTest(unittest.TestCase):
    def test_validation_passes_for_consistent_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            version_file = root / "TEMPLATE_VERSION"
            changelog_file = root / "TEMPLATE_CHANGELOG.md"
            write_file(version_file, "1.2.3\n")
            write_file(
                changelog_file,
                "\n".join(
                    [
                        "# Template Changelog",
                        "",
                        "## [1.2.3] - 2026-03-21",
                        "Compatibility: PATCH",
                        "",
                        "- [PATCH] Example",
                        "",
                    ]
                ),
            )
            errors = validate_template_version(
                version_path=version_file,
                changelog_path=changelog_file,
            )
            self.assertEqual(errors, [])

    def test_validation_fails_when_current_version_missing_in_changelog(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            version_file = root / "TEMPLATE_VERSION"
            changelog_file = root / "TEMPLATE_CHANGELOG.md"
            write_file(version_file, "1.2.4\n")
            write_file(
                changelog_file,
                "\n".join(
                    [
                        "# Template Changelog",
                        "",
                        "## [1.2.3] - 2026-03-21",
                        "Compatibility: PATCH",
                    ]
                ),
            )
            errors = validate_template_version(
                version_path=version_file,
                changelog_path=changelog_file,
            )
            self.assertTrue(any("has no matching changelog entry" in err for err in errors))

    def test_validation_fails_for_invalid_semver(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            version_file = root / "TEMPLATE_VERSION"
            changelog_file = root / "TEMPLATE_CHANGELOG.md"
            write_file(version_file, "v1.2.3\n")
            write_file(
                changelog_file,
                "\n".join(
                    [
                        "# Template Changelog",
                        "",
                        "## [1.2.3] - 2026-03-21",
                        "Compatibility: PATCH",
                    ]
                ),
            )
            errors = validate_template_version(
                version_path=version_file,
                changelog_path=changelog_file,
            )
            self.assertTrue(any("invalid semver" in err for err in errors))


if __name__ == "__main__":
    unittest.main()
