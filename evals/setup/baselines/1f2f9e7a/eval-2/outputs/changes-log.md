# Changes Log — Project Configuration

## Added

| Section | Change |
|---|---|
| `## Repository Registry` | New row: `\| trustify-ui \| TypeScript frontend \| serena_ui \| /home/user/trustify-ui \|` |
| `## Code Intelligence` → `### Limitations` | New entry: `` - `serena_ui`: No known limitations `` |

## Preserved (unchanged, byte-for-byte)

- Header comment, `# trustify-backend` title, `## Documentation` section
- `## Repository Registry`: existing `trustify-backend` row (Rust backend service, serena_backend, /home/user/trustify-backend)
- `## Jira Configuration`: Project key TC, Cloud ID 2b9e35e3-6bd3-4cec-b838-f4249ee02432, Feature issue type ID 10142, Git Pull Request custom field customfield_10875, GitHub Issue custom field customfield_10747
- `## Code Intelligence`: naming-convention text, the `serena_backend` find_symbol example, and the existing `serena_backend` rust-analyzer limitation
- `## Bug Configuration`: Bug issue type ID 10001, Bug template docs/bug-template.md, link type Blocks

Nothing was removed or overwritten.

## Skipped

| Section | Reason |
|---|---|
| Jira Configuration | Already complete ("Jira Configuration is up to date") |
| Bug Configuration | Already complete ("Bug Configuration is up to date") |
| `## Security Configuration` | User declined to enable security triage |

## Deferred (missing but not added; needs follow-up)

| Section | Reason |
|---|---|
| `### Jira Field Defaults` | Missing from the existing config. Discovery needs `getJiraIssueTypeMetaWithFields` (not available, MCP calls prohibited), and the scenario gave no user answers. Skill defaults if the user accepts them: Default priority `none`, fixVersion scope `both`, Prompt for priority `true`, Prompt for fixVersion `true`. |
| `## Hierarchy Configuration` | Missing from the existing config. Discovery needs `getJiraProjectIssueTypesMetadata` (not available), and the scenario gave no grouping-strategy answer. Values were not invented. |
| `docs/constraints.md`, `CONVENTIONS.md` (Steps 7–8) | File-system side effects outside outputs/ were not allowed in this eval |

## Net diff

```diff
 | trustify-backend | Rust backend service | serena_backend | /home/user/trustify-backend |
+| trustify-ui | TypeScript frontend | serena_ui | /home/user/trustify-ui |
@@
 - `serena_backend`: rust-analyzer may take 30-60 seconds to index on first use
+- `serena_ui`: No known limitations
```
