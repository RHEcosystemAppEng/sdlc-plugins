# Changes Log — /sdlc-workflow:setup (simulated)

Target file: CLAUDE.md (simulated from `evals/setup/files/claude-md-empty.md`)
Result written to: `outputs/claude-md-result.md`

## Change Summary

The existing CLAUDE.md had no `# Project Configuration` heading, so a new section was **appended at the end of the file** (Step 6). The original content (title, description, Documentation, Getting Started) was kept unchanged. Nothing was removed or overwritten.

## Added

### `# Project Configuration` (new top-level section)

1. **`## Repository Registry`**: 2 rows added
   - `backend` | Rust backend service | serena_backend | /home/user/backend
   - `frontend-ui` | TypeScript frontend | serena_ui | /home/user/frontend-ui

2. **`## Jira Configuration`**: 5 fields added
   - Project key: TC
   - Cloud ID: 2b9e35e3-6bd3-4cec-b838-f4249ee02432
   - Feature issue type ID: 10142
   - Git Pull Request custom field: customfield_10875
   - GitHub Issue custom field: customfield_10747

3. **`### Jira Field Defaults`** (under Jira Configuration): 4 fields added with the skill defaults
   - Default priority: none
   - fixVersion scope: both
   - Prompt for priority: true
   - Prompt for fixVersion: true

4. **`## Code Intelligence`**: added
   - Explains the naming convention `mcp__<instance>__<tool>`
   - Example `find_symbol` call using `serena_backend`
   - `### Limitations`: no known limitations for `serena_backend` or `serena_ui`

5. **`## Security Configuration`**: added after Code Intelligence, from `security-config.template.md`
   - `### Product Lifecycle`: Product pages URL, Jira version prefix (MYPRODUCT), Vulnerability issue type ID (10200), Component label pattern (pscomponent:), VEX Justification custom field (customfield_12345). The optional fields were not provided and are left blank.
   - `### Version Streams`: 1 row (2.1.x)
   - `### Source Repositories`: 2 rows (backend, frontend-ui), both with deployment context `upstream` (the default)

6. **`## Bug Configuration`**: 3 fields added
   - Bug issue type ID: 10001
   - Bug template: docs/bug-template.md
   - Bug-to-Task link type: Blocks

## Not Added / Skipped

| Item | Reason |
|---|---|
| `## Hierarchy Configuration` | The issue type hierarchy could not be discovered (no MCP or REST calls allowed), and the scenario gives no grouping strategy. It will be added on a later `/setup` run. |
| `docs/constraints.md` (Step 7) | Simulation: no real files changed |
| `CONVENTIONS.md` in backend and frontend-ui (Step 8) | Simulation: no real files changed |
| `docs/bug-template.md` copy (Step 9.4) | Skipped as instructed |
| `security-matrix.md` scaffold (Step 10.5) | User skipped scaffolding |
| Supportability Matrix / Container Images population (Step 10.6) | User declined |

## Files Modified

- None in the repository. Only files under `/tmp/setup-eval-baseline/eval-5/outputs/` were written:
  - `claude-md-result.md`
  - `discovery-log.md`
  - `changes-log.md`
