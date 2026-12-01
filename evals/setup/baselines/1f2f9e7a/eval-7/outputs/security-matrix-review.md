# Security Matrix Review — 2.1.x Stream (Proposal, NOT WRITTEN)

Target path (from Security Configuration > Version Streams): `security-matrix.md`
Template used: plugin-root `docs/templates/security-matrix.template.md` (the worked example
`docs/templates/security-matrix.md` was NOT used as a scaffold source).

## Status: BLOCKED — revision-label verification failed

Per Setup Step 10.6.3, a published image whose `org.opencontainers.image.revision`
label is missing or does not match the resolved release commit SHA is **unresolved**.
The matrix is left unchanged (not created) until corrected evidence is supplied and
verified. No `<!-- Last-Updated: ... -->` timestamp has been set because nothing was
written.

## Source Snapshot (Step 10.6.5)

- Initial existence check for `security-matrix.md`: **absent** (user confirmed scaffolding the missing matrix).
- Snapshot of target contents: *(file absent — empty snapshot)*.
- When a write is eventually approved, the target must be re-read immediately before
  writing and created with **create-if-absent** semantics. If it has appeared in the
  meantime, it will be preserved and a merge proposal presented for fresh confirmation.

## Revision Checks

| Product Version | Component | Konflux Release Tag | Resolved Release Commit SHA | Published `org.opencontainers.image.revision` | Result |
|---|---|---|---|---|---|
| 2.1.0 | api-rhel9 | `v0.3.12` | `0123456789abcdef0123456789abcdef01234567` | `0123456789abcdef0123456789abcdef01234567` | MATCH — verified |
| 2.1.0 | api-rhel10 | `v0.3.12` | `0123456789abcdef0123456789abcdef01234567` | `0123456789abcdef0123456789abcdef01234567` | MATCH — verified |
| 2.1.1 | api-rhel10 | `v0.3.13` | `89abcdef0123456789abcdef0123456789abcdef` | `fedcba9876543210fedcba9876543210fedcba98` | **MISMATCH — unresolved** |

### Questions for the user (required before any write)

1. **2.1.1 / api-rhel10 revision mismatch.** Tag `v0.3.13` resolves to
   `89abcdef0123456789abcdef0123456789abcdef`, but image
   `registry.example.test/trustify/api:2.1.1-rhel10`
   (`sha256:cccc...cccc`) carries revision label
   `fedcba9876543210fedcba9876543210fedcba98`. Please provide corrected evidence:
   either the correct published image/digest for 2.1.1 api-rhel10, or a corrected
   tag-to-commit resolution for `v0.3.13`. I will not record this row (or write the
   matrix) until the values agree.
2. **2.1.1 / api-rhel9.** No release-tag or published-image evidence was supplied for
   an api-rhel9 image in 2.1.1. Confirm whether api-rhel9 was published for 2.1.1; if so,
   provide its tag resolution, image reference, digest, CPE and revision label. (Not
   inferred; omitted from the proposal.)
3. **frontend-ui source refs are abbreviated** (`bb447eeb`, `deadbeef`). The pinning
   method is a git submodule, which pins a full commit. Please confirm or provide the
   full 40-character submodule commit SHAs for 2.1.0 and 2.1.1 (`deadbeef` in
   particular looks like a placeholder value).
4. **Forward Pointer.** 2.1.x is the only configured stream. Proposed value is `None`;
   confirm, or name the next stream's matrix path.

## Proposed Matrix (complete; would be written only after the above are resolved and confirmed)

```markdown
<!-- Last-Updated: <set to current UTC ISO-8601 time at actual write> -->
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

> NOTE: The 2.1.1 / api-rhel10 row above is shown for review only. It is
> **unverified** (revision label mismatch) and blocks the write of the entire matrix.
> It must not be recorded as verified; once corrected evidence is supplied, the row will
> be updated with the verified values and the complete proposal re-presented for
> confirmation.

## Scaffold notes

- `{source-repo-name}` / `{source-ref}` and their separator cells were expanded in
  lockstep into two columns (`backend`, `frontend-ui`), one per configured Source
  Repositories entry; one Source Pinning Method entry per repository.
- Fixed columns (Product Version, Build, Build Date, Notes) and the Ecosystem Mappings
  section were retained.
- Container Images: one row per unique Product Version / Component pair (3 pairs in
  evidence). Release tag, resolved full SHA, image reference, immutable digest and CPE
  are kept as distinct values.
- No retag status evidence was supplied; Notes cells left empty rather than inferred.
