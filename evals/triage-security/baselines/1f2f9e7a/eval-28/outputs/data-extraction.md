# TC-8060 — Step 1: Data Extraction

Mode: interactive (Step 0.6: `FULLSEND_OUTPUT_DIR` absent). Eval run: Jira/git/WebFetch were not called; all data comes from the fixture files.

## Step 0 – Configuration validation (from claude-md-security-config.md)

| Item | Value |
|------|-------|
| Project key | TC |
| Cloud ID | 2b9e35e3-6bd3-4cec-b838-f4249ee02432 |
| Jira version prefix | RHTPA |
| Vulnerability issue type ID | 10024 |
| Product pages URL | https://access.example.com/product-life-cycle/rhtpa |
| Component label pattern | `pscomponent:` |
| VEX Justification field | customfield_12345 |
| Upstream Affected Component field | not configured, so Step 4.3 and Step 7 are skipped |
| Embargo policy URL | not configured, so Step 1.7 is skipped |
| ProdSec contact / account ID | not configured |
| Version Streams | 2.1.x → rhtpa-release.0.3.z; 2.2.x → rhtpa-release.0.4.z |
| Source Repositories | rhtpa-backend (https://github.com/rhtpa/rhtpa-backend). The table has no Deployment Context column, so the context defaults to `upstream` |

All required sections are present, so the run continues.

## Step 0.3 – Matrix staleness check

The matrix has `Last-Updated: 2026-06-28T10:00:00Z`. Today is 2026-12-01, so the matrix is **156 days old**, past the 14-day threshold.

> Security matrix for streams **2.1.x / 2.2.x** was last updated on 2026-06-28 (156 days ago). The matrix may not reflect recent releases. Options: 1. Refresh now, 2. Proceed anyway, 3. Stop.

For this eval run the choice is **Proceed anyway**. Any 2.2.x release after 2.2.4 is missing from this analysis.

## Step 0.8 – Assign / transition (proposed, not executed)

- Assign TC-8060 to the current user.
- Transition New → Assigned. The transition ID must be discovered dynamically.

## Step 1 – Extracted CVE data

| Field | Value | Source |
|-------|-------|--------|
| Issue key | TC-8060 | Issue |
| Status | New (full triage path) | Issue |
| CVE ID | CVE-2026-99010 | Label + summary |
| Summary | CVE-2026-99010 h2 - Memory exhaustion via CONTINUATION frames [rhtpa-2.2] | Issue |
| Affected component | `pscomponent:org/rhtpa-server` | Label matching `pscomponent:` |
| Product version (PSIRT-claimed) | rhtpa-2.2 | Summary suffix |
| Affects Versions (Jira field) | RHTPA 2.2.0 | `versions` field |
| Vulnerable library | h2 (Rust crate) | Description |
| Affected version range | < 0.4.5 ("versions before 0.4.5") | Description |
| Fixed version | 0.4.5 | Description |
| Vulnerability type | DoS / memory exhaustion via unbounded CONTINUATION frames | Description |
| CVSS | 7.5 (High) | Description |
| Upstream fix PR | https://github.com/hyperium/h2/pull/800 | Remote links |
| Advisory URL | none (no GHSA link present) | Remote links |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-99010 | Remote links |
| Due date | 2026-08-15 (already past as of 2026-12-01) | `duedate` |
| Reporter | psirt-analyst (account ID `557058:psirt-analyst-mock-id`) | Issue |
| Assignee | Unassigned | Issue |
| Existing comments | none | Comment history |

### Stream scope resolution

- Suffix `[rhtpa-2.2]` maps to stream **2.2.x**, which matches the configured Version Stream `git.example.com/rhtpa/rhtpa-release.0.4.z`.
- **Issue stream scope: 2.2.x (scoped).** Steps 3, 4 and 8 are limited to 2.2.x. Other streams are checked only for Case A cross-stream impact.

### Ecosystem detection

- h2 is a Rust crate, so the ecosystem is **Cargo**. Cargo is listed in the 2.2.x Ecosystem Mappings (lock file `Cargo.lock`, repo `backend`, upstream branch `release/0.4.z`).
- Classification: **source dependency**, so each affected stream gets 2 remediation tasks.

### Deployment context

- Affected repository: rhtpa-backend (`backend`). It has no Deployment Context column, so the context defaults to `upstream`. Because the column is absent, the remediation templates omit the Coordination Guidance subsection (backward compatibility).

## Step 1.5 – External CVE data enrichment

MITRE (`cveawg.mitre.org/api/cve/CVE-2026-99010`) and OSV.dev (`api.osv.dev/v1/vulns/CVE-2026-99010`) were not queried, because external calls are forbidden in this eval. Both are treated as unavailable.

> External CVE databases unavailable. Using Jira description data only. Fix threshold confidence is reduced.

**Fix threshold used for Step 2: h2 < 0.4.5 is affected; 0.4.5 is fixed.**

## Step 1.7 – Embargo check

CVSS 7.5 meets the Critical/Important threshold. However, no Embargo policy URL is configured in Security Configuration, so this step is skipped silently.
