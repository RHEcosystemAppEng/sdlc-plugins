<!-- Jira metadata: Summary="Add GET /api/v2/remediation/by-product endpoint" | Type=Task | Parent=EPIC-A (TC-9006: trustify-backend) | additional_fields={"labels":["ai-generated-jira"],"priority":{"name":"Major"},"fixVersions":[{"name":"RHTPA 1.5.0"}]} -->

## Repository
trustify-backend

## Target Branch
main

## Description
Implement `GET /api/v2/remediation/by-product`, returning a per-product remediation breakdown (total, open, in-progress, resolved counts) for the TC-9006 dashboard and its product filter. Because large portfolios (>50 products) are expected, the endpoint is paginated using the shared `PaginatedResults<T>` wrapper.

## Files to Modify
- `modules/fundamental/src/remediation/model/mod.rs` — export the new model
- `modules/fundamental/src/remediation/service/mod.rs` — add `RemediationService::by_product()`
- `modules/fundamental/src/remediation/endpoints/mod.rs` — register the `/by-product` route
- `tests/api/remediation.rs` — add by-product tests

## Files to Create
- `modules/fundamental/src/remediation/model/by_product.rs` — `ProductRemediation` struct
- `modules/fundamental/src/remediation/endpoints/by_product.rs` — handler

## API Changes
- `GET /api/v2/remediation/by-product?offset={u64}&limit={u64}&sort={field}` — NEW: returns
  `PaginatedResults<{ "product": string, "total": u64, "open": u64, "in_progress": u64, "resolved": u64 }>` i.e. `{ "items": [...], "total": u64 }`. Default sort: `open` descending.

## Implementation Notes
- Group by the product attribute derived from SBOM metadata on `entity/src/sbom.rs` (confirm the product name/CPE field at implementation time) joined through `entity/src/sbom_advisory.rs`. Reuse the status mapping function added to `RemediationService` in Task 1 — do not duplicate it.
- Use `common/src/db/query.rs` helpers for pagination and sorting and wrap results in `common/src/model/paginated.rs::PaginatedResults<T>`, mirroring `modules/fundamental/src/sbom/endpoints/list.rs`.
- Per CONVENTIONS.md §Response types: list endpoints return `PaginatedResults<T>`. Applies: task modifies `modules/fundamental/src/remediation/endpoints/by_product.rs` matching the convention's Rust list endpoint scope. Example: `modules/fundamental/src/advisory/endpoints/list.rs`.
- Per CONVENTIONS.md §Query helpers: use the shared filtering/pagination/sorting helpers. Applies: task modifies `modules/fundamental/src/remediation/service/mod.rs` matching the convention's Rust service/query scope. Example: `modules/fundamental/src/sbom/service/sbom.rs`.
- Per CONVENTIONS.md §Error handling: return `Result<T, AppError>` with `.context()`. Applies: task modifies `modules/fundamental/src/remediation/endpoints/by_product.rs` matching the convention's Rust handler scope.
- Per CONVENTIONS.md §Testing: `assert_eq!(resp.status(), StatusCode::OK)` against the PostgreSQL test DB. Applies: task modifies `tests/api/remediation.rs` matching the convention's `tests/api/*.rs` scope. Example: `tests/api/sbom.rs`.
- Constraints (docs/constraints.md): §1.4/§1.5 scope and inspect-before-modify; §2.1–2.3 commit format, Jira footer, `Assisted-by:`; §3.1–3.3 branch/PR rules with `--base main`; §5.1–5.4 file scope, patterns, no duplication.

## Reuse Candidates
- `common/src/model/paginated.rs::PaginatedResults` — paginated response wrapper
- `common/src/db/query.rs` — pagination/sorting helpers
- `modules/fundamental/src/remediation/service/mod.rs::RemediationService` (Task 1) — status mapping
- `modules/fundamental/src/sbom/endpoints/list.rs` — paginated list handler pattern

## Acceptance Criteria
- [ ] `GET /api/v2/remediation/by-product` returns 200 with `items` and `total`
- [ ] Each item includes `product`, `total`, `open`, `in_progress`, `resolved`; `total` == `open + in_progress + resolved`
- [ ] `offset`/`limit` paginate correctly; `total` reflects the full product count
- [ ] Products with no correlated vulnerabilities are excluded or zero-filled consistently (documented in code)

## Test Requirements
- [ ] Integration test: multiple products with known counts return the expected per-product breakdown
- [ ] Integration test: pagination with >`limit` products returns correct page and `total`
- [ ] Integration test: empty database returns `{ items: [], total: 0 }` with 200

## Verification Commands
- `cargo test --test api remediation` — all remediation tests pass

## Documentation Updates
- `README.md` — add `/api/v2/remediation/by-product` to the API endpoint list

## Dependencies
- Depends on: Task 1 — Add remediation module and GET /api/v2/remediation/summary endpoint
