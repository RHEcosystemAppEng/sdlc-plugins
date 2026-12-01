# Step 1 – Data Extraction: TC-8001

## Step 0 – Configuration validation (prerequisite)

Mode: interactive. `FULLSEND_OUTPUT_DIR` is not set, so Steps 0.7 (trusted Fullsend input) and the Fullsend serialization rules do not apply.

All the required sections are present in the project CLAUDE.md (`claude-md-security-config-embargo.md`): Repository Registry, Jira Configuration, Code Intelligence, and Security Configuration (Product Lifecycle, Version Streams, Source Repositories).

| Config item | Value |
|---|---|
| Project key | TC |
| Cloud ID | 2b9e35e3-6bd3-4cec-b838-f4249ee02432 |
| Jira version prefix | RHTPA |
| Vulnerability issue type ID | 10024 |
| Product pages URL | https://access.example.com/product-life-cycle/rhtpa |
| Component label pattern | `pscomponent:` |
| VEX Justification custom field (optional) | customfield_12345 |
| **Embargo policy URL (optional)** | **https://example.com/security/embargo-policy** (configured, so Step 1.7 is active) |
| Upstream Affected Component field (optional) | not configured, so Steps 4.3 and 7 are skipped |
| PS Component / Stream custom fields (optional) | not configured |
| ProdSec contact email / Jira account ID (optional) | not configured, so no @mentions in Steps 3 and 4.3 |
| Version Streams | 2.1.x → `git.example.com/rhtpa/rhtpa-release.0.3.z` (`/home/dev/repos/rhtpa-release.0.3.z`); 2.2.x → `git.example.com/rhtpa/rhtpa-release.0.4.z` (`/home/dev/repos/rhtpa-release.0.4.z`) |
| Source Repositories | rhtpa-backend → https://github.com/rhtpa/rhtpa-backend (`/home/dev/repos/rhtpa-backend`) |

The Embargo policy URL is an optional field. It was read without error. Because it is present, the Step 1.7 embargo gate is enabled. If it were absent, Step 1.7 would be skipped silently and no error would be raised.

### Step 0.3 – Matrix staleness

The matrix has `<!-- Last-Updated: 2026-06-28T10:00:00Z -->`. Today is 2026-12-01, which makes the matrix 156 days old. That is past the 14-day threshold, so the engineer sees this warning:

> Security matrix for streams **2.1.x / 2.2.x** was last updated on 2026-06-28 (156 days ago). The matrix may not reflect recent releases.
> Options: 1. Refresh now  2. Proceed anyway  3. Stop

For this eval run the choice was **Proceed anyway**, using the supplied mock matrix.

### Step 0.8 – Assign and transition

Proposed actions, each requiring engineer confirmation:
- Assign TC-8001 to the current user.
- Transition it New → Assigned. The transition is discovered dynamically through `get_transitions`.

These are not executed in the eval.

## Step 1 – Parsed CVE data

| Field | Value | Source |
|---|---|---|
| Issue key | TC-8001 | Issue |
| Status | New (full triage path) | Issue status |
| CVE ID | CVE-2026-31812 | Label `CVE-2026-31812` + summary |
| Affected component | `pscomponent:org/rhtpa-server` | Label matching `pscomponent:` |
| Affected source repository | rhtpa-backend (`backend` in the Ecosystem Mappings) | Component, Ecosystem Mappings |
| Product version (PSIRT-claimed) | `[rhtpa-2.2]` → stream **2.2.x** | Summary suffix |
| Affects Versions (Jira field) | RHTPA 2.0.0 | `versions` field |
| Vulnerable library | quinn-proto | Description |
| Ecosystem | Cargo (Rust crate), a source dependency, so 2 tasks per stream | Library + Ecosystem Mappings |
| Affected version range | `< 0.11.14` ("versions before 0.11.14") | Description |
| Fixed version | 0.11.14 | Description |
| Severity / CVSS | 7.5 (High) | Description |
| Vulnerability type | Denial of service: panic from an excessive STREAMS frame count | Description |
| Upstream fix PR | https://github.com/quinn-rs/quinn/pull/2048 | Remote links |
| Advisory URL | https://github.com/advisories/GHSA-2026-qp73-x4mq (also RUSTSEC-2026-0042) | Remote links / references |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-31812 | Remote links |
| Due date | 2026-07-15 | `duedate` |
| Assignee | Unassigned | Issue |
| Existing comments | none | Comment history |
| Deployment context | not configured (no Deployment Context column), so it defaults to `upstream`. Coordination Guidance is omitted for backward compatibility | Source Repositories |

**Stream scope:** the issue is scoped to **2.2.x**. The suffix `[rhtpa-2.2]` matches the configured 2.2.x Version Stream.

**Critical fields:** CVE ID, library, and affected range were all parsed, so triage can continue.

## Step 1.5 – External CVE enrichment

The MITRE and OSV queries were not executed, because the eval forbids external calls. The skill's "Unavailable" branch applies:

> ⚠ External CVE databases unavailable — using Jira description data only. Fix threshold confidence is reduced.

Fix threshold used for Step 2: **quinn-proto < 0.11.14 (fixed in 0.11.14)**, taken from the Jira description.
