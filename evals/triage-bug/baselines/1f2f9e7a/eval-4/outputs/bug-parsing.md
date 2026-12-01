# Step 1 – Fetch Bug: ACME-510

## Step 0 – Configuration validation (from claude-md-bug-config.md)

| Item | Value | Status |
|---|---|---|
| Repository Registry | acme-backend (Rust backend service, Serena: serena_backend, /home/dev/repos/acme-backend) | present |
| Project key | ACME | present |
| Cloud ID | mock-cloud-id-for-eval | present |
| Code Intelligence | section present; states no Serena MCP servers configured | present |
| Bug issue type ID | 10020 | present |
| Bug template path | docs/templates/bug-template.md (eval: bug-template-mock.md) | present |
| Bug-to-Task link type | Blocks | present |

Configuration is complete; proceed.

## Issue type validation

- Issue type on ACME-510: Bug (ID 10020)
- Configured Bug issue type ID: 10020
- Result: **match** — proceed.

## Metadata

| Field | Value |
|---|---|
| Issue key | ACME-510 |
| Web URL | https://mock-jira.example.com/browse/ACME-510 |
| Summary | API response missing pagination headers when filtering by date range |
| Status | New |
| Labels | reported-by-user |
| Component | sdlc-workflow |
| Affects Version/s | (none) — `versions` field is **not populated**; Step 4.5.1 (keep/replace/augment prompt) will be skipped and version resolution will proceed from the description |

## Parsed Required Sections (heading formats from bug template)

### Description (`### **Issue Description**`)
When calling the `/api/v2/advisories` endpoint with `filterDateRange` query parameters,
the response is missing the `X-Total-Count` and `Link` pagination headers. The response
body contains the correct filtered results, but clients relying on pagination headers
cannot determine total pages.

### Steps to Reproduce (`### **Steps to Reproduce**`)
1. Start the backend service locally.
2. Call `GET /api/v2/advisories?publishedAfter=2025-01-01&publishedBefore=2025-06-30&limit=10`.
3. Inspect the response headers.

### Expected Result (`### **Expected Result**`)
The response should include:
- `X-Total-Count: <n>` header with the total number of matching advisories
- `Link: <url>; rel="next"` header when more pages exist

### Actual Result (`### **Actual Result**`)
The response body contains the correct filtered advisories, but the `X-Total-Count`
and `Link` headers are absent. Non-filtered requests (without `publishedAfter`/`publishedBefore`)
return pagination headers correctly.

### Environment / Version (`### **Environment / Version**`)
- Product version: 0.9.0
- OS: RHEL 9.2
- Deployment: OpenShift 4.14

### Attachments (`### **Attachments**`)
None.

## Optional Sections

| Section | Present? |
|---|---|
| Root Cause (`### **Root Cause**`) | Not present |
| Suggested Fix (`### **Suggested Fix**`) | Not present |

## Required-section check

All required sections (Issue Description, Steps to Reproduce, Expected Result,
Actual Result, Environment / Version, Attachments) are present. No missing sections;
triage continues.

## Observations

- The description mentions `filterDateRange` query parameters, while the Steps to
  Reproduce use `publishedAfter` / `publishedBefore`. These are treated as the same
  date-range filter (the description likely uses a generic name).
- The Component field (`sdlc-workflow`) does not obviously correspond to a REST API
  backend; the target repository is determined from the Repository Registry
  (acme-backend, the only registered repo, a Rust backend service) and the endpoint
  path in the bug.
