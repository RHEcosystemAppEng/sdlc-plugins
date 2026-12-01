# TC-8001 Triage: Data Extraction (Steps 0 to 1.7)

Mode: interactive (FULLSEND_OUTPUT_DIR not set). This is an eval run, so no Jira, git, or WebFetch calls were made. Every value below comes from the provided mock files.

## Step 0: Configuration Validation

All required sections are present in `claude-md-security-config-deploy-ctx.md`:

| Section | Status | Extracted values |
|---|---|---|
| Repository Registry | Present | rhtpa-backend (Rust backend service, serena_backend) |
| Jira Configuration | Present | Project key `TC`, Cloud ID `2b9e35e3-6bd3-4cec-b838-f4249ee02432` |
| Code Intelligence | Present | `mcp__<serena-instance>__<tool>` naming convention |
| Security Configuration / Product Lifecycle | Present | Product pages URL `https://access.example.com/product-life-cycle/rhtpa`, Jira version prefix `RHTPA`, Vulnerability issue type ID `10024`, Component label pattern `pscomponent:`, VEX Justification field `customfield_12345` |
| Security Configuration / Version Streams | Present | 2.1.x -> `git.example.com/rhtpa/rhtpa-release.0.3.z`; 2.2.x -> `git.example.com/rhtpa/rhtpa-release.0.4.z` |
| Security Configuration / Source Repositories | Present | See mapping below |

Optional fields that are not configured: Upstream Affected Component field, PS Component field, Stream field, ProdSec contact email, ProdSec Jira account ID, Embargo policy URL. Step 4.3 and Step 7 are skipped because Upstream Affected Component is not configured. Step 1.7 is skipped because no Embargo policy URL is configured.

### Source Repositories mapping (Deployment Context column present)

| Repository | URL | Deployment Context |
|---|---|---|
| rhtpa-backend | https://github.com/rhtpa/rhtpa-backend | **customer-shipped** |

The Deployment Context column exists, so the backward-compatible default (`upstream`) does not apply.

## Step 0.3: Matrix Staleness Check

| Stream | Last-Updated | Age (as of 2026-12-01) | Result |
|---|---|---|---|
| 2.1.x | 2026-06-28T10:00:00Z | 156 days | STALE (threshold is 14 days) |
| 2.2.x | 2026-06-28T10:00:00Z | 156 days | STALE (threshold is 14 days) |

> Security matrix for stream **2.1.x** / **2.2.x** was last updated on 2026-06-28 (156 days ago). The matrix may not reflect recent releases.
> Options: 1. Refresh now, 2. Proceed anyway, 3. Stop.

For this eval run, the assumed choice is **Proceed anyway**. Any 2.2.x or 2.1.x release shipped after 2026-06-28 is not covered by this analysis.

## Step 1: Parsed CVE Data

| Field | Value | Source |
|---|---|---|
| Issue key | TC-8001 | Issue |
| Status | New (full triage path) | Issue status |
| CVE ID | **CVE-2026-31812** | Label `CVE-2026-31812` and summary |
| Affected component | `pscomponent:org/rhtpa-server` | Label matching `pscomponent:` |
| Product version (PSIRT-claimed) | `[rhtpa-2.2]` | Summary suffix |
| Affects Versions (Jira field) | RHTPA 2.0.0 | `versions` field |
| Vulnerable library | **quinn-proto** | Description |
| Affected version range | **< 0.11.14** ("versions before 0.11.14") | Description |
| Fixed version | **0.11.14** | Description |
| Severity | CVSS 7.5 (High), DoS | Description |
| Upstream fix PR | https://github.com/quinn-rs/quinn/pull/2048 | Remote links |
| Advisory URL | https://github.com/advisories/GHSA-2026-qp73-x4mq (also RUSTSEC-2026-0042) | Remote links / description |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-31812 | Remote links |
| Due date | 2026-07-15 (past due as of 2026-12-01) | `duedate` |
| Existing comments | None | Comment history |
| Ecosystem | **Cargo** (Rust crate), classed as a source dependency | Library name, plus Cargo row in Ecosystem Mappings |
| Affected repository | **rhtpa-backend** (Ecosystem Mappings repository `backend`, the Rust backend for `org/rhtpa-server`) | Ecosystem Mappings + Repository Registry |
| **Deployment context** | **customer-shipped** | Source Repositories lookup for `rhtpa-backend` |

All critical fields (CVE ID, library, affected range) were parsed, so triage can continue.

### Stream scope resolution

- Suffix `[rhtpa-2.2]` maps to configured stream **2.2.x** (`rhtpa-release.0.4.z`).
- The issue is **scoped** to 2.2.x. Case A (cross-stream impact) applies if other streams are affected.

### Deployment context lookup

- Affected repository: `rhtpa-backend`
- Found in Source Repositories table: yes
- **Deployment context: `customer-shipped`**. This is recorded as CVE metadata and used in Step 8 to add the customer-shipped Coordination Guidance to each remediation task.

## Step 1.5: External CVE Data Enrichment

The MITRE and OSV.dev lookups were not run, because this eval forbids external calls. This is treated as both sources being unavailable:

> External CVE databases unavailable. Using Jira description data only. Fix threshold confidence is reduced.

Fix threshold used: **quinn-proto < 0.11.14, fixed in 0.11.14** (from the Jira description).

## Step 1.7: Embargo Check

Skipped. CVSS 7.5 is above the 7.0 threshold, but no Embargo policy URL is configured.

## Step 2: Version Impact Analysis (summary)

The lock file data is the simulated `git show <tag>:Cargo.lock` output from `security-matrix-mock.md`.

| Stream | Version | Backend tag | quinn-proto | Affected? |
|---|---|---|---|---|
| 2.1.x | 2.1.0 | v0.3.8 | 0.11.9 | YES |
| 2.1.x | 2.1.1 | v0.3.12 | 0.11.9 | YES |
| 2.2.x | 2.2.0 | v0.4.5 | 0.11.9 | YES |
| 2.2.x | 2.2.1 | v0.4.8 | 0.11.12 | YES |
| 2.2.x | 2.2.2 | v0.4.8 (retag) | same as 2.2.1 | YES (same as 2.2.1) |
| 2.2.x | 2.2.3 | v0.4.11 | 0.11.14 | NO |
| 2.2.x | 2.2.4 | v0.4.12 | 0.11.14 | NO |

Development stream: none detected. No unreleased Jira versions were available in this eval, and 2.2.x is the latest configured stream.

Dependency chain (Step 2.3.5): not available without real lock file inspection. quinn-proto is normally a transitive dependency (`quinn` -> `quinn-proto`), so the remediation tasks document both the direct and transitive approaches. The engineer must confirm the chain.

### Upstream fix status (Step 2.5)

| Stream | Ecosystem | Upstream Branch | Version at HEAD | Fixed? |
|---|---|---|---|---|
| 2.2.x | Cargo | release/0.4.z | >= 0.11.14 (inferred from tags v0.4.11/v0.4.12; HEAD not inspected) | YES (to be verified) |
| 2.1.x | Cargo | release/0.3.z | 0.11.9 at latest tag v0.3.12; HEAD not inspected | NO (assumed) |

## Step 3: Affects Versions Correction (proposed)

- Current: RHTPA 2.0.0. This is wrong: 2.0.0 is not in any supported stream.
- Proposed for the 2.2.x scope: **RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2**
- 2.1.0 and 2.1.1 are also affected but sit outside this issue's scope. They are handled through Case A (cross-stream impact).
