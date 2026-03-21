from __future__ import annotations

import unittest

from scripts.github_project_sync import (
    GitHubProjectSyncError,
    build_default_status_options,
    find_project_item,
    find_status_option,
    get_single_select_value,
    get_status_field,
    get_status_option_names,
    parse_issue_reference,
    summarize_project_contract,
)


class GitHubProjectSyncHelpersTest(unittest.TestCase):
    def test_parse_issue_reference_accepts_number(self) -> None:
        self.assertEqual(parse_issue_reference("123"), 123)

    def test_parse_issue_reference_accepts_issue_url(self) -> None:
        self.assertEqual(
            parse_issue_reference("https://github.com/soyluisdemiguel/Harness-engineering-template-codex/issues/45"),
            45,
        )

    def test_parse_issue_reference_rejects_non_issue_url(self) -> None:
        with self.assertRaises(GitHubProjectSyncError):
            parse_issue_reference("https://github.com/soyluisdemiguel/Harness-engineering-template-codex/pull/45")

    def test_build_default_status_options_matches_repo_contract(self) -> None:
        self.assertEqual(
            [option["name"] for option in build_default_status_options()],
            ["Todo", "In Progress", "Human Review", "Rework", "Merging", "Done", "Cancelled", "Duplicate"],
        )

    def test_get_status_field_requires_single_select(self) -> None:
        project = {
            "fields": {
                "nodes": [
                    {
                        "__typename": "ProjectV2Field",
                        "name": "Status",
                    }
                ]
            }
        }
        with self.assertRaises(GitHubProjectSyncError):
            get_status_field(project, "Status")

    def test_get_status_field_returns_named_field(self) -> None:
        project = {
            "fields": {
                "nodes": [
                    {
                        "__typename": "ProjectV2SingleSelectField",
                        "id": "field-status",
                        "name": "Status",
                        "options": [
                            {"id": "todo", "name": "Todo"},
                            {"id": "in-progress", "name": "In Progress"},
                        ],
                    }
                ]
            }
        }
        self.assertEqual(get_status_field(project, "Status")["id"], "field-status")

    def test_get_status_option_names_preserves_order(self) -> None:
        field = {"options": [{"name": "Todo"}, {"name": "In Progress"}, {"name": "Done"}]}
        self.assertEqual(get_status_option_names(field), ["Todo", "In Progress", "Done"])

    def test_summarize_project_contract_reports_missing_states(self) -> None:
        field = {"options": [{"name": "Todo"}, {"name": "In Progress"}, {"name": "Done"}]}
        contract = summarize_project_contract(field)
        self.assertFalse(contract["aligned"])
        self.assertIn("Human Review", contract["missing_names"])
        self.assertEqual(contract["extra_names"], [])

    def test_find_project_item_matches_project_number(self) -> None:
        issue = {
            "projectItems": {
                "nodes": [
                    {"id": "item-1", "project": {"number": 2}},
                    {"id": "item-2", "project": {"number": 7}},
                ]
            }
        }
        self.assertEqual(find_project_item(issue, 7)["id"], "item-2")

    def test_get_single_select_value_returns_field_value(self) -> None:
        item = {
            "fieldValues": {
                "nodes": [
                    {
                        "__typename": "ProjectV2ItemFieldSingleSelectValue",
                        "name": "Human Review",
                        "optionId": "review",
                        "field": {"name": "Status"},
                    }
                ]
            }
        }
        self.assertEqual(get_single_select_value(item, "Status")["name"], "Human Review")

    def test_find_status_option_requires_known_value(self) -> None:
        field = {
            "name": "Status",
            "options": [{"id": "todo", "name": "Todo"}],
        }
        with self.assertRaises(GitHubProjectSyncError):
            find_status_option(field, "Done")


if __name__ == "__main__":
    unittest.main()
