# Step 5 – Generated Task (would be created via jira.create_issue)

- **Project**: ACME
- **Issue type**: Task
- **Summary**: Fix missing pagination headers on /api/v2/advisories when filtering by date range
- **Labels**: `ai-generated-jira`
- **Link (Step 5b)**: link type `Blocks` — inward = <new Task> (blocks), outward = ACME-510 (is blocked by)
- **Digest (Step 5c)**: after creation, re-fetch description, run `python3 scripts/sha256-digest.py`, post `[sdlc-workflow] Description digest: <tagged-digest>` (no footnote)

---

## Repository
acme-backend

## Target Branch
main

## Description
Fixes ACME-510. `GET /api/v2/advisories` omits the `X-Total-Count` and `Link`
pagination headers when the `publishedAfter` / `publishedBefore` date-range filters
are used, even though the filtered response body is correct. Unfiltered requests
return the headers correctly. Clients relying on pagination headers cannot
determine the total number of pages for date-filtered queries. This task makes the
date-filtered path return the same pagination metadata and headers as the
unfiltered path.

## Files to Modify
- Advisories list endpoint handler for `GET /api/v2/advisories` in acme-backend — attach pagination headers for every list response, including date-filtered ones (exact path to be confirmed; not available during triage)
- Advisories date-range filtered query/service function in acme-backend — return items plus total count computed with the same date predicates (exact path to be confirmed)
- Existing advisories endpoint test module in acme-backend — add the reproducer test (exact path to be confirmed)

## API Changes
- `GET /api/v2/advisories` — MODIFY: when `publishedAfter` and/or `publishedBefore` are supplied, the response now includes `X-Total-Count` and `Link` (`rel="next"` when more pages exist) headers, matching unfiltered behavior. Response body unchanged.

## Implementation Notes
Fixes ACME-510.

**Locate the code first** (triage could not inspect the endpoint source; no Serena
instance is configured, so use Grep/Read in `/home/dev/repos/acme-backend`):
- Grep for `/advisories` route registration to find the handler.
- Grep for `X-Total-Count` / `x-total-count` to find the pagination-header helper used by the unfiltered branch.
- Grep for `published_after` / `publishedAfter` / `published_before` to find where the date-range branch diverges.

**Probable defect**: the handler (or service layer) branches on the presence of
date filters; the filtered branch returns only the page of items (no total count),
so pagination headers are not set. The unfiltered branch returns a paginated
result (items + total) that feeds the header helper.

**Fix guidance**:
- Do not duplicate header-building logic. Reuse the existing helper the
  unfiltered branch uses to emit `X-Total-Count` and `Link`.
- Make the date-filtered query produce a total count using the **same filter
  predicates** as the item query (count of in-range advisories, not the global
  count and not the page length).
- Ideally collapse the two branches into one query builder that conditionally
  applies date predicates, then always paginates and always sets headers.
- Ensure the `Link` next-page URL preserves `publishedAfter`, `publishedBefore`,
  `limit`, and any other query params.

**Reproducer test guidance** (from Steps to Reproduce, Expected vs Actual):
- Trigger: `GET /api/v2/advisories?publishedAfter=2025-01-01&publishedBefore=2025-06-30&limit=10`
  with more than 10 seeded advisories inside the range and some outside it.
- Incorrect behavior (current, test fails): `X-Total-Count` and `Link` headers absent.
- Correct behavior (after fix, test passes): `X-Total-Count` equals the number of
  in-range advisories; `Link` contains `rel="next"` with filters preserved.
- Follow the request/assertion style of the existing advisories endpoint tests in
  acme-backend.

**Persistence impact**: none — headers are computed per request; no data migration.

**Conventions**: acme-backend has no CONVENTIONS.md; follow patterns in the
surrounding handler and test code.

## Reuse Candidates
- Existing pagination-header helper used by the unfiltered `GET /api/v2/advisories` path (symbol to be identified via Grep for `X-Total-Count`) — emits `X-Total-Count` and `Link`; reuse for the filtered path
- Existing paginated query/result type used by the unfiltered advisories query — reuse so the filtered query also returns a total count

## Acceptance Criteria
- [ ] A reproducer test calls `GET /api/v2/advisories?publishedAfter=2025-01-01&publishedBefore=2025-06-30&limit=10` against seeded data and asserts `X-Total-Count` and `Link` (`rel="next"`) headers are present; it fails before the fix and passes after
- [ ] Date-filtered requests return `X-Total-Count` equal to the total number of advisories matching the date range
- [ ] Date-filtered requests return a `Link` header with `rel="next"` when more pages exist, and the next URL preserves the date filters and `limit`
- [ ] No `rel="next"` link is emitted on the last page of a filtered result
- [ ] Unfiltered requests continue to return correct pagination headers (no behavior change)
- [ ] No regression in existing tests

## Test Requirements
- [ ] Reproducer test: seed > 10 advisories published within 2025-01-01..2025-06-30 plus some outside; request the filtered URL with `limit=10`; assert `X-Total-Count` == in-range count and `Link` contains `rel="next"` with `publishedAfter`/`publishedBefore`/`limit` preserved (fails before fix: headers absent)
- [ ] Test with only `publishedAfter` and with only `publishedBefore` to cover partial filters
- [ ] Test the last page of a filtered result: `X-Total-Count` present, no `rel="next"`
- [ ] Control test: unfiltered request still returns both headers with the global total

## Verification Commands
- `cargo test` — all tests pass, including the new reproducer
- `curl -si "http://localhost:8080/api/v2/advisories?publishedAfter=2025-01-01&publishedBefore=2025-06-30&limit=10"` — response includes `X-Total-Count` and `Link` headers (adjust host/port to local config)

## Bug Context

- **Bug**: [ACME-510](https://mock-jira.example.com/browse/ACME-510)
- **Steps to Reproduce**: Start the backend locally; call `GET /api/v2/advisories?publishedAfter=2025-01-01&publishedBefore=2025-06-30&limit=10`; inspect response headers.
- **Expected Result**: `X-Total-Count: <n>` with the total matching advisories, and `Link: <url>; rel="next"` when more pages exist.
- **Actual Result**: Body contains correctly filtered advisories, but `X-Total-Count` and `Link` headers are absent; unfiltered requests return the headers correctly.
- **Root Cause**: The date-range filtered branch of the advisories list endpoint returns only the page of items without total-count/pagination metadata, so the pagination-header helper is never applied for filtered requests. (Exact source location to be confirmed by the implementer.)
- **Affects Version**: RHTPA 0.9.0 (ID 62643), pending user confirmation in Step 4.5
