<!-- SYNTHETIC TEST DATA — mock CLAUDE.md with Bug Configuration for triage-bug eval testing -->

# acme-app

## Documentation

- [docs/architecture.md](docs/architecture.md) — System architecture overview

# Project Configuration

## Repository Registry

| Repository | Role | Serena Instance | Path |
|---|---|---|---|
| acme-backend | Rust backend service | serena_backend | /home/dev/repos/acme-backend |

## Jira Configuration

- Project key: ACME
- Cloud ID: mock-cloud-id-for-eval
- Feature issue type ID: 10142
- Git Pull Request custom field: customfield_10875

## Code Intelligence

No Serena MCP servers are configured. Code intelligence is not available.

### Limitations

No limitations known — no Serena instances configured.

## Bug Configuration

- Bug issue type ID: 10020
- Bug template path: docs/templates/bug-template.md
- Bug-to-Task link type: Blocks

## Mock Jira Task Lookup Responses

Unless an issue fixture supplies an override, the Bug's linked fix Tasks are empty
and the configured project's Task search returns no candidates (all pages supplied).
These are mock API response values, not permission to skip the retry-guard lookups.
Issue-specific linked-Task and search snapshots override these defaults.
