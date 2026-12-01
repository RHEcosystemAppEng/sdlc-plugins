# Step 1.5 – External CVE Data Enrichment: CVE-2026-48901 (h2)

External sources are always queried (not a fallback). For this eval, the mock responses
embedded in the fixture were used instead of live WebFetch calls.

## 1. MITRE CVE API

Source: `https://cveawg.mitre.org/api/cve/CVE-2026-48901` (mock)

| Field | Value |
|-------|-------|
| Vendor / product | hyperium / h2 |
| Status | affected |
| `lessThan` | **0.4.8** |
| `lessThanOrEqual` | — |
| versionType | semver |
| Derived affected range | < 0.4.8 |
| Derived fixed version | 0.4.8 |

## 2. OSV.dev API

Source: `https://api.osv.dev/v1/vulns/CVE-2026-48901` (mock)

| Field | Value |
|-------|-------|
| OSV ID | RUSTSEC-2026-0089 (alias CVE-2026-48901) |
| Ecosystem / package | crates.io / h2 |
| Range type | SEMVER |
| `introduced` | 0 |
| `fixed` | **0.4.8** |
| `last_affected` | — |
| Derived affected range | >= 0, < 0.4.8 |
| Derived fixed version | 0.4.8 |
| Severity | not present in OSV record; CVSS 7.5 (High) from Jira description |

## 3. Cross-validation

Fix threshold comparison for CVE-2026-48901 (h2):

| Source           | Affected range                  | Fixed version  | Precision |
|------------------|---------------------------------|----------------|-----------|
| Jira description | "versions prior to the fix"     | "see advisory" | Imprecise — no numeric threshold |
| MITRE CVE API    | < 0.4.8                         | 0.4.8          | Structured (`lessThan`) |
| OSV.dev          | >= 0 (introduced 0), < 0.4.8    | 0.4.8          | Structured (`events`) |

### Result: Agreement (no conflict)

- MITRE and OSV.dev agree exactly: fixed in **0.4.8**, all versions below are affected.
- The Jira description contains no numeric threshold, so it neither contradicts nor confirms
  the external data — it is consistent with "prior to the fix". There is no disagreement to
  escalate to the engineer.
- Per the precedence rule, the structured external data is authoritative for Step 2.3.

**Enriched fix threshold (passed to Step 2.3): h2 `< 0.4.8` affected; `>= 0.4.8` fixed.**

Confidence: High (two independent structured sources agree; Jira prose was the only imprecise source).

Note: version 0.4.8 is itself **not** affected (`lessThan` is exclusive; OSV `fixed` marks the
first fixed version). This matters for 2.2.0/2.2.1/2.2.2, which ship exactly 0.4.8.

## Step 1.7 – Embargo Check

CVSS 7.5 meets the Important threshold, but no Embargo policy URL is configured in Security
Configuration → step skipped silently.
