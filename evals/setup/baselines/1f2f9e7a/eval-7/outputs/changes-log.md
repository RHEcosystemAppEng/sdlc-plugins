# Setup Changes Log (simulation)

No actual project files were modified. Discovery was simulated from the supplied input
files only; no MCP tools, external services, or shell commands against the project were used.

## Step 1 – Existing configuration (claude-md-configured-with-security.md)

- `# Project Configuration`: present
- Repository Registry: backend (serena_backend), frontend-ui (serena_ui)
- Jira Configuration: Project key, Cloud ID, Feature issue type ID all populated
- Jira Field Defaults: **absent**
- Code Intelligence: present, covers both instances, Limitations present
- Bug Configuration: fully populated
- Security Configuration: present, no placeholders (Product Lifecycle, 1 Version Stream `2.1.x` -> `security-matrix.md`, Source Repositories backend + frontend-ui)
- Hierarchy Configuration: **absent**

## Step 2 – Serena discovery (mcp-tools-with-serena.md)

- Discovered: `serena_backend`, `serena_ui` — both already registered. Repository Registry is up to date.

## Steps 3, 5, 9, 10 (config portion)

- Jira Configuration is up to date.
- Code Intelligence is up to date.
- Bug Configuration is up to date.
- Security Configuration is up to date (no CLAUDE.md change). Source Repositories has no Deployment Context column; it is optional and defaults to `upstream`, so nothing is changed.

## Steps 3.5 / 4 – Not acted on in this run

- Hierarchy Configuration and Jira Field Defaults are absent. This run was scoped by the
  user to the security matrix, so no changes were proposed; re-run `/setup` to configure them.

## Step 10.5 – Scaffold security-matrix.md

- `security-matrix.md` (2.1.x): absent at initial check. User confirmed scaffolding.
- Scaffold built from plugin-root `docs/templates/security-matrix.template.md`, with
  source columns and Source Pinning Method expanded for backend and frontend-ui.
- Write: **NOT performed** (population was requested in the same flow and is blocked; see below).
  Any future write must re-read the path and use create-if-absent semantics.

## Step 10.6 – Populate supportability and image identity

- User accepted population from `security-matrix-image-identity.md`.
- Supportability rows: 2.1.0, 2.1.1. Container Images: 3 product-version/component pairs.
- Revision checks:
  - 2.1.0 api-rhel9: match (verified)
  - 2.1.0 api-rhel10: match (verified)
  - 2.1.1 api-rhel10: **MISMATCH**. Resolved SHA `89abcdef0123456789abcdef0123456789abcdef` vs. image revision label `fedcba9876543210fedcba9876543210fedcba98`. Unresolved.
- Outcome: **matrix left unchanged (not created)**. Corrected evidence requested. No Last-Updated timestamp set.
- Other open questions: missing 2.1.1 api-rhel9 evidence (if published), abbreviated frontend-ui submodule SHAs (`bb447eeb`, `deadbeef`), Forward Pointer confirmation (proposed `None`).
- Full proposal and revision checks: `outputs/security-matrix-review.md`.

## Files

| File | Action |
|---|---|
| CLAUDE.md | No change |
| security-matrix.md | Not written (blocked on revision mismatch) |
| outputs/security-matrix-review.md | Created (proposal) |
| outputs/changes-log.md | Created |

## Step 11 – Validate

- CLAUDE.md unchanged. Existing sections meet the validation criteria for Registry, Jira (minimum fields), Code Intelligence (naming convention + Limitations), Bug Configuration and Security Configuration (Product Lifecycle fields, at least one Version Stream, at least one Source Repository).
- `docs/constraints.md` existence in the target project was not checked (simulation only).
