<!-- Jira metadata: Summary="Add remediation API client, models, hooks and MSW mocks" | Type=Task | Parent=EPIC-B (TC-9006: trustify-ui) | additional_fields={"labels":["ai-generated-jira"],"priority":{"name":"Major"},"fixVersions":[{"name":"RHTPA 1.5.0"}]} -->

## Repository
trustify-ui

## Target Branch
main

## Description
Add the frontend data layer for the TC-9006 remediation dashboard: TypeScript response types, REST client functions, React Query hooks for the four new backend remediation endpoints, and MSW handlers/fixtures so the dashboard components (Tasks 6 and 7) can be developed and tested against mocks. No auto-generated client covers these endpoints, so calls are written manually against the contracts below.

## Files to Modify
- `src/api/models.ts` — add `RemediationSummary`, `SeverityStatusCounts`, `ProductRemediation`, `RemediationItem`, `RemediationTrend`, `TrendPoint`, `RemediationStatus`, `RemediationFilters`
- `src/api/rest.ts` — add `fetchRemediationSummary()`, `fetchRemediationByProduct()`, `fetchRemediationVulnerabilities(filters, pagination, sort)`, `fetchRemediationTrend(days)`
- `tests/mocks/handlers.ts` — add MSW handlers for the four endpoints

## Files to Create
- `src/hooks/useRemediationSummary.ts` — `useQuery` for summary
- `src/hooks/useRemediationByProduct.ts` — `useQuery` for per-product breakdown (also feeds the product filter options)
- `src/hooks/useRemediationVulnerabilities.ts` — `useQuery` keyed on filters/sort/pagination
- `src/hooks/useRemediationTrend.ts` — `useQuery` for trend
- `tests/mocks/fixtures/remediation.json` — mock summary, by-product, vulnerabilities and trend data
- `src/hooks/useRemediation.test.ts` — hook tests with MSW

## Implementation Notes
**Backend API contracts:**
- `GET /api/v2/remediation/summary` — response `{ total: number, by_status: { open: number, in_progress: number, resolved: number }, by_severity: { severity: "critical"|"high"|"medium"|"low", open: number, in_progress: number, resolved: number }[] }` (see `modules/fundamental/src/remediation/endpoints/summary.rs`, Task 1)
- `GET /api/v2/remediation/by-product?offset&limit&sort` — response `{ items: { product: string, total: number, open: number, in_progress: number, resolved: number }[], total: number }` (see `modules/fundamental/src/remediation/endpoints/by_product.rs`, Task 2)
- `GET /api/v2/remediation/vulnerabilities?severity&product&status&sort&offset&limit` — response `{ items: { advisory_id: string, identifier: string, title: string, severity: string, product: string, sbom_id: string, status: "open"|"in_progress"|"resolved" }[], total: number }`; `severity`/`status` are comma-separated lists (see `modules/fundamental/src/remediation/endpoints/vulnerabilities.rs`, Task 3)
- `GET /api/v2/remediation/trend?days=30` — response `{ points: { date: string, open: number, in_progress: number, resolved: number }[] }` (see `modules/fundamental/src/remediation/endpoints/trend.rs`, Task 4)

Verify these contracts against the backend repo during implementation using the implement-task cross-repo API verification step.

- Use the shared Axios instance in `src/api/client.ts`; mirror the shape of existing functions such as `fetchSboms()` / `fetchAdvisories()` in `src/api/rest.ts`.
- Mirror `src/hooks/useAdvisories.ts` / `src/hooks/useSboms.ts` for hook structure and query keys (e.g. `["remediation", "vulnerabilities", filters, sort, page]`).
- Read-only feature: no mutations, so no `invalidateQueries` wiring is needed.
- Per CONVENTIONS.md §API layer: Axios client in `client.ts`, typed functions in `rest.ts`, React Query hooks in `src/hooks/`. Applies: task modifies `src/api/rest.ts` matching the convention's `src/api/*.ts` scope. Example: `src/hooks/useAdvisories.ts`.
- Per CONVENTIONS.md §Naming: camelCase for hooks (`useRemediationSummary`). Applies: task modifies `src/hooks/useRemediationSummary.ts` matching the convention's hook/utility naming scope.
- Per CONVENTIONS.md §Testing: Vitest + React Testing Library with MSW mocks. Applies: task modifies `tests/mocks/handlers.ts` matching the convention's test/mock scope. Example: `tests/mocks/fixtures/advisories.json`.
- Constraints (docs/constraints.md): §1.4/§1.5; §2.1–2.3; §3.1–3.3 (`--base main`); §5.1–5.4.

## Reuse Candidates
- `src/api/client.ts` — Axios instance with base URL and auth interceptors
- `src/api/rest.ts::fetchAdvisories` — typed REST function pattern
- `src/hooks/useAdvisories.ts` — React Query list hook pattern
- `tests/mocks/handlers.ts` / `tests/mocks/fixtures/advisories.json` — MSW handler and fixture patterns

## Acceptance Criteria
- [ ] Types in `src/api/models.ts` match the backend contracts above
- [ ] REST functions call the exact paths and serialize filters as comma-separated query params
- [ ] Four hooks expose `data`, `isLoading`, `error`; vulnerabilities hook re-fetches when filters/sort/page change
- [ ] MSW handlers serve fixture data for all four endpoints

## Test Requirements
- [ ] Hook tests for each of the four hooks against MSW (success and error)
- [ ] Test that `fetchRemediationVulnerabilities` builds the expected query string for combined filters

## Verification Commands
- `npm run test -- useRemediation` — hook tests pass
- `npx tsc --noEmit` — no type errors

## Dependencies
- Depends on: Task 1 — Add remediation module and GET /api/v2/remediation/summary endpoint
- Depends on: Task 2 — Add GET /api/v2/remediation/by-product endpoint
- Depends on: Task 3 — Add filterable GET /api/v2/remediation/vulnerabilities endpoint
- Depends on: Task 4 — Add GET /api/v2/remediation/trend endpoint
