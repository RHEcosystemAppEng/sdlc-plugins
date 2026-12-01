# Discovery Log — /sdlc-workflow:setup (simulated)

Skill source: `plugins/sdlc-workflow/skills/setup/SKILL.md` (Skill tool did not list the skill; instructions followed directly).
Simulation mode: no MCP tools called, no Bash run, no project files modified.

## Step 1 – Read Existing Configuration

Source: `evals/setup/files/claude-md-configured.md`

| Section | Status | Details |
|---|---|---|
| `# Project Configuration` | Present | |
| `## Repository Registry` | Present | 1 entry: `trustify-backend` (serena_backend) |
| `## Jira Configuration` | Present, complete | Project key TC, Cloud ID, Feature issue type ID 10142, both optional custom fields |
| `### Jira Field Defaults` | **Absent** | |
| `## Code Intelligence` | Present | Documents `serena_backend`; Limitations has 1 entry |
| `## Bug Configuration` | Present, complete | 10001 / docs/bug-template.md / Blocks |
| `## Security Configuration` | Absent | |
| `## Hierarchy Configuration` | **Absent** | |

## Step 2 – Discover Serena Instances

Source: `evals/setup/files/mcp-tools-with-serena.md` (pattern `mcp__<instance>__<tool>` with Serena tool names such as `find_symbol`, `get_symbols_overview`, `search_for_pattern`, `replace_symbol_body`).

| Instance | Serena tools found | In Registry? | Action |
|---|---|---|---|
| `serena_backend` | 10 (find_symbol, get_symbols_overview, search_for_pattern, ..., get_diagnostics, list_dir) | Yes (trustify-backend) | Preserve, no prompt |
| `serena_ui` | 10 (same tool set) | **No** | New — gather details |

`mcp__atlassian__*` tools were recognized as the Atlassian MCP, not Serena.

New instance `serena_ui` — details (simulated user answers; `get_diagnostics` not called):
- Repository short name: `trustify-ui`
- Role: `TypeScript frontend`
- Path: `/home/user/trustify-ui`

## Step 3 – Jira Configuration

All three required fields present (plus both optional custom fields). Result: **"Jira Configuration is up to date"**. No Atlassian calls made.

## Step 3.5 – Hierarchy Preferences

`## Hierarchy Configuration` does not exist. Discovery requires `getJiraProjectIssueTypesMetadata`, which is not in the simulated Atlassian tool listing (only jira_get_issue, jira_search_issues, jira_edit_issue, jira_transition_issue, jira_add_comment, jira_user_info), and MCP calls are prohibited in this eval. REST fallback would need Bash plus a user prompt, both unavailable. The eval scenario gives no user answer for hierarchy or grouping strategy.
Result: **Deferred.** Section not written. Values were not invented. See changes-log.md.

## Step 4 – Jira Field Defaults

`### Jira Field Defaults` does not exist. Discovery requires `getJiraIssueTypeMetaWithFields`, which is not in the listing and cannot be called. The scenario gives no user answers.
Result: **Deferred.** Subsection not written. See changes-log.md.

## Step 5 – Code Intelligence

The section exists and documents `serena_backend`. New instance `serena_ui` was added in Step 2, so the user was asked about limitations. Simulated answer: none known.
Result: added `- \`serena_ui\`: No known limitations` under `### Limitations`. The existing example and the backend limitation are unchanged.

## Step 6 – Write Configuration

Changes to apply: one Registry row and one Limitations entry. Written to `outputs/claude-md-result.md` (simulated approval; the real CLAUDE.md is untouched).

## Step 7 – Constraints Template

Not executed: checking/creating `docs/constraints.md` in the target project would touch real files. In a real run: create it from `constraints.template.md` if absent, otherwise skip.

## Step 8 – Scaffold CONVENTIONS.md

Not executed: the Registry paths (`/home/user/trustify-backend`, `/home/user/trustify-ui`) are not inspected or modified in simulation. In a real run, check each repo root and offer to scaffold or fill in. `trustify-ui` is the most likely candidate because it is newly registered.

## Step 9 – Bug Configuration

All three fields are present with no placeholders. Result: **"Bug Configuration is up to date"**.

## Step 10 – Security Configuration

The section does not exist. Asked: "Would you like to enable security triage for this project?" Simulated answer: **declined**. Result: skipped. No Security Configuration section and no security-matrix scaffolding.

(The task calls this "Step 9". In the current SKILL.md, Security Configuration is Step 10.)

## Step 11 – Validate (against outputs/claude-md-result.md)

- [x] `# Project Configuration` heading exists
- [x] Repository Registry table has columns Repository, Role, Serena Instance, Path, with 2 rows
- [x] Jira Configuration has Project key, Cloud ID, Feature issue type ID
- [ ] Jira Field Defaults — not configured (deferred, optional check)
- [x] Code Intelligence documents `mcp__<instance>__<tool>`
- [x] Code Intelligence has `### Limitations` covering both instances
- [ ] `docs/constraints.md` — not verified (simulation)
- [x] Bug Configuration has all three fields
- [ ] Hierarchy Configuration — not configured (deferred)
- [n/a] Security Configuration — declined
