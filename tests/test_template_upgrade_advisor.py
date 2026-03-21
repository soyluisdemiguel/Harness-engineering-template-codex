from __future__ import annotations

import unittest

from scripts.template_upgrade_advisor import (
    build_advice,
    compare_semver,
    parse_changelog_blocks,
)


class TemplateUpgradeAdvisorTest(unittest.TestCase):
    def test_compare_semver(self) -> None:
        self.assertEqual(compare_semver("1.0.0", "1.0.0"), 0)
        self.assertEqual(compare_semver("1.0.1", "1.0.0"), 1)
        self.assertEqual(compare_semver("1.0.0", "1.1.0"), -1)

    def test_parse_changelog_blocks_extracts_entries(self) -> None:
        text = "\n".join(
            [
                "# Template Changelog",
                "",
                "## [1.2.0] - 2026-03-21",
                "Compatibility: MINOR",
                "- Added upgrade assistant",
                "",
                "## [1.1.0] - 2026-03-10",
                "Compatibility: PATCH",
                "- Small fix",
            ]
        )
        entries = parse_changelog_blocks(text)
        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[0]["version"], "1.2.0")
        self.assertEqual(entries[0]["compatibility"], "MINOR")

    def test_build_advice_detects_no_upgrade_needed(self) -> None:
        advice = build_advice(
            baseline_version="1.2.0",
            current_version="1.2.0",
            entries=[
                {"version": "1.2.0", "date": "2026-03-21", "compatibility": "PATCH", "notes": []}
            ],
        )
        self.assertFalse(advice["upgrade_needed"])

    def test_build_advice_detects_highest_compatibility(self) -> None:
        advice = build_advice(
            baseline_version="1.0.0",
            current_version="1.3.0",
            entries=[
                {"version": "1.3.0", "date": "2026-03-21", "compatibility": "MINOR", "notes": []},
                {"version": "1.2.0", "date": "2026-03-14", "compatibility": "PATCH", "notes": []},
                {"version": "1.1.0", "date": "2026-03-10", "compatibility": "MAJOR", "notes": []},
            ],
        )
        self.assertTrue(advice["upgrade_needed"])
        self.assertEqual(advice["highest_compatibility"], "MAJOR")

    def test_build_advice_treats_unknown_as_high_risk(self) -> None:
        advice = build_advice(
            baseline_version="1.0.0",
            current_version="1.1.0",
            entries=[
                {"version": "1.1.0", "date": "2026-03-11", "compatibility": "UNKNOWN", "notes": []},
            ],
        )
        self.assertTrue(advice["upgrade_needed"])
        self.assertEqual(advice["highest_compatibility"], "MAJOR")
        self.assertIn("unknown compatibility", advice["recommended_actions"][0].lower())


if __name__ == "__main__":
    unittest.main()
