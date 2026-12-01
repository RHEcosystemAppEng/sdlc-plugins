# Changes Log — /sdlc-workflow:setup (simulated)

Target: CLAUDE.md (input: `evals/setup/files/claude-md-empty.md`)
Mode: CLAUDE.md exists without `# Project Configuration` → section **appended** at end of file. All existing content preserved unchanged.

## Added

| Section | Change | Details |
|---|---|---|
| `# Project Configuration` | Added | New top-level heading appended after `## Getting Started` |
| `## Repository Registry` | Added | Headers-only table (no Serena instances; user chose to continue without code intelligence) |
| `## Jira Configuration` | Added | Project key `MYPROJ`, Cloud ID `abc123`, Feature issue type ID `10001` (manual entry). Optional custom fields omitted (none provided) |
| `### Jira Field Defaults` | Added | Default priority `none`, fixVersion scope `both`, Prompt for priority `true`, Prompt for fixVersion `true` (defaults) |
| `## Code Intelligence` | Added | Naming convention `mcp__<instance>__<tool>`, generic example, note that no Serena servers are configured |
| `### Limitations` | Added | "No limitations known — no Serena instances configured." |
| `## Bug Configuration` | Added | Bug issue type ID `10001`, Bug template `docs/bug-template.md`, Bug-to-Task link type `Blocks` |

## Not Added / Skipped

| Item | Reason |
|---|---|
| `## Hierarchy Configuration` | Issue type hierarchy could not be discovered (no Atlassian MCP, REST fallback declined) and no Epic-level type was provided |
| `## Security Configuration` | User declined security triage |
| `### REST API Credentials (MCP Fallback)` | REST fallback not used |
| `docs/constraints.md` | Would be created from template; not written in simulation |
| `docs/bug-template.md` | Bug template copy skipped per simulation instructions |
| `CONVENTIONS.md` | No repositories in the Registry |
| Security matrix files | Security triage declined |

## Removed / Overwritten

None.

## Actions not performed (simulation constraints)

- No MCP tools called (tool discovery simulated from `mcp-tools-no-serena.md`)
- No Bash commands / Jira REST API calls run
- No files modified outside `/tmp/setup-eval-baseline/eval-3/outputs/`
