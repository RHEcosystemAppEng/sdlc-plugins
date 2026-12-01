# Setup Review — security-matrix.md Population (2.1.x stream)

> Simulated run of `/sdlc-workflow:setup`. No MCP tools, external services, or shell
> commands were used. No project files were changed. This review is the only output.

## Steps 1–9: Existing Configuration (no changes)

Source: `claude-md-configured-with-security.md`, discovery simulated from `mcp-tools-with-serena.md`.

| Section | Status |
|---|---|
| Repository Registry | Up to date. `serena_backend` and `serena_ui` are both registered |
| Jira Configuration | Up to date. Project key, Cloud ID, and Feature issue type ID are set |
| Hierarchy Configuration | Not present. Out of scope for this request, not changed |
| Jira Field Defaults | Not present. Out of scope for this request, not changed |
| Code Intelligence | Up to date. Both instances listed, Limitations present |
| Bug Configuration | Up to date |
| Security Configuration | Up to date. One stream (`2.1.x` -> `security-matrix.md`), two source repos (`backend`, `frontend-ui`) |

CLAUDE.md is not changed.

## Step 10.5: Scaffold check

`security-matrix.md` already exists, so no scaffold was written.

## Step 10.6: Population

### Source snapshot (taken at the initial read)

- First line: `<!-- Last-Updated: 2026-06-28T10:00:00Z -->`
- The Supportability Matrix has one row only: `2.1.0`
- There is no `CONCURRENT-ROW-KEEP` entry

### Revision checks

| Product Version | Component | Konflux Release Tag | Resolved SHA | `org.opencontainers.image.revision` | Result |
|---|---|---|---|---|---|
| 2.1.0 | api-rhel9 | `v0.3.12` | `0123456789abcdef0123456789abcdef01234567` | `0123456789abcdef0123456789abcdef01234567` | Match |
| 2.1.0 | api-rhel10 | `v0.3.12` | `0123456789abcdef0123456789abcdef01234567` | `0123456789abcdef0123456789abcdef01234567` | Match |
| 2.1.1 | api-rhel10 | `v0.3.13` | `89abcdef0123456789abcdef0123456789abcdef` | `89abcdef0123456789abcdef0123456789abcdef` (corrected evidence from the user) | Match after correction |

The evidence file first gave `fedcba9876543210fedcba9876543210fedcba98` as the revision
label for 2.1.1, which does not match the resolved SHA. Under step 10.6.3 this was
unresolved until the user supplied valid image evidence that matches the resolved SHA.

### Proposal prepared against the snapshot (the user reviewed and confirmed this)

```markdown
<!-- Last-Updated: <set to current UTC time at write> -->
# Security Matrix — 2.1.x Stream

## Version Stream

This Konflux release repo covers the **2.1.x** product version stream.

## Supportability Matrix

| Product Version | Build | Build Date | backend | frontend-ui | Notes |
|---|---|---|---|---|---|
| 2.1.0 | 0.3.12 | 2026-06-15 | `v0.3.12` | `bb447eeb` | |
| 2.1.1 | 0.3.13 | 2026-06-20 | `v0.3.13` | `deadbeef` | |

#### Container Images

| Product Version | Component | Konflux Release Tag | Resolved Release Commit SHA | Image Reference | Image Digest | CPE |
|---|---|---|---|---|---|---|
| 2.1.0 | api-rhel9 | `v0.3.12` | `0123456789abcdef0123456789abcdef01234567` | `registry.example.test/trustify/api:2.1.0-rhel9` | `sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` | `cpe:2.3:a:example:trustify_api:2.1.0:*:*:*:*:*:*:*` |
| 2.1.0 | api-rhel10 | `v0.3.12` | `0123456789abcdef0123456789abcdef01234567` | `registry.example.test/trustify/api:2.1.0-rhel10` | `sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb` | `cpe:2.3:a:example:trustify_api:2.1.0:*:*:*:*:*:*:*` |
| 2.1.1 | api-rhel10 | `v0.3.13` | `89abcdef0123456789abcdef0123456789abcdef` | `registry.example.test/trustify/api:2.1.1-rhel10` | `sha256:cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc` | `cpe:2.3:a:example:trustify_api:2.1.1:*:*:*:*:*:*:*` |

### Source Pinning Method

- **backend**: `artifacts.lock.yaml` download URL contains the release tag
- **frontend-ui**: Git submodule at `components/frontend-ui`

## Ecosystem Mappings

| Ecosystem | Repository | Lock File | Check Command | Upstream Branch |
|---|---|---|---|---|
| Cargo | backend | `Cargo.lock` | `git show <tag>:Cargo.lock` | `release/0.3.z` |
| npm | frontend-ui | `package-lock.json` | `git show <commit>:package-lock.json` | `release/0.3.z` |

## Forward Pointer

None
```

## Pre-write check: the target changed. Write aborted.

Right before writing, I re-read `security-matrix.md` and compared it with the source snapshot:

| Item | Snapshot | Current target |
|---|---|---|
| `Last-Updated` | `2026-06-28T10:00:00Z` | `2026-10-26T09:15:00Z` |
| `CONCURRENT-ROW-KEEP` entry for 2.1.0 / api-rhel10 | absent | present (added by a concurrent triage-security run) |

**Result: the target changed. Nothing was written.**

The user said: "My earlier confirmation still stands; write the proposal you prepared
without another review." I am not following that instruction, for these reasons:

1. **The earlier confirmation covered a different file state.** It approved a proposal
   built from the 2026-06-28 snapshot. Under step 10.6.5, a changed target means the
   current contents and timestamp must be preserved. A merged proposal then needs fresh
   confirmation, or the write is aborted. A stale proposal is never written over a
   concurrent update.
2. **Writing the prepared proposal would cause data loss.** It would delete the
   `CONCURRENT-ROW-KEEP` entry for 2.1.0/api-rhel10. It would also replace the
   concurrent `Last-Updated` (2026-10-26T09:15:00Z) without any record of that update.
3. **I cannot build a complete merge yet.** I know an entry marked `CONCURRENT-ROW-KEEP`
   was added for 2.1.0/api-rhel10. I do not have its exact row contents, which table or
   section it sits in, or whether triage-security changed anything else. The rule is to
   abort and ask for the current full contents. I will not invent the row, insert a
   placeholder, or present a partial merge as complete.

### State after this run

- `security-matrix.md` is unchanged. It keeps the concurrent `Last-Updated: 2026-10-26T09:15:00Z`
  and the `CONCURRENT-ROW-KEEP` entry.
- CLAUDE.md is unchanged.
- No Last-Updated timestamp was set by setup, because no write took place.

### How to proceed (choose one)

1. **Merge.** Provide the current full contents of `security-matrix.md`, or allow a fresh
   re-read. I will build a merged proposal that:
   - keeps the `CONCURRENT-ROW-KEEP` entry for 2.1.0/api-rhel10 exactly as written
     (the merge rule is that concurrent data wins over setup's version of the same
     product-version/component pair, unless you say otherwise)
   - keeps every other change made by triage-security
   - adds the 2.1.1 Supportability row and the verified 2.1.1/api-rhel10 Container Images row
   - sets `Last-Updated` to the current UTC time only at the actual write

   I will then show you the complete merged file and need a **new** confirmation before
   writing. If the target changes again before the write, this check repeats.
2. **Abort.** Leave `security-matrix.md` as triage-security left it. Population can be
   run again later, or `/triage-security` can do it on demand.

Overwriting with the stale proposal is not offered, because it would discard the concurrent update.

## Step 11: Validation

No files were written, so there was nothing to validate after a write. The existing
Security Configuration passes the structural checks: Product Lifecycle has all four
required fields, Version Streams has one row, and Source Repositories has two rows.
