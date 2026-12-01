# Reuse Analysis — TC-9203

This plan applies the implement-task Step 6 **Reuse** rules: (1) the code exists and is exported, so import it; (2) it exists but isn't exported, so either export it from a crate that is already a dependency or inline a copy; (3) it doesn't exist, so declare it in the right shared location; (4) record any choice to export or inline.

## Reuse Candidates from the task

### 1. `common/src/db/query.rs::apply_filter`: **reuse directly (rule 1)**

- **What it does:** parses a single value or a comma-separated list from a query parameter and generates SQL equality or `IN (...)` conditions.
- **How it's used:** in `PackageService::list` (`modules/fundamental/src/package/service/mod.rs`), call `apply_filter(select, package_license::Column::<license column>, license)` after joining `package_license`. The service does not split on `,` or build `IN` clauses itself.
- **Export and dependency check:** `apply_filter` is a shared helper in the `common` crate, and the advisory module already uses it, so `common` is already a dependency of `modules/fundamental`. In Step 4 I would confirm with `find_symbol` that it is `pub`. If it isn't, rule 2 applies: make it `pub`, which adds no new dependency, and record that in the PR description.
- **Benefit:** single-value and multi-value requests share one code path, which satisfies AC1 and AC2 without new parsing code.

### 2. `modules/fundamental/src/advisory/endpoints/list.rs` (severity filter): **follow the pattern (structural reuse)**

- **What it gives:** the template for an optional filter on a list endpoint: an `Option<String>` field on the `Query` struct (serde `default` and any `IntoParams` or OpenAPI attribute), extraction in the handler, validation that returns an `AppError` 400, and passing the value to the service method.
- **How it's used:** `modules/fundamental/src/package/endpoints/list.rs` gets a `license: Option<String>` field and handler flow that copy the `severity` code (naming, attribute style, error type, `.context()`). `AdvisoryService::list`'s handling of `severity` is the model for the new `license` parameter on `PackageService::list`.
- **Why not share code with it:** the two filters target different columns and entities, so this is reuse of the pattern, not of a function. If the advisory endpoint has a reusable validation helper (for example a generic "comma-separated non-empty tokens" validator), I would import it instead of writing a new one (rule 1, or rule 2 if it's private within the same crate).

### 3. `entity/src/package_license.rs`: **reuse directly (rule 1)**

- **What it gives:** the SeaORM entity for the package-license join table, with its `Column` and `Relation` definitions.
- **How it's used:** join `package` to `package_license` through the entity relation (`Relation::Package` or the defined reverse relation) using SeaORM's `.join(JoinType::InnerJoin, ...)`, and pass `package_license::Column::<license>` to `apply_filter`. No raw SQL or hand-written join conditions.
- **Extra detail:** add `.distinct()` (or group by package id) so packages with several matching licenses aren't duplicated and pagination totals stay correct. The response remains `PaginatedResults<PackageSummary>`, so AC4 holds.

## Other reuse

| Item | Reuse |
|---|---|
| `common/src/error.rs::AppError` | Use its existing bad-request variant for invalid license values (AC5). No new error type |
| `common/src/model/paginated.rs::PaginatedResults<T>` | Keep it as the response type. No change |
| `modules/fundamental/src/package/model/summary.rs::PackageSummary` | Unchanged. It already has a `license` field, so the output shape stays the same |
| Existing pagination and sorting helpers in `common/src/db/query.rs` | Keep them as they are, applied after the filter |
| `tests/api/sbom.rs` and `tests/api/advisory.rs` setup | Reuse the test DB bootstrap, HTTP client helpers, and fixture or ingestion helpers for `tests/api/package_license_filter.rs`, without writing new harness code |

## New code (rule 3), only after searching for existing helpers

- **SPDX license value validation** (for the 400): before writing anything, run `search_for_pattern` for `spdx`, `license`, and validation helpers in `common/` and the advisory module, and check `Cargo.toml` for an `spdx` crate. Choices in order: an existing helper (import it); the `spdx` crate if it is already a dependency; otherwise a small documented private function in the package endpoint file (allowed SPDX characters `[A-Za-z0-9.+-]`, no empty segments). That last option is local because only this endpoint uses it. If Step 4 shows the advisory severity validator is the same generic shape, I would move it to `common/src/db/query.rs` and share it instead.

## Choices to record in the PR description

- Any visibility change, such as making `apply_filter` or an advisory validation helper `pub`.
- The location of the license validator and why it lives there.
- The `.distinct()` added to the joined query, which is a deviation from the advisory pattern justified by the many-to-many join.
