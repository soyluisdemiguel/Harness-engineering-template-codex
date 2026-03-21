#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass
from typing import Any
from urllib import error, parse, request


GITHUB_GRAPHQL_URL = "https://api.github.com/graphql"
DEFAULT_STATUS_OPTIONS = [
    {"name": "Todo", "color": "GRAY", "description": "Work is queued and has not started yet."},
    {"name": "In Progress", "color": "BLUE", "description": "Implementation is actively in progress."},
    {"name": "Human Review", "color": "PURPLE", "description": "Implementation is ready for a person to review."},
    {"name": "Rework", "color": "ORANGE", "description": "Feedback requires another implementation pass."},
    {"name": "Merging", "color": "YELLOW", "description": "Approved work is in its final landing step."},
    {"name": "Done", "color": "GREEN", "description": "The work is merged and complete."},
    {"name": "Cancelled", "color": "RED", "description": "The work was intentionally stopped."},
    {"name": "Duplicate", "color": "PINK", "description": "The work is tracked elsewhere and should not continue here."},
]

USER_LOOKUP_QUERY = """
query UserLookup($login: String!) {
  user(login: $login) {
    login
  }
}
"""

ORGANIZATION_LOOKUP_QUERY = """
query OrganizationLookup($login: String!) {
  organization(login: $login) {
    login
  }
}
"""

USER_PROJECT_QUERY = """
query UserProjectContext($projectOwner: String!, $projectNumber: Int!) {
  user(login: $projectOwner) {
    login
    projectV2(number: $projectNumber) {
      id
      number
      title
      url
      fields(first: 50) {
        nodes {
          __typename
          ... on ProjectV2FieldCommon {
            id
            name
            dataType
          }
          ... on ProjectV2SingleSelectField {
            options {
              id
              name
            }
          }
        }
      }
      items(first: 1) {
        nodes {
          id
        }
      }
    }
  }
}
"""

ORGANIZATION_PROJECT_QUERY = """
query OrganizationProjectContext($projectOwner: String!, $projectNumber: Int!) {
  organization(login: $projectOwner) {
    login
    projectV2(number: $projectNumber) {
      id
      number
      title
      url
      fields(first: 50) {
        nodes {
          __typename
          ... on ProjectV2FieldCommon {
            id
            name
            dataType
          }
          ... on ProjectV2SingleSelectField {
            options {
              id
              name
            }
          }
        }
      }
      items(first: 1) {
        nodes {
          id
        }
      }
    }
  }
}
"""

ISSUE_QUERY = """
query IssueContext($repoOwner: String!, $repo: String!, $issueNumber: Int!) {
  repository(owner: $repoOwner, name: $repo) {
    issue(number: $issueNumber) {
      id
      number
      title
      url
      state
      projectItems(first: 100) {
        nodes {
          id
          project {
            ... on ProjectV2 {
              id
              number
              title
            }
          }
          fieldValues(first: 20) {
            nodes {
              __typename
              ... on ProjectV2ItemFieldSingleSelectValue {
                name
                optionId
                field {
                  ... on ProjectV2FieldCommon {
                    name
                  }
                }
              }
            }
          }
        }
      }
    }
  }
}
"""

ADD_ITEM_MUTATION = """
mutation AddProjectItem($projectId: ID!, $contentId: ID!) {
  addProjectV2ItemById(input: {projectId: $projectId, contentId: $contentId}) {
    item {
      id
    }
  }
}
"""

UPDATE_STATUS_MUTATION = """
mutation UpdateProjectItemStatus($projectId: ID!, $itemId: ID!, $fieldId: ID!, $optionId: String!) {
  updateProjectV2ItemFieldValue(
    input: {
      projectId: $projectId
      itemId: $itemId
      fieldId: $fieldId
      value: {singleSelectOptionId: $optionId}
    }
  ) {
    projectV2Item {
      id
    }
  }
}
"""

UPDATE_FIELD_OPTIONS_MUTATION = """
mutation UpdateProjectFieldOptions($fieldId: ID!, $fieldName: String!, $options: [ProjectV2SingleSelectFieldOptionInput!]) {
  updateProjectV2Field(
    input: {
      fieldId: $fieldId
      name: $fieldName
      singleSelectOptions: $options
    }
  ) {
    projectV2Field {
      ... on ProjectV2SingleSelectField {
        id
        name
        options {
          id
          name
        }
      }
    }
  }
}
"""


class GitHubProjectSyncError(RuntimeError):
    """Raised when GitHub configuration or API calls fail."""


@dataclass(frozen=True)
class Config:
    token: str
    repo_owner: str
    repo: str
    project_owner: str
    project_number: int
    status_field: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Inspect and synchronize repository issues with a GitHub Project without relying on gh.",
    )
    parser.add_argument(
        "command",
        choices=(
            "show-project",
            "check-project-contract",
            "sync-status-options",
            "show-item",
            "ensure-item",
            "set-status",
        ),
        help="Operation to perform against GitHub Projects.",
    )
    parser.add_argument(
        "--issue",
        help="Issue number or full GitHub issue URL. Required for item-focused commands.",
    )
    parser.add_argument("--status", help="Target status name for set-status.")
    parser.add_argument("--repo-owner", default=os.getenv("GITHUB_OWNER"))
    parser.add_argument("--repo", default=os.getenv("GITHUB_REPO"))
    parser.add_argument("--project-owner", default=os.getenv("GITHUB_PROJECT_OWNER") or os.getenv("GITHUB_OWNER"))
    parser.add_argument("--project-number", default=os.getenv("GITHUB_PROJECT_NUMBER"))
    parser.add_argument("--status-field", default=os.getenv("GITHUB_PROJECT_STATUS_FIELD", "Status"))
    parser.add_argument("--token", default=os.getenv("GITHUB_TOKEN"))
    parser.add_argument("--force", action="store_true", help="Allow status option sync even when the project already has items.")
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format.",
    )
    return parser.parse_args()


def parse_issue_reference(value: str) -> int:
    value = value.strip()
    if value.isdigit():
        return int(value)
    parsed = parse.urlparse(value)
    path_parts = [part for part in parsed.path.split("/") if part]
    if len(path_parts) >= 4 and path_parts[-2] == "issues" and path_parts[-1].isdigit():
        return int(path_parts[-1])
    raise GitHubProjectSyncError(
        "Issue reference must be a number or a GitHub issue URL like "
        "`https://github.com/owner/repo/issues/123`."
    )


def build_default_status_options() -> list[dict[str, str]]:
    return [dict(option) for option in DEFAULT_STATUS_OPTIONS]


def load_config(args: argparse.Namespace) -> Config:
    missing: list[str] = []
    token = (args.token or "").strip()
    repo_owner = (args.repo_owner or "").strip()
    repo = (args.repo or "").strip()
    project_owner = (args.project_owner or "").strip()
    project_number_raw = str(args.project_number or "").strip()
    status_field = (args.status_field or "Status").strip()

    if not token:
        missing.append("GITHUB_TOKEN / --token")
    if not repo_owner:
        missing.append("GITHUB_OWNER / --repo-owner")
    if not repo:
        missing.append("GITHUB_REPO / --repo")
    if not project_owner:
        missing.append("GITHUB_PROJECT_OWNER or GITHUB_OWNER / --project-owner")
    if not project_number_raw:
        missing.append("GITHUB_PROJECT_NUMBER / --project-number")

    if missing:
        raise GitHubProjectSyncError(
            "Missing GitHub Projects configuration: " + ", ".join(missing)
        )

    try:
        project_number = int(project_number_raw)
    except ValueError as exc:
        raise GitHubProjectSyncError("Project number must be an integer.") from exc

    return Config(
        token=token,
        repo_owner=repo_owner,
        repo=repo,
        project_owner=project_owner,
        project_number=project_number,
        status_field=status_field,
    )


def run_graphql(token: str, query: str, variables: dict[str, Any]) -> dict[str, Any]:
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    http_request = request.Request(
        GITHUB_GRAPHQL_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "harness-template-github-project-sync",
        },
        method="POST",
    )
    try:
        with request.urlopen(http_request, timeout=30) as response:
            raw = response.read().decode("utf-8")
    except error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise GitHubProjectSyncError(
            f"GitHub GraphQL request failed with HTTP {exc.code}: {detail}"
        ) from exc
    except error.URLError as exc:
        raise GitHubProjectSyncError(f"GitHub GraphQL request failed: {exc.reason}") from exc

    body = json.loads(raw)
    if "errors" in body:
        messages = ", ".join(problem.get("message", "unknown GraphQL error") for problem in body["errors"])
        raise GitHubProjectSyncError(f"GitHub GraphQL reported errors: {messages}")
    return body["data"]


def lookup_owner_kind(config: Config) -> str:
    try:
        data = run_graphql(config.token, USER_LOOKUP_QUERY, {"login": config.project_owner})
    except GitHubProjectSyncError:
        data = {}
    if (data.get("user") or {}).get("login"):
        return "user"

    try:
        data = run_graphql(config.token, ORGANIZATION_LOOKUP_QUERY, {"login": config.project_owner})
    except GitHubProjectSyncError:
        data = {}
    if (data.get("organization") or {}).get("login"):
        return "organization"

    raise GitHubProjectSyncError(
        f"Could not resolve `{config.project_owner}` as a GitHub user or organization."
    )


def get_project(config: Config) -> dict[str, Any]:
    owner_kind = lookup_owner_kind(config)
    query = USER_PROJECT_QUERY if owner_kind == "user" else ORGANIZATION_PROJECT_QUERY
    root_key = "user" if owner_kind == "user" else "organization"

    try:
        data = run_graphql(
            config.token,
            query,
            {
                "projectOwner": config.project_owner,
                "projectNumber": config.project_number,
            },
        )
    except GitHubProjectSyncError as exc:
        if "Resource not accessible by personal access token" in str(exc):
            raise GitHubProjectSyncError(
                "The GitHub token can read the repository but cannot access Projects v2. "
                "Grant the token Projects read/write access or add the classic `read:project` scope, then try again."
            ) from exc
        raise

    owner = data.get(root_key) or {}
    project = owner.get("projectV2")
    if not project:
        raise GitHubProjectSyncError(
            f"Could not find GitHub Project #{config.project_number} under `{config.project_owner}`."
        )

    project["owner_kind"] = owner_kind
    project["owner_login"] = owner.get("login", config.project_owner)
    return project


def get_issue(config: Config, issue_number: int) -> dict[str, Any]:
    data = run_graphql(
        config.token,
        ISSUE_QUERY,
        {
            "repoOwner": config.repo_owner,
            "repo": config.repo,
            "issueNumber": issue_number,
        },
    )
    repository = data.get("repository") or {}
    issue = repository.get("issue")
    if not issue:
        raise GitHubProjectSyncError(
            f"Could not find issue #{issue_number} in `{config.repo_owner}/{config.repo}`."
        )
    return issue


def get_status_field(project: dict[str, Any], field_name: str) -> dict[str, Any]:
    for node in project.get("fields", {}).get("nodes", []):
        if not node or node.get("name") != field_name:
            continue
        if node.get("__typename") != "ProjectV2SingleSelectField":
            raise GitHubProjectSyncError(
                f"Field `{field_name}` exists on the project but is not a single-select field."
            )
        return node
    available = [node.get("name") for node in project.get("fields", {}).get("nodes", []) if node and node.get("name")]
    raise GitHubProjectSyncError(
        f"Project field `{field_name}` was not found. Available fields: {', '.join(sorted(available)) or 'none'}."
    )


def get_status_option_names(field: dict[str, Any]) -> list[str]:
    return [option["name"] for option in field.get("options", []) if option.get("name")]


def summarize_project_contract(field: dict[str, Any]) -> dict[str, Any]:
    expected_names = [option["name"] for option in DEFAULT_STATUS_OPTIONS]
    current_names = get_status_option_names(field)
    missing = [name for name in expected_names if name not in current_names]
    extra = [name for name in current_names if name not in expected_names]
    return {
        "expected_names": expected_names,
        "current_names": current_names,
        "missing_names": missing,
        "extra_names": extra,
        "aligned": current_names == expected_names,
    }


def find_project_item(issue: dict[str, Any], project_number: int) -> dict[str, Any] | None:
    for item in issue.get("projectItems", {}).get("nodes", []):
        project = item.get("project") or {}
        if project.get("number") == project_number:
            return item
    return None


def get_single_select_value(item: dict[str, Any], field_name: str) -> dict[str, str] | None:
    for node in item.get("fieldValues", {}).get("nodes", []):
        if node.get("__typename") != "ProjectV2ItemFieldSingleSelectValue":
            continue
        field = node.get("field") or {}
        if field.get("name") == field_name:
            return {
                "name": node.get("name") or "",
                "option_id": node.get("optionId") or "",
            }
    return None


def find_status_option(field: dict[str, Any], status_name: str) -> dict[str, str]:
    for option in field.get("options", []):
        if option.get("name") == status_name:
            return {"id": option["id"], "name": option["name"]}
    available = [option.get("name") for option in field.get("options", []) if option.get("name")]
    raise GitHubProjectSyncError(
        f"Status `{status_name}` is not available in field `{field.get('name')}`. "
        f"Available options: {', '.join(available) or 'none'}."
    )


def ensure_item(config: Config, project: dict[str, Any], issue: dict[str, Any]) -> dict[str, Any]:
    existing = find_project_item(issue, config.project_number)
    if existing:
        return existing

    data = run_graphql(
        config.token,
        ADD_ITEM_MUTATION,
        {
            "projectId": project["id"],
            "contentId": issue["id"],
        },
    )
    item = data["addProjectV2ItemById"]["item"]
    refreshed_issue = get_issue(config, issue["number"])
    refreshed_item = find_project_item(refreshed_issue, config.project_number)
    return refreshed_item or item


def update_status(
    config: Config,
    project: dict[str, Any],
    item: dict[str, Any],
    status_field: dict[str, Any],
    target_status: str,
) -> dict[str, Any]:
    option = find_status_option(status_field, target_status)
    run_graphql(
        config.token,
        UPDATE_STATUS_MUTATION,
        {
            "projectId": project["id"],
            "itemId": item["id"],
            "fieldId": status_field["id"],
            "optionId": option["id"],
        },
    )
    return option


def sync_status_options(config: Config, project: dict[str, Any], status_field: dict[str, Any], *, force: bool) -> dict[str, Any]:
    if project.get("items", {}).get("nodes") and not force:
        raise GitHubProjectSyncError(
            "The project already contains items. Refusing to replace status options without `--force`."
        )
    run_graphql(
        config.token,
        UPDATE_FIELD_OPTIONS_MUTATION,
        {
            "fieldId": status_field["id"],
            "fieldName": status_field["name"],
            "options": build_default_status_options(),
        },
    )
    updated_project = get_project(config)
    updated_field = get_status_field(updated_project, config.status_field)
    return {
        "project": updated_project,
        "status_field": updated_field,
        "contract": summarize_project_contract(updated_field),
    }


def text_project(project: dict[str, Any], status_field: dict[str, Any]) -> str:
    options = ", ".join(option["name"] for option in status_field.get("options", [])) or "none"
    return "\n".join(
        [
            f"Project #{project['number']}: {project['title']}",
            f"Owner: {project['owner_login']} ({project['owner_kind']})",
            f"URL: {project['url']}",
            f"Status field: {status_field['name']}",
            f"Status options: {options}",
        ]
    )


def text_issue(issue: dict[str, Any], item: dict[str, Any] | None, status_field_name: str) -> str:
    lines = [
        f"Issue #{issue['number']}: {issue['title']}",
        f"URL: {issue['url']}",
        f"State: {issue['state']}",
    ]
    if not item:
        lines.append("Project item: missing")
        return "\n".join(lines)

    status = get_single_select_value(item, status_field_name)
    lines.append(f"Project item: {item['id']}")
    lines.append(f"Status: {status['name'] if status else 'unset'}")
    return "\n".join(lines)


def text_contract(contract: dict[str, Any]) -> str:
    lines = [
        f"Aligned: {'yes' if contract['aligned'] else 'no'}",
        f"Expected: {', '.join(contract['expected_names'])}",
        f"Current: {', '.join(contract['current_names']) or 'none'}",
    ]
    if contract["missing_names"]:
        lines.append(f"Missing: {', '.join(contract['missing_names'])}")
    if contract["extra_names"]:
        lines.append(f"Extra: {', '.join(contract['extra_names'])}")
    return "\n".join(lines)


def emit(payload: dict[str, Any], output_format: str) -> None:
    if output_format == "json":
        print(json.dumps(payload, indent=2, sort_keys=True))
        return

    kind = payload["kind"]
    if kind == "project":
        print(text_project(payload["project"], payload["status_field"]))
    elif kind == "project-contract":
        print(text_contract(payload["contract"]))
    elif kind == "project-sync":
        print("Project status options synced successfully.")
        print(text_contract(payload["contract"]))
    elif kind == "issue":
        print(text_issue(payload["issue"], payload.get("item"), payload["status_field_name"]))
    elif kind == "set-status":
        print(
            f"Updated issue #{payload['issue']['number']} to `{payload['status']['name']}` "
            f"in project #{payload['project']['number']}."
        )
    else:
        print(json.dumps(payload, indent=2, sort_keys=True))


def main() -> int:
    args = parse_args()

    try:
        config = load_config(args)
        project = get_project(config)
        status_field = get_status_field(project, config.status_field)

        if args.command == "show-project":
            emit(
                {
                    "kind": "project",
                    "project": project,
                    "status_field": status_field,
                },
                args.format,
            )
            return 0

        if args.command == "check-project-contract":
            emit(
                {
                    "kind": "project-contract",
                    "project": project,
                    "status_field": status_field,
                    "contract": summarize_project_contract(status_field),
                },
                args.format,
            )
            return 0

        if args.command == "sync-status-options":
            payload = sync_status_options(config, project, status_field, force=args.force)
            emit(
                {
                    "kind": "project-sync",
                    **payload,
                },
                args.format,
            )
            return 0

        if not args.issue:
            raise GitHubProjectSyncError("--issue is required for this command.")

        issue_number = parse_issue_reference(args.issue)
        issue = get_issue(config, issue_number)

        if args.command == "show-item":
            emit(
                {
                    "kind": "issue",
                    "issue": issue,
                    "item": find_project_item(issue, config.project_number),
                    "status_field_name": config.status_field,
                },
                args.format,
            )
            return 0

        item = ensure_item(config, project, issue)

        if args.command == "ensure-item":
            refreshed_issue = get_issue(config, issue_number)
            emit(
                {
                    "kind": "issue",
                    "issue": refreshed_issue,
                    "item": find_project_item(refreshed_issue, config.project_number),
                    "status_field_name": config.status_field,
                },
                args.format,
            )
            return 0

        if not args.status:
            raise GitHubProjectSyncError("--status is required for set-status.")

        option = update_status(config, project, item, status_field, args.status)
        refreshed_issue = get_issue(config, issue_number)
        emit(
            {
                "kind": "set-status",
                "issue": refreshed_issue,
                "project": project,
                "item": find_project_item(refreshed_issue, config.project_number),
                "status": option,
                "status_field_name": config.status_field,
            },
            args.format,
        )
        return 0
    except GitHubProjectSyncError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
