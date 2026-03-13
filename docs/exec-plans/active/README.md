---
Status: Active
Owner: Engineering
Last Reviewed: 2026-03-13
Source of Truth For: Rules for active execution plans and in-flight implementation work.
Related Docs: ../../PLANS.md, ../tech-debt-tracker.md, ../../../AGENTS.md
---

# Active Exec Plans

Store in-progress plan files in this directory. Name them `YYYY-MM-DD-HHMM-short-topic.md` and keep them current while work is happening.

Every active plan should:

- use the template in [../template.md](../template.md);
- record the owning branch in frontmatter and in the `Branch and Linked Docs` section;
- link back to a product spec, design doc, or debt item;
- describe verification steps before implementation begins;
- leave `Closed At: TBD` until [../../../scripts/close_plan.py](../../../scripts/close_plan.py) moves it to completed.
