# Data Extraction — TC-8002

Skill: `/sdlc-workflow:triage-security` (interactive mode; `FULLSEND_OUTPUT_DIR` not set)

## Step 0 – Configuration Validation

All required sections are present in the project CLAUDE.md (`claude-md-security-config.md`):

| Item | Value |
|---|---|
| Project key | TC |
| Cloud ID | 2b9e35e3-6bd3-4cec-b838-f4249ee02432 |
| Jira version prefix | RHTPA |
| Vulnerability issue type ID | 10024 |
| Product pages URL | https://access.example.com/product-life-cycle/rhtpa |
| Component label pattern | `pscomponent:` |
| VEX Justification custom field | customfield_12345 |
| Upstream Affected Component field | not configured (Step 4.3 and Step 7 skipped) |
| ProdSec contact / Jira account ID | not configured (no @mention of ProdSec) |
| Embargo policy URL | not configured (Step 1.7 skipped) |
| Version Streams | 2.1.x → rhtpa-release.0.3.z; 2.2.x → rhtpa-release.0.4.z |
| Source Repositories | rhtpa-backend (https://github.com/rhtpa/rhtpa-backend); no Deployment Context column → defaults to `upstream` |

## Step 0.3 – Matrix Staleness Check

- `<!-- Last-Updated: 2026-06-28T10:00:00Z -->` found in the security matrix.
- Today is 2026-12-01 → matrix is **156 days old** (threshold: 14 days).
- **Warning**: "Security matrix for streams 2.1.x and 2.2.x was last updated on
  2026-06-28 (156 days ago). The matrix may not reflect recent releases.
  Options: 1. Refresh now, 2. Proceed anyway, 3. Stop."
- Eval context: no interactive engineer; proceeding with the current matrix
  (option 2). Any 2.1.x/2.2.x releases after 2026-06-28 are not covered by this
  analysis and should be verified after a matrix refresh. Note this does not change
  the outcome for the versions that are listed — all of them are unaffected.

## Step 0.8 – Assign and Transition (proposed, not executed)

- Issue status: New, Assignee: Unassigned.
- Proposed: assign TC-8002 to the current user and transition New → Assigned
  (transition discovered dynamically via `get_transitions`).

## Step 1 – Extracted CVE Data

| Field | Value |
|---|---|
| Issue key | TC-8002 |
| Issue type / status | Vulnerability / New |
| CVE ID | CVE-2026-28940 (label + summary) |
| Summary | CVE-2026-28940 serde_json - Stack overflow on deeply nested input [rhtpa-2.2] |
| Affected component | `pscomponent:org/rhtpa-server` |
| Product version (PSIRT-claimed) | `[rhtpa-2.2]` → stream **2.2.x** |
| Affects Versions (Jira field) | RHTPA 2.2.0 |
| Vulnerable library | serde_json |
| Affected version range | `< 1.0.135` (versions before 1.0.135) |
| Fixed version | 1.0.135 |
| CVSS | 5.3 (Medium) |
| Upstream fix PR | none in remote links |
| Advisory URL | https://github.com/advisories/GHSA-2026-j9r2-m5vk (also RUSTSEC-2026-0019 in description) |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-28940 |
| Due date | 2026-07-30 |
| Existing comments | none |
| Reporter | not present in mock data (summary comment @mention would use reporter account ID from the live issue) |

All critical fields (CVE ID, library, affected range) were parsed successfully.

### Stream scope resolution

- Suffix `[rhtpa-2.2]` → matches configured Version Stream **2.2.x**.
- Issue is **scoped** to 2.2.x. Steps 3–4 and remediation decisions are scoped to
  2.2.x; other streams are analyzed for cross-stream impact only.

### Ecosystem detection

- serde_json is a Rust crate → **Cargo** ecosystem (listed in both streams'
  Ecosystem Mappings).
- Classification: source dependency. Lock file: `Cargo.lock` in `backend`
  repository; check command `git show <tag>:Cargo.lock`.

### Deployment context

- Affected repository: rhtpa-backend (backend) → deployment context `upstream`
  (default; no Deployment Context column configured).

## Step 1.5 – External CVE Data Enrichment

- MITRE CVE API and OSV.dev were **not queried** (eval constraint: no external calls).
- Treated as unavailable: "External CVE databases unavailable — using Jira
  description data only. Fix threshold confidence is reduced."
- Fix threshold used: **serde_json < 1.0.135 affected; 1.0.135 fixed** (Jira
  description; consistent with RUSTSEC-2026-0019 reference).
- Confidence note: every shipped version is at 1.0.137 or later, i.e. at least two
  patch releases above the threshold. A small change to the threshold would not
  change the result.

## Step 1.7 – Embargo Check

- Skipped: no Embargo policy URL configured. (CVSS 5.3 is also below the 7.0 trigger.)
