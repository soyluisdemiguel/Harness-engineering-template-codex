---
Status: Active
Owner: Engineering
Last Reviewed: 2026-08-19
Source of Truth For: Recurring documentation maintenance workflow and automation checks.
Related Docs: PLANS.md, QUALITY_SCORE.md, ../WORKFLOW.md, design-docs/index.md, product-specs/index.md
---

# Doc Gardening

Run this workflow at least every two weeks and before major releases.

## Automated Checks

- Run `python3 scripts/validate_docs.py`
- Run `python3 scripts/validate_docs.py --strict` before merging documentation workflow changes
- Run `python3 scripts/score_workflow_loop.py` to capture objective workflow trend over time
- Run `python3 scripts/check_plan_branch_consistency.py` when active plans or branch mappings change
- Run `python3 scripts/report_doc_freshness.py --write-report` to generate stale-doc report
- Run `python3 scripts/harvest_decisions.py --write` to refresh decision log from completed plans
- Validate `WORKFLOW.md` placeholders before enabling Symphony automation for a repository clone
- Flag stable governed documents whose `Last Reviewed` date is older than 180 days; review immediately when their behavior or contract changes
- Flag specs without a linked plan when implementation is in progress
- Flag active plans without a completion or supersession path
- Flag specs and design docs whose branch metadata disagrees with their linked plan
- Flag architecture and design docs whose linked local paths no longer exist
- Flag tracker state definitions that drift from the documented workflow contract

## Manual Review

- Remove duplicated policy that drifted away from the source document
- Promote stable decisions from plans into specs, design docs, or architecture
- Demote stale or superseded docs by updating status and adding replacement links
- Refresh the quality score with evidence instead of intuition
- Reconfirm that no credentials or private keys were introduced into tracked documentation or examples

## Output

Each gardening pass should leave:

- updated review dates for touched docs;
- explicit debt entries for unresolved gaps;
- either a closed loop on stale plans or a new follow-up plan;
- a note when workflow orchestration assumptions changed and need downstream template updates.
