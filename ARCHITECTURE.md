---
Status: Draft
Owner: Engineering
Last Reviewed: 2026-03-21
Source of Truth For: High-level system shape, delivery boundaries, and documentation flow for this template repository.
Related Docs: AGENTS.md, WORKFLOW.md, docs/DESIGN.md, docs/FRONTEND.md, docs/generated/db-schema.md
---

# Architecture

## Current State

This repository is a documentation-first engineering template. No runtime components, deployment topology, or persistence model are checked in yet. This document defines the architecture contract that future implementation must fill in rather than leaving those decisions implicit.

## Planned Architecture Sections

### Product Domains

- Core product domain: `TBD`
- Supporting domains: onboarding, content, observability, security, and operations once they exist
- Each domain should eventually map to a product spec and, when needed, a design doc

### System Boundaries

- Client surfaces: `TBD`
- Application services: `TBD`
- Data stores: represented in [docs/generated/db-schema.md](docs/generated/db-schema.md) once a schema exists
- External integrations: document here before adding them to code

### Delivery Topology

- Repo-local path: direct branch-based development with docs and validation scripts in this template.
- Symphony path: issue-driven orchestration with GitHub Issues and GitHub Projects, following [WORKFLOW.md](WORKFLOW.md).
- Decision boundary: if work is automation-orchestrated across issues, document tracker assumptions before implementation starts.

### Tracker and Workflow Boundaries

- Work intake and state transitions should be explicit (for example `Todo`, `In Progress`, `Human Review`, `Done`).
- Workstream docs (spec, design doc, and plan) should stay linked to the same owning branch.
- Project orchestration metadata belongs in workflow contract files, not in runtime code.

### Credential Boundaries

- Authentication material for automation (for example GitHub tokens and SSH keys) must stay outside version control.
- Use least-privilege credentials for tracker updates, repository writes, and CI integrations.
- Record auth and permission assumptions in design docs before rollout.

### Dependency Direction

- Product specs define intended behavior
- Design docs define implementation choices
- Architecture sets boundaries and layering rules
- Generated artifacts summarize derived state and must never become the primary source of truth

### Layering Rules

- Domain logic should not depend on delivery details
- Integration code should sit at system edges
- UI concerns should be isolated from business rules
- Security and reliability requirements must be captured before production exposure

## Required Future Additions

- A diagram or narrative showing request/data flow
- Explicit runtime stack and hosting model
- Authentication and authorization boundaries
- Persistence and migration strategy
- Observability boundaries, SLI ownership, and failure domains

## Documentation Flow

- Use [docs/product-specs/index.md](docs/product-specs/index.md) for feature intent
- Use [docs/design-docs/index.md](docs/design-docs/index.md) for implementation decisions
- Use [WORKFLOW.md](WORKFLOW.md) for Symphony/GitHub tracker orchestration
- Use [docs/exec-plans/tech-debt-tracker.md](docs/exec-plans/tech-debt-tracker.md) to track structural gaps that should not be forgotten
