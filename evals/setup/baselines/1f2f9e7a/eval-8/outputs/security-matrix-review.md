# Proposed security-matrix.md Scaffold — Review

## Context

- Source CLAUDE.md: `evals/setup/files/claude-md-configured-with-non-rhtpa-security.md`
- Security Configuration status: present and fully populated (no `{{placeholder}}` markers) — "Security Configuration is up to date"
- Jira version prefix: `MYPRODUCT` (non-RHTPA product; preserved as-is, not used to rewrite any template text)
- Version Stream: `2.1.x`
  - Konflux Release Repo: `git.downstream.example.com/my-org/product-release.2.1.z`
  - Local Path: `/home/user/product-release.2.1.z`
  - Security Matrix Path: `security-matrix.md` (relative to the project working directory)
- Configured Source Repositories (in order): `backend`, `frontend-ui`

## Step 10.5 — Existence Check (simulated)

- `security-matrix.md` — **missing**
- Prompt: "security-matrix.md for stream 2.1.x is missing. Would you like me to scaffold it at `security-matrix.md` from `docs/templates/security-matrix.template.md`?"
- User response: **Yes — confirm scaffold**

## Scaffold Source

- Template: plugin-root `docs/templates/security-matrix.template.md` (canonical template)
- NOT used: `docs/templates/security-matrix.md` (worked example only)

## Expansion Rules Applied

- `{source-repo-name}` header cell in the Supportability Matrix expanded in lockstep into one column per configured Source Repository: `backend`, `frontend-ui`.
- Matching separator cell (`---`) expanded in lockstep: one separator per source column (7 columns total in header, separator, and value rows).
- Matching value cell `` `{source-ref}` `` expanded in lockstep: one cell per source column.
- `- **{source-repo-name}**: {source-pinning-method}` expanded into one Source Pinning Method entry per configured repository (`backend`, `frontend-ui`).
- All other content preserved verbatim from the template: fixed headings (including `# Security Matrix — {stream} Stream`), HTML comments, fixed columns (Product Version, Build, Build Date, Notes), the Container Images table, the Ecosystem Mappings table, and the Forward Pointer section.
- No other placeholders (`{stream}`, `{version}`, `{build}`, `{build-date}`, `{source-ref}`, `{source-pinning-method}`, Container Images, Ecosystem Mappings, `{forward-pointer}`) were substituted — they remain for later population (e.g., by `/triage-security` on demand).
- No `<!-- Last-Updated: ... -->` line added (that is only set after Step 10.6 population, which was declined).

## Proposed File Content — `security-matrix.md`

````markdown
# Security Matrix — {stream} Stream

<!-- Canonical template for security matrix files. Copy this file to the path
     specified in your Security Configuration's Version Streams table
     (e.g., docs/security-matrix-2.2.x.md) and replace placeholders with
     concrete values. The triage-security skill validates existing matrices
     against this structure. -->

## Version Stream

<!-- Identifies which product version stream this matrix covers. -->

This Konflux release repo covers the **{stream}** product version stream.

## Supportability Matrix

<!-- One row per product version built from this release stream. Expand
     {source-repo-name} and its matching separator/value cells in lockstep into
     one column per repository in Security Configuration > Source Repositories.
     Each source column contains that repository's tag or commit pinned in Konflux. -->

| Product Version | Build | Build Date | backend | frontend-ui | Notes |
|---|---|---|---|---|---|
| {version} | {build} | {build-date} | `{source-ref}` | `{source-ref}` | |

#### Container Images

<!-- Add one row for every unique product-version/component pair. Keep the
     Konflux release tag, the full commit SHA resolved from that tag, the
     published image reference, and the immutable OCI image digest distinct.
     The published image's org.opencontainers.image.revision label must equal
     the resolved release commit SHA. Do not mark an image row verified when
     evidence is missing or those values do not match. -->

| Product Version | Component | Konflux Release Tag | Resolved Release Commit SHA | Image Reference | Image Digest | CPE |
|---|---|---|---|---|---|---|
| {version} | {component} | `{release-tag}` | `{release-commit-sha}` | `{image-reference}` | `sha256:{image-digest}` | `{cpe}` |

### Source Pinning Method

<!-- Repeat one entry per configured Source Repositories row, using the same
     repository short name. Describe how its commit or tag is pinned in Konflux;
     common methods include git submodules, artifacts.lock.yaml, or build-config tags. -->

- **backend**: {source-pinning-method}
- **frontend-ui**: {source-pinning-method}

## Ecosystem Mappings

<!-- One row per tracked ecosystem:
     - Repository: configured short name, or — when not applicable
     - Lock File: file name within that repository, blank when none exists
     - Check Command: inspect a dependency at the pinned ref (e.g., git show
       <commit>:<lock-file>)
     - Upstream Branch: branch used to check whether a fix is available upstream
     triage-security uses these mappings for released-version and fix checks. -->

| Ecosystem | Repository | Lock File | Check Command | Upstream Branch |
|---|---|---|---|---|
| {ecosystem} | {repository} | `{lock-file}` | `{check-command}` | `{upstream-branch}` |

## Forward Pointer

<!-- Points to the next version stream's matrix, or "None" for the latest
     development stream. Helps navigation across streams. -->

{forward-pointer}
````

## Write Semantics (would apply on a real run)

- Re-read `security-matrix.md` immediately before writing.
- Create with **create-if-absent** semantics. If the file appeared after the initial existence check, preserve the current file, report "security-matrix.md now exists — not overwritten", and do not write the scaffold.
- If a merge is requested instead, build a proposal from the current file, show the complete merged result, and get fresh confirmation.
- If create-if-absent cannot be guaranteed, abort rather than overwrite.
- In this eval, nothing was written to the project; this review is the proposal only.

## Step 10.6 — Populate Supportability and Image Identity (Optional)

- Prompt: "Would you like me to populate the Supportability Matrix and Container Images table from release history and published-image evidence?"
- User response: **Declined**
- Result: matrix left as scaffolded; no release history read, no image revision checks, no `Last-Updated` timestamp set. The matrix can be populated later on demand by `/triage-security`.
