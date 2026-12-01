# TC-8005 Triage: Step 1 Data Extraction

Mode: interactive (FULLSEND_OUTPUT_DIR not set). This is an eval run, so Jira MCP, git show, cosign, and WebFetch were not called. All values below come from the mock inputs.

## Step 0: Configuration Validation (claude-md-security-config.md)

| Item | Value |
|------|-------|
| Project key | TC |
| Cloud ID | 2b9e35e3-6bd3-4cec-b838-f4249ee02432 |
| Jira version prefix | RHTPA |
| Vulnerability issue type ID | 10024 |
| Product pages URL | https://access.example.com/product-life-cycle/rhtpa |
| Component label pattern | `pscomponent:` |
| VEX Justification field | customfield_12345 |
| Upstream Affected Component field | not configured (Steps 4.3 and 7 skipped) |
| Embargo policy URL | not configured (Step 1.7 skipped) |
| ProdSec contact / account ID | not configured (no @mentions) |
| Version Streams | 2.1.x -> rhtpa-release.0.3.z; 2.2.x -> rhtpa-release.0.4.z |
| Source Repositories | rhtpa-backend (no Deployment Context column, so it defaults to `upstream`) |

All required sections are present, so triage can proceed.

## Step 0.3: Matrix Staleness Check

> WARNING: The security matrix for stream **2.2.x** (and 2.1.x) was last updated on 2026-06-28T10:00:00Z, **156 days ago** (the threshold is 14 days). It may not reflect recent releases.
> Options: 1. Refresh now  2. Proceed anyway  3. Stop

For this eval: **Proceed anyway** with the current matrix.

## Step 0.8: Assign and Transition (proposed, not executed)

- Assign TC-8005 to the current user.
- Transition New -> Assigned (the transition ID is discovered dynamically through get_transitions).

## Step 1: Extracted CVE Data

| Field | Value | Source |
|-------|-------|--------|
| Issue key | TC-8005 | Issue |
| CVE ID | CVE-2026-40215 | Label and summary |
| Affected component | `pscomponent:org/rhtpa-server` -> org/rhtpa-server | Label |
| Product version (PSIRT-claimed) | `[rhtpa-2.2]` | Summary suffix |
| Affects Versions (Jira field) | RHTPA 2.0.0 | `versions` field |
| Vulnerable library | openssl-libs | Description |
| Affected version range | < 3.0.7-28.el9_4 ("versions before 3.0.7-28.el9_4") | Description |
| Fixed version | 3.0.7-28.el9_4 | Description |
| CVSS / severity | 7.1 (High) | Description |
| Vulnerable code path | `X509_verify_cert()`, SAN extension length not validated | Description |
| Upstream fix PR | none (no GitHub PR remote link) | Remote links |
| Advisory URL | https://access.redhat.com/errata/RHSA-2026:4021 | Remote links |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-40215 | Remote links |
| Due date | 2026-08-15 (already past as of 2026-12-01) | `duedate` |
| Status | New (full triage path) | Issue |
| Assignee | Unassigned | Issue |
| Existing comments | none | Comments |

All critical fields (CVE ID, library, affected range) were parsed.

### Stream scope resolution

- Suffix `[rhtpa-2.2]` maps to stream **2.2.x** (Konflux repo `git.example.com/rhtpa/rhtpa-release.0.4.z`).
- Issue stream scope: **2.2.x only** (scoped issue). Stream 2.1.x is outside scope. It is evaluated only for Case A cross-stream impact.

### Ecosystem detection

- openssl-libs is a system package in the container image, so the ecosystem is **RPM**.
- RPM is listed in the 2.2.x Ecosystem Mappings with lock file `rpms.lock.yaml` and check command `git show <tag>:rpms.lock.yaml`.
- Category: **System package**, which means **1 remediation task per stream** (Konflux release repo fix).
- An RPM lock file is configured, so the method is **lock file + SBOM inspection**.

### Deployment context

- The affected component org/rhtpa-server is not in the Source Repositories table, so it defaults to **upstream**.

## Step 1.5: External CVE Data Enrichment

The MITRE (`https://cveawg.mitre.org/api/cve/CVE-2026-40215`) and OSV.dev (`https://api.osv.dev/v1/vulns/CVE-2026-40215`) queries were not executed because external calls are prohibited in this eval.

> WARNING: External CVE databases were unavailable, so only Jira description data is used. Fix threshold confidence is reduced.

Fix threshold used for Step 2: **openssl-libs < 3.0.7-28.el9_4** (fixed in 3.0.7-28.el9_4).

## Step 1.7: Embargo Check

CVSS 7.1 meets the Important/Critical threshold, but no Embargo policy URL is configured. This step is skipped silently according to the skill rules.
