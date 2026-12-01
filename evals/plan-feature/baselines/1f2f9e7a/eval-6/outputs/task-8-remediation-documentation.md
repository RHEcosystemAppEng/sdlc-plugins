<!-- Jira metadata: Summary="Document the remediation dashboard and aggregation endpoints" | Type=Task | Parent=EPIC-A (TC-9006: trustify-backend) | additional_fields={"labels":["ai-generated-jira"],"priority":{"name":"Major"},"fixVersions":[{"name":"RHTPA 1.5.0"}]} -->

## Repository
trustify-backend

## Target Branch
main

## Description
Write documentation for the vulnerability remediation tracking dashboard delivered by TC-9006.

**What changed:** the backend adds remediation aggregation endpoints — `GET /api/v2/remediation/summary` (counts by severity × status), `GET /api/v2/remediation/by-product` (paginated per-product total/open/in-progress/resolved), `GET /api/v2/remediation/vulnerabilities` (filterable by severity, product, status; sortable; paginated) and `GET /api/v2/remediation/trend` (daily status counts, default 30 days). The UI adds a `/remediation` dashboard page with summary cards (Open, In Progress, Resolved), a 30-day progress chart and a filterable vulnerability table.

**Doc impact type:** New Content.

**Details from Documentation Considerations:** document the remediation dashboard and the aggregation endpoints. User purpose: security teams need a guide for using the dashboard (viewing the summary, filtering by product/severity/status, prioritizing Critical items); API consumers need an endpoint reference (paths, parameters, response shapes). Note in the docs that remediation status depends on advisory correlation being up to date.

Reference: Feature TC-9006.

## Acceptance Criteria
- [ ] An endpoint reference covers all four `/api/v2/remediation/*` endpoints with parameters, response shapes and error codes, matching the implemented behavior
- [ ] A user guide for the `/remediation` dashboard covers summary cards, the trend chart, and filtering/sorting the vulnerability table (UC-1 and UC-2 workflows)
- [ ] The documentation notes the dependency on up-to-date advisory correlation
- [ ] Documentation is linked from the repository README

## Test Requirements
- [ ] Verify every documented endpoint path, parameter and response field against the merged implementation (e.g. by calling each endpoint on a running instance)
- [ ] Verify the dashboard guide steps against the deployed UI (filters, sort, cards, chart)
- [ ] Review for completeness against the Documentation Considerations scope

## Dependencies
- Depends on: Task 1 — Add remediation module and GET /api/v2/remediation/summary endpoint
- Depends on: Task 2 — Add GET /api/v2/remediation/by-product endpoint
- Depends on: Task 3 — Add filterable GET /api/v2/remediation/vulnerabilities endpoint
- Depends on: Task 4 — Add GET /api/v2/remediation/trend endpoint
- Depends on: Task 5 — Add remediation API client, models, hooks and MSW mocks
- Depends on: Task 6 — Add /remediation dashboard page with summary cards and progress chart
- Depends on: Task 7 — Add filterable vulnerability table to the remediation dashboard
