# Conventions Discovered (Step 4 – Convention Conformance Analysis)

Source: sibling analysis of trustify-backend (from repo-backend.md). In a live run these
would come from `mcp__serena_backend__get_symbols_overview` / `find_symbol` on the
siblings listed below. CONVENTIONS.md exists at the repo root (`./CONVENTIONS.md` per
the Repository Registry Path `./`). It would be read with
`mcp__serena_backend__search_for_pattern` / `list_dir` and its CI-check commands
(e.g. `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, `cargo test`)
recorded for Step 9 check 14. Its contents are not in the fixture, so the CI commands
below are placeholders until the file is read.

## Siblings analyzed

| Role | Siblings |
|---|---|
| Endpoint handlers | `modules/fundamental/src/advisory/endpoints/get.rs`, `advisory/endpoints/list.rs`, `sbom/endpoints/get.rs` |
| Route registration | `modules/fundamental/src/advisory/endpoints/mod.rs`, `sbom/endpoints/mod.rs`, `package/endpoints/mod.rs` |
| Service | `modules/fundamental/src/advisory/service/advisory.rs` (`fetch`, `list`, `search`), `sbom/service/sbom.rs` (`fetch`, `list`, `ingest`) |
| Model | `modules/fundamental/src/advisory/model/summary.rs`, `advisory/model/details.rs`, `sbom/model/summary.rs` |
| Integration tests | `tests/api/advisory.rs`, `tests/api/sbom.rs`, `tests/api/search.rs` |

## Module structure
- Each domain module follows `model/ + service/ + endpoints/`.
- One file per model struct in `model/`, registered with `pub mod <name>;` in `model/mod.rs`.
- One file per endpoint handler in `endpoints/` (`get.rs`, `list.rs`), routes registered in `endpoints/mod.rs`.
- `server/src/main.rs` mounts module routers; no per-endpoint changes needed there.

## Naming
- Files: snake_case named after the struct/handler (`summary.rs` -> `AdvisorySummary`, `get.rs` -> GET handler).
- Structs: PascalCase, suffixed by role (`AdvisorySummary`, `AdvisoryDetails`, `SbomSummary`).
- Service methods: short verb/noun (`fetch`, `list`, `search`); new method `severity_summary` fits.
- Services: `<Domain>Service` (`AdvisoryService`, `SbomService`).
- Test files: `tests/api/<area>.rs`; test functions snake_case describing behavior.

## Service API design / parameter propagation
- Methods take `&self`, domain args, and `tx: &Transactional<'_>` as the last parameter.
- Return `Result<T, Error>` and are `async`.
- Lookup methods return `Option<T>` for "not found" (`fetch`), letting the endpoint map `None` to 404.
- Shared query helpers live in `common/src/db/query.rs` (filtering, pagination, sorting); reuse rather than hand-roll.

## Endpoint pattern (from `advisory/endpoints/get.rs`)
- Extract path params via `Path<Id>`; inject service via Axum state/extension.
- Call service with `Transactional::None` (or the existing tx pattern), then return JSON.
- Handler signature returns `Result<impl IntoResponse, AppError>` / `Result<Json<T>, AppError>`.
- Not-found mapped to `AppError::NotFound` -> 404 (consistent with `sbom/endpoints/get.rs`).

## Route registration
- `Router::new().route("/path", get(handler))` chained in `endpoints/mod.rs`.
- Caching configured in route builders via `tower-http` middleware where siblings do so.

## Error handling
- All handlers return `Result<T, AppError>` (`common/src/error.rs`, implements `IntoResponse`).
- Errors wrapped with `.context("...")` describing the failed operation.
- No `unwrap()` / `expect()` in handlers or services.

## Response types
- Single-object endpoints return the struct directly as JSON (serde `Serialize`).
- List endpoints return `PaginatedResults<T>` (`common/src/model/paginated.rs`) - not applicable here (summary is a single object).
- Model structs derive `Serialize, Deserialize, Debug, Clone, PartialEq` (+ `utoipa::ToSchema` where siblings expose OpenAPI).

## Import organization
- `crate::` imports for module-local items, then workspace crates (`trustify_common`, `trustify_entity`), then external crates (`axum`, `sea_orm`, `serde`).

## Test patterns
- Integration tests in `tests/api/` hit a real PostgreSQL test DB.
- Status assertions: `assert_eq!(resp.status(), StatusCode::OK)`.
- Error cases covered (404 for unknown IDs) with `assert_eq!(resp.status(), StatusCode::NOT_FOUND)`.
- Setup: seed data via test context/ingest helpers, then call endpoint via test client.
- Siblings do not show parameterized tests (`rstest`) - the four new tests have different setup/assertions anyway, so individual tests are used.

## Skill-over-sibling rules applied (recorded conflicts)
- **Value-based assertions**: deserialize the body and `assert_eq!` against a full expected `SeveritySummary`, not just status or field counts, even if siblings only check status.
- **Doc comments on every test**: `///` line on each test function plus `// Given / // When / // Then` sections, even if sibling tests lack them.
- **Doc comments on new symbols**: `SeveritySummary`, its fields, `severity_summary` service method and the handler all get `///` docs.

## Verification commands (Step 9 check 14)
- To be extracted from `CONVENTIONS.md` "CI checks" section. Expected (to confirm): `cargo fmt --check`, `cargo clippy --all-targets --all-features -- -D warnings`, `cargo test`.
- Code generation: if CONVENTIONS.md lists an OpenAPI spec generation command (e.g. `cargo xtask openapi`), run it and stage the regenerated spec.
- Check 15: resolve crates via `cargo metadata --no-deps --format-version 1` and run `cargo test -p <crate>` for the fundamental module crate and the tests crate.
