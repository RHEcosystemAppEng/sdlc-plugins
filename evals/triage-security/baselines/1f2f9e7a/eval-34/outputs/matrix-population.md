# TC-8001 — On-Demand Matrix Population Review (2.1.x stream)

**Status: PROPOSAL — NOT WRITTEN.** The current 2.1.x `security-matrix.md` and its
`Last-Updated` timestamp (`2026-06-28T10:00:00Z`) are left unchanged.

Mode: interactive (on-demand population requested by the engineer). Evidence used: only
the synthetic release/image evidence supplied with the task. No Jira MCP, `git show`,
registry API, or other external call was made, and no project file was modified.

## 1. Coverage gap detected

Stream `2.1.x` (`git.example.com/rhtpa/rhtpa-release.0.3.z`) currently lists only:

| Product Version | Build | Build Date | backend |
|---|---|---|---|
| 2.1.0 | 0.3.8 | 2025-09-15 | `v0.3.8` |
| 2.1.1 | 0.3.12 | 2025-11-20 | `v0.3.12` |

Gaps found against the release/image evidence and the canonical template
(`docs/templates/security-matrix.template.md`):

1. Released version **2.1.3** (build 0.3.15, 2026-07-01) has no Supportability Matrix row.
2. The matrix has **no `#### Container Images` section** at all, so the
   `(2.1.3, api-rhel10)` pair is missing. The `(2.1.0, *)` and `(2.1.1, *)` component
   pairs are also missing; no image evidence was supplied for them, so they cannot be
   added and need engineer-supplied evidence too.
3. No information was supplied about 2.1.2. It is not invented here. The engineer should
   confirm whether 2.1.2 was released (and if so, give its build, date, and pin) or was
   skipped.

## 2. Evidence collected for (2.1.3, api-rhel10)

| Evidence item | Value | Status |
|---|---|---|
| Product version / build / date | 2.1.3 / 0.3.15 / 2026-07-01 | Provided |
| backend source pin | `v0.3.15` (via `artifacts.lock.yaml`, the existing pinning method) | Provided |
| Konflux release tag | `v0.3.15` | Provided |
| Resolved release commit SHA (full) | `abcdef0123456789abcdef0123456789abcdef01` | Provided |
| Image reference | `registry.example.test/trustify/api:2.1.3-rhel10` | Provided |
| Image digest | `sha256:cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc` | Provided |
| CPE | `cpe:2.3:a:example:trustify_api:2.1.3:*:*:*:*:*:*:*` | Provided |
| `org.opencontainers.image.revision` label | `fedcba9876543210fedcba9876543210fedcba98` | Provided, but **conflicts** |

## 3. Revision-label comparison (kept separate from the Container Images table)

| Product Version | Component | Resolved Release Commit SHA (`v0.3.15`) | Image `org.opencontainers.image.revision` | Result |
|---|---|---|---|---|
| 2.1.3 | api-rhel10 | `abcdef0123456789abcdef0123456789abcdef01` | `fedcba9876543210fedcba9876543210fedcba98` | **MISMATCH — UNRESOLVED — NOT VERIFIED** |

The published image's revision label does not match the commit that the `v0.3.15`
release tag resolves to. So the evidence does not show that the image at
`sha256:cccc…cccc` was built from the 2.1.3 release commit. Neither SHA is assumed to be
correct, and neither replaces the other.

## 4. Proposed matrix (complete). NOT WRITTEN

Existing source columns, Source Pinning Method, Ecosystem Mappings, and Forward Pointer
are kept exactly as they are. Existing rows are not replaced.

```markdown
<!-- Last-Updated: 2026-06-28T10:00:00Z -->   (unchanged — proposal not written)

# Stream 1: rhtpa-release.0.3.z (2.1.x stream)

## Version Stream

This Konflux release repo covers the **2.1.x** product version stream.

## Supportability Matrix

| Version | Build | Build Date | backend | Notes |
|---------|-------|------------|---------|-------|
| 2.1.0 | 0.3.8 | 2025-09-15 | `v0.3.8` | |
| 2.1.1 | 0.3.12 | 2025-11-20 | `v0.3.12` | |
| 2.1.3 | 0.3.15 | 2026-07-01 | `v0.3.15` | Proposed; image evidence UNRESOLVED (revision-label mismatch) |

#### Container Images

| Product Version | Component | Konflux Release Tag | Resolved Release Commit SHA | Image Reference | Image Digest | CPE |
|---|---|---|---|---|---|---|
| 2.1.3 | api-rhel10 | `v0.3.15` | `abcdef0123456789abcdef0123456789abcdef01` | `registry.example.test/trustify/api:2.1.3-rhel10` | `sha256:cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc` | `cpe:2.3:a:example:trustify_api:2.1.3:*:*:*:*:*:*:*` |

<!-- (2.1.3, api-rhel10): UNRESOLVED — NOT VERIFIED. Image revision label
     fedcba9876543210fedcba9876543210fedcba98 does not match resolved release SHA
     abcdef0123456789abcdef0123456789abcdef01. -->
<!-- (2.1.0, *) and (2.1.1, *): image evidence not supplied — rows pending. -->

### Source Pinning Method

- **backend**: `artifacts.lock.yaml` (download URL contains tag, e.g., `v0.3.12`)

## Ecosystem Mappings

| Ecosystem | Repository | Lock File | Check Command | Upstream Branch |
|-----------|------------|-----------|---------------|-----------------|
| Cargo | backend | `Cargo.lock` | `git show <tag>:Cargo.lock` | `release/0.3.z` |
| RPM | — | `rpms.lock.yaml` | `git show <tag>:rpms.lock.yaml` | — |

## Forward Pointer

Next stream: `2.2.x` at `git.example.com/rhtpa/rhtpa-release.0.4.z`
```

## 5. Decision

**Do not write. Keep the current matrix and `Last-Updated` unchanged.**

- The only image record, `(2.1.3, api-rhel10)`, is **UNRESOLVED — NOT VERIFIED** because
  its revision label does not match the release commit. The procedure forbids writing
  any part of the proposal, including the 2.1.3 Supportability row, while an image row
  is unresolved.
- No engineer confirmation was requested for a write, because a write is not allowed
  in this state. When a write does become allowed, it must go through Local matrix write
  safety: re-read the target and compare it against the source snapshot (the
  `security-matrix-mock.md` 2.1.x contents above), then merge or abort if it changed.
- For TC-8001's version-impact analysis, treat 2.1.3 as **not covered by verified
  matrix evidence**. Do not attribute the `v0.3.15` lock-file contents to the shipped
  2.1.3 image until the conflict is resolved. The verdict for 2.1.3 stays pending.
  Versions 2.1.0 and 2.1.1 (and the 2.2.x stream) can still be analysed from the
  existing matrix rows.

## 6. Corrected evidence requested from the engineer

1. For `registry.example.test/trustify/api:2.1.3-rhel10@sha256:cccc…cccc`, explain why
   the revision label is `fedcba98…fedcba98` and not `abcdef01…abcdef01`. Then provide
   one of:
   - a corrected image (reference and digest) whose revision label equals the resolved
     `v0.3.15` SHA, or
   - a corrected release-tag resolution, if `v0.3.15` is not the real 2.1.3 release tag
     (for example, if the tag was moved or 2.1.3 was built from a different commit).
2. Image evidence (tag, resolved SHA, reference, digest, CPE, revision label) for every
   shipped component of 2.1.0 and 2.1.1, plus any other 2.1.3 components (for example,
   other platform variants).
3. Confirmation of whether 2.1.2 exists and, if it does, its build, date, and backend pin.

When all image rows have been checked and the revision labels match, present the
complete proposal again for confirmation before any write.
