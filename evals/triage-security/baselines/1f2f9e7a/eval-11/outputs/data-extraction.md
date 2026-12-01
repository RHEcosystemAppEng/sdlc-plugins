# Step 1 – Data Extraction: TC-8021

Skill: `/sdlc-workflow:triage-security` (interactive mode; simulated, no Jira/git calls made)

## Step 0 – Project Configuration Validation

| Section | Status | Values extracted |
|---|---|---|
| Repository Registry | Present | rhtpa-backend (serena_backend) |
| Jira Configuration | Present | Project key `TC`, Cloud ID `2b9e35e3-6bd3-4cec-b838-f4249ee02432` |
| Code Intelligence | Present | `mcp__<serena-instance>__<tool>` naming convention |
| Security Configuration / Product Lifecycle | Present | Product pages URL `https://access.example.com/product-life-cycle/rhtpa`, Jira version prefix `RHTPA`, Vulnerability issue type ID `10024`, Component label pattern `pscomponent:`, VEX Justification field `customfield_12345` |
| Security Configuration / Version Streams | Present | 2.1.x -> rhtpa-release.0.3.z; 2.2.x -> rhtpa-release.0.4.z |
| Security Configuration / Source Repositories | Present | rhtpa-backend (no Deployment Context column -> defaults to `upstream`) |

Optional fields not configured in Security Configuration: Upstream Affected Component field,
PS Component field, Stream field, ProdSec contact email, ProdSec Jira account ID,
Embargo policy URL. Result: Step 1.7 (embargo gate) is skipped; Step 4.3 (cross-CVE overlap)
is skipped; no ProdSec @mentions. (The issue does carry `customfield_10632`/`10669`/`10832`
values, but they are not declared in Security Configuration, so the skill does not use them.)

Validation passed — proceed.

## Step 0.3 – Matrix Staleness Check

| Stream | Last-Updated | Age (as of 2026-12-01) | Result |
|---|---|---|---|
| 2.1.x / 2.2.x (mock matrix) | 2026-06-28T10:00:00Z | 156 days | STALE (> 14 days) |

Warning shown to the engineer: the matrix may not reflect recent releases. Options: refresh now,
proceed anyway, or stop. For this eval, the run assumes **Proceed anyway**.

## Step 0.8 – Assign and Transition

Status is `New` and assignee is `Unassigned`. Proposed: assign TC-8021 to the current user and
transition it to `Assigned` (transition discovered dynamically). Not executed; simulated only.

## Extracted CVE Data

| Field | Value | Source |
|---|---|---|
| Issue key | TC-8021 | Issue |
| Issue type / Status | Vulnerability / New | Issue |
| CVE ID | CVE-2026-55123 | Label + summary |
| Affected component | `pscomponent:org/rhtpa-server` | Label matching `pscomponent:` |
| Product version (PSIRT-claimed) | `[rhtpa-2.1]` | Summary suffix |
| Affects Versions (Jira field) | RHTPA 2.1.0, RHTPA 2.1.1 | `versions` field |
| Vulnerable library | tokio | Description |
| Affected version range | < 1.42.0 ("versions before 1.42.0") | Description |
| Fixed version | 1.42.0 | Description |
| Severity | CVSS 8.1 (High) | Description |
| Vulnerability | Use-after-free when a spawned task is aborted while holding a borrowed reference | Description |
| Upstream fix PR | https://github.com/tokio-rs/tokio/pull/7001 | Remote links |
| Advisory URL | https://github.com/advisories/GHSA-2026-tk91-v5pp (also RUSTSEC-2026-0088) | Remote links / description |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-55123 | Remote links |
| Due date | 2026-08-15 (already past as of 2026-12-01) | `duedate` |
| Existing comments | None | Issue |
| Existing issue links | None | Issue |

All critical fields (CVE ID, library, affected range) were parsed. No input needed from the engineer.

## Stream Scope Resolution

- Suffix `[rhtpa-2.1]` maps to configured Version Stream **2.1.x** (Konflux repo
  `git.example.com/rhtpa/rhtpa-release.0.3.z`).
- **Issue stream scope: 2.1.x (scoped).** Steps 3–8 apply only to this stream; Case A
  cross-stream logic applies to any other affected stream.
- Stream 2.1.x versions in matrix: 2.1.0 (backend `v0.3.8`), 2.1.1 (backend `v0.3.12`).

## Ecosystem Detection

- tokio is a Rust crate, so the ecosystem is **Cargo** (a source dependency). It appears in
  stream 2.1.x's Ecosystem Mappings: repo `backend`, lock file `Cargo.lock`, upstream branch
  `release/0.3.z`.
- Normal remediation would be 2 tasks per stream: either a dependency bump plus downstream
  propagation, or an upstream backport plus downstream propagation.

## Deployment Context

- Affected repository: rhtpa-backend. The Source Repositories table has no Deployment Context
  column, so the default is **`upstream`**.

## Step 1.5 – External Enrichment (simulated)

The MITRE and OSV queries were not run because external tools are disallowed in this eval. This
run uses the fix threshold from the Jira description only: tokio **< 1.42.0, fixed in 1.42.0**.
Confidence in that threshold is lower because no external source confirmed it.

## Step 1.7 – Embargo Check

Skipped: no Embargo policy URL is configured, even though CVSS 8.1 is above the 7.0 threshold.

## Step 2 – Version Impact Analysis (data gap)

The mock lock file data in `security-matrix-mock.md` has **no tokio entries** for any tag
(`v0.3.8`, `v0.3.12`, `v0.4.x`). Under the "Do NOT fabricate data" guardrail, no tokio version is
claimed for any tag. In a real run the skill would execute
`git show v0.3.8:Cargo.lock` and `git show v0.3.12:Cargo.lock` (and the 2.2.x tags) to fill in:

| Version | Backend tag | tokio version | Affected (< 1.42.0)? |
|---|---|---|---|
| 2.1.0 | v0.3.8 | not available in eval data | to be verified |
| 2.1.1 | v0.3.12 | not available in eval data | to be verified |

Contextual evidence that 2.1.x is affected: PSIRT set Affects Versions to RHTPA 2.1.0 and 2.1.1,
and the prior cross-stream triage of TC-8020 created preemptive task TC-8022 for rhtpa-2.1. That
task exists only because lock file analysis in that triage found the 2.1.x stream affected. This
evidence was enough to proceed with reconciliation. Step 3 (Affects Versions correction) is
proposed as "no change" until lock file evidence confirms it.
