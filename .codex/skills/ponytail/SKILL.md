---
name: ponytail
description: Apply a minimal-change gate before implementation or substantial review handoff; use when the solution shape is still open and unnecessary code, dependencies, or scope are plausible.
---

# Ponytail

Choose the smallest solution that satisfies the real contract and remains safe.

## Gate

Before editing, decide in this order:

1. Can the goal be met without code?
2. Can existing code or configuration meet it?
3. Can the standard library or a native platform capability meet it?
4. Can an already-installed dependency meet it?
5. If code is still required, what is the smallest verifiable change?

State the result as:

- approach: no code, reuse, or minimal new code;
- minimum files to touch;
- explicit non-goals;
- one executable check that would fail if the change is wrong.

## Boundaries

- Prefer deletion or reuse over new abstractions, dependencies, boilerplate, or files.
- Do not use the gate to omit security, input validation, accessibility, privacy, error handling, or required tests.
- If risk or scope grows during implementation, stop and re-slice before continuing.
- When equally small options exist, choose the one that handles edge cases and fails more safely.
- Apply the gate again before a substantial change is marked ready for review.

Read `AGENTS.md`, `WORKFLOW.md`, and `docs/AGENT_PLAYBOOK.md` for repository-specific risk and validation rules.
