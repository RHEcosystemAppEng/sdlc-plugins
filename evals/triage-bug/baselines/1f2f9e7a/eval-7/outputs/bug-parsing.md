# Step 0 / Step 1 — Configuration Validation and Bug Parsing (ACME-520)

## Step 0 — Project Configuration Validation

Source: `claude-md-bug-config.md` (project CLAUDE.md)

| Required section | Present | Values extracted |
|---|---|---|
| Repository Registry | Yes | `acme-backend` — Rust backend service — Serena instance `serena_backend` — `/home/dev/repos/acme-backend` |
| Jira Configuration | Yes | Project key: `ACME`; Cloud ID: `mock-cloud-id-for-eval` |
| Code Intelligence | Yes | No Serena MCP servers configured — fall back to Read/Grep/Glob |
| Bug Configuration | Yes | Bug issue type ID: `10020`; Bug template path: `docs/templates/bug-template.md`; Bug-to-Task link type: `Blocks` |

Result: configuration is complete. Proceed.

## Step 0.5 — Jira Access

Not exercised (eval mode: no Jira MCP / REST calls). Bug data taken from `bug-issue-persistence-impact.md`.

## Step 1 — Fetch Bug

### Issue type validation

- Issue `issuetype.id`: `10020` (Bug)
- Configured Bug issue type ID: `10020`
- Result: **match** — issue is a Bug; triage continues.

### Metadata

| Field | Value |
|---|---|
| Key | ACME-520 |
| Web URL | https://mock-jira.example.com/browse/ACME-520 |
| Summary | Risk scores are computed with wrong denominator, producing inflated values |
| Status | New |
| Labels | `reported-by-user` |
| Component | `risk-engine` |
| Affects Version/s | (none) — `versions` field is **not** populated (Step 4.5 will not need keep/replace/augment prompt) |

### Template heading formats (from `bug-template-mock.md`)

Required: `### **Issue Description**`, `### **Steps to Reproduce**`, `### **Expected Result**`, `### **Actual Result**`, `### **Environment / Version**`, `### **Attachments**`
Optional: `### **Root Cause**`, `### **Suggested Fix**`

### Parsed Required Sections

| Section | Found | Content |
|---|---|---|
| Description (`Issue Description`) | Yes | The `compute_risk_score()` function in the risk engine divides by total dependencies instead of vulnerable dependencies, producing inflated risk scores for all assessments. |
| Steps to Reproduce | Yes | 1. Ingest an SBOM with 100 total dependencies, 5 of which are vulnerable. 2. Create a risk assessment for the ingested SBOM. 3. Retrieve the risk assessment via `GET /api/v2/assessments/{id}`. 4. Inspect the `risk_score` field. |
| Expected Result | Yes | The risk score should be `5 / 100 = 0.05` (vulnerable / total). |
| Actual Result | Yes | The risk score is `100 / 5 = 20.0` (total / vulnerable). The numerator and denominator are swapped. |
| Environment / Version | Yes | Not specified. |
| Attachments | Yes | None. |

All required sections are present — no missing-section stop condition.

### Parsed Optional Sections

| Section | Found | Content |
|---|---|---|
| Root Cause | No | — (reporter's Description does hint at the cause: operands swapped in `compute_risk_score()`) |
| Suggested Fix | No | — |

### Notes for later steps

- Environment / Version is "Not specified." — no version pattern can be extracted; Step 4.5 goes directly to gap flagging (4.5.6).
- Component `risk-engine` narrows the investigation to the risk module of `acme-backend`.
