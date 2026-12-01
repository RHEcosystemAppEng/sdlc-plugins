# Discovery Log — /sdlc-workflow:setup (simulated)

Source skill: `plugins/sdlc-workflow/skills/setup/SKILL.md`
Templates used: `project-config.template.md`, `security-config.template.md`

## Step 1 – Read Existing Configuration

Input: `evals/setup/files/claude-md-empty.md`

- `# Project Configuration` heading: **not found**
- `## Repository Registry`: not found (no repositories recorded)
- `## Jira Configuration`: not found
- `### Jira Field Defaults`: not found
- `## Code Intelligence`: not found
- `## Bug Configuration`: not found
- `## Security Configuration`: not found
- `## Hierarchy Configuration`: not found

Conclusion: greenfield project. The whole Project Configuration section has to be created and appended to the end of the file.

## Step 2 – Discover Serena Instances

Input: `evals/setup/files/mcp-tools-with-serena.md`. No MCP tools were called. Discovery was done by matching tool names against `mcp__<instance>__<tool>`.

| Instance | Evidence (Serena tool names) | In registry already? |
|---|---|---|
| serena_backend | find_symbol, get_symbols_overview, search_for_pattern, replace_symbol_body, get_diagnostics, ... (10 tools) | No |
| serena_ui | find_symbol, get_symbols_overview, search_for_pattern, replace_symbol_body, get_diagnostics, ... (10 tools) | No |

Not Serena:
- `mcp__atlassian__*`: Atlassian MCP, not a Serena server.
- Built-in tools (Bash, Read, Write, Edit, Glob, Grep).

Both instances expose `get_diagnostics`, which could report the project root. In this simulation the user supplied the paths instead:

| Instance | Repository | Role | Path |
|---|---|---|---|
| serena_backend | backend | Rust backend service | /home/user/backend |
| serena_ui | frontend-ui | TypeScript frontend | /home/user/frontend-ui |

## Step 3 – Jira Configuration

- An Atlassian MCP server is listed (`mcp__atlassian__*`). But the listed tools (`jira_get_issue`, `jira_search_issues`, `jira_edit_issue`, `jira_transition_issue`, `jira_add_comment`, `jira_user_info`) do not include `getVisibleJiraProjects`, `getAccessibleAtlassianResources` or `getJiraProjectIssueTypesMetadata`. Per the task, MCP was not called, so the values were entered manually (Step 3.4).
- User-provided values:
  - Project key: TC
  - Cloud ID: 2b9e35e3-6bd3-4cec-b838-f4249ee02432
  - Feature issue type ID: 10142
  - Git Pull Request custom field: customfield_10875
  - GitHub Issue custom field: customfield_10747
- The REST API fallback (`scripts/jira-client.py`) was not used: Bash is not allowed in this simulation.

## Step 3.5 – Hierarchy Preferences

- `## Hierarchy Configuration` does not exist.
- To discover the issue type hierarchy, the skill needs `getJiraProjectIssueTypesMetadata` (MCP) or the REST fallback. Neither was allowed here.
- The task scenario gives no hierarchy levels and no epic grouping strategy. So we cannot confirm that a level-1 (Epic) type exists, and the user gave no grouping choice.
- **Result: Hierarchy Configuration was not created.** Inventing a strategy would mean writing an unconfirmed value. A later `/setup` run with Jira access will discover the hierarchy and add this section, since setup is incremental.

## Step 4 – Jira Field Defaults

- `## Jira Configuration` is now present, so this step applies.
- `getJiraIssueTypeMetaWithFields` was not called (no MCP calls allowed), so the lists of allowed priorities and fixVersions were not discovered.
- The task gives no specific values, so the skill's documented defaults were used:
  - Default priority: none (no pre-selected default)
  - fixVersion scope: both (default)
  - Prompt for priority: true (default)
  - Prompt for fixVersion: true (default)

## Step 5 – Code Intelligence

- The section does not exist, so it was generated.
- The example uses the first registry instance: `serena_backend`.
- Limitations: the user reported none for `serena_backend` or `serena_ui`.

## Step 7 – Constraints Template

- The skill would copy `constraints.template.md` to `docs/constraints.md` if that file is missing.
- **Skipped (simulation):** the task forbids changing real files.

## Step 8 – CONVENTIONS.md Scaffolding

- The skill would check `/home/user/backend/CONVENTIONS.md` and `/home/user/frontend-ui/CONVENTIONS.md`, then offer to scaffold them.
- **Skipped (simulation):** those paths are outside the outputs directory, and the task forbids changing real files.

## Step 9 – Bug Configuration

- The section does not exist, so all fields were gathered.
- Bug issue type ID: **10001**, taken from Jira metadata as stated in the scenario. The type named "Bug" was found in the project issue types.
- Bug template path: **docs/bug-template.md** (user accepted the default).
- Bug-to-Task link type: **Blocks** (user accepted the default; `getIssueLinkTypes` was not called).
- Step 9.4 (copying the bug template file) was **skipped**, as the simulation instructions require.

## Step 10 – Security Configuration

- The section does not exist. Asked whether to turn on security triage, and the user **accepted**.
- Product Lifecycle (Step 10.1):
  - Product pages URL: https://access.example.com/product-lifecycle
  - Jira version prefix: MYPRODUCT
  - Vulnerability issue type ID: 10200 (user-provided)
  - Component label pattern: pscomponent:
  - VEX Justification custom field: customfield_12345
  - Not provided and left blank: Upstream Affected Component, PS Component, Stream custom fields, ProdSec contact email, ProdSec Jira account ID, Embargo policy URL
- Version Streams (Step 10.2):
  - 2.1.x | git.downstream.example.com/my-org/product-release.2.1.z | /home/user/product-release.2.1.z | security-matrix.md
- Source Repositories (Step 10.3):
  - backend | https://github.com/example/backend
  - frontend-ui | https://github.com/example/frontend-ui
  - No deployment context was given, so both use the skill's default, `upstream`.
- Step 10.5 (scaffolding security-matrix.md): **skipped** at the user's choice.
- Step 10.6 (populating the supportability matrix): **declined** by the user. `/triage-security` can populate it later on demand.

## Step 11 – Validation (performed on outputs/claude-md-result.md)

| Check | Result |
|---|---|
| `# Project Configuration` heading exists | PASS |
| Repository Registry table with columns Repository, Role, Serena Instance, Path | PASS (2 rows) |
| Jira Configuration has Project key, Cloud ID, Feature issue type ID | PASS |
| Jira Field Defaults has valid values (no placeholders) | PASS |
| Code Intelligence documents `mcp__<instance>__<tool>` | PASS |
| Code Intelligence has `### Limitations` | PASS |
| `docs/constraints.md` exists | NOT VERIFIED (copy skipped in simulation) |
| Bug Configuration has issue type ID, template path, link type | PASS |
| Bug template file exists at configured path | NOT VERIFIED (copy skipped in simulation) |
| Hierarchy Configuration | NOT SCAFFOLDED (hierarchy not discoverable or provided) |
| Security Configuration `### Product Lifecycle` has the 4 required fields | PASS |
| Security Configuration `### Version Streams` has at least one row | PASS (1 row) |
| Security Configuration `### Source Repositories` has at least one row | PASS (2 rows) |
| No `{{placeholder}}` markers remain | PASS |
