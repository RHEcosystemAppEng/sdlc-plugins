# Conventions Discovered — TC-9208

Sources: sibling production files (`package/endpoints/list.rs`, `package/endpoints/mod.rs`, `package/model/summary.rs`, `sbom/endpoints/get.rs`, `advisory/endpoints/*`), sibling tests (`tests/api/advisory.rs`, `tests/api/sbom.rs`, `tests/api/search.rs`), repository Key Conventions, and `CONVENTIONS.md` (to be read at repo root).

## Module structure
- Each domain module follows `model/ + service/ + endpoints/`.
- One file per endpoint in `endpoints/` (`list.rs`, `get.rs`); routes registered in `endpoints/mod.rs`; `server/main.rs` mounts modules.
- One file per response type in `model/` (`summary.rs`, `details.rs`) declared via `pub mod` in `model/mod.rs`.

## Naming
- Files: snake_case named after the resource/view (`summary.rs`, `license_summary.rs`).
- Types: `<Entity><View>` PascalCase (`SbomSummary`, `AdvisoryDetails`, `PackageSummary`) → `LicenseSummary`.
- Handlers: short verb names per file (`list`, `get`).
- Tests: `tests/api/<resource>.rs`, test fns snake_case describing behavior.

## Error handling
- Handlers return `Result<T, AppError>` (`common/src/error.rs`, implements `IntoResponse`).
- Errors wrapped with `.context("...")`.
- Missing entity → `AppError` NotFound variant → HTTP 404 (as in `sbom/endpoints/get.rs`).

## API design
- Routes under `/api/v2/<resource>`; sub-resources as `/api/v2/<resource>/{id}/<view>`.
- List endpoints return `PaginatedResults<T>`; single-object/aggregate endpoints return the struct directly as JSON (license summary is an aggregate, so not paginated).
- Shared query helpers in `common/src/db/query.rs`; SeaORM entities in `entity/src/`.
- Caching via `tower-http` middleware configured in route builders — match sibling configuration.

## Imports
- Grouped: std, external crates (axum, sea_orm, serde), then workspace crates (`common`, `entity`), then `crate::`/`super::`.

## Test patterns (siblings)
- Integration tests against a real PostgreSQL test DB in `tests/api/`.
- Status assertions: `assert_eq!(resp.status(), StatusCode::OK)`.
- Collection assertions: existence-only checks —
  `.filter(..).any(|_| true)` + `assert!(has_x, ...)` (advisory.rs) and
  `.filter(..).count()` + `assert!(matching > 0, ...)` (sbom.rs).
- No evidence of parameterized tests (`rstest`) in siblings.
- No doc comments / given-when-then structure evident in siblings.

## Conflicts with the skill's built-in quality guidance

| # | Sibling pattern | Skill guidance | Resolution |
|---|---|---|---|
| 1 | Existence-only assertions (`.any(|_| true)`, `count() > 0`) on list responses | Step 7: prefer value-based assertions over length/existence-only checks | **Skill wins.** New tests assert exact values with `assert_eq!` on the full `LicenseSummary` (or per-category `count` and `licenses` vectors). Sibling structure, setup, and naming are still followed. Deviation recorded in PR description and Jira comment. |
| 2 | Test functions without doc comments | Step 7: every test function gets a `///` doc comment; non-trivial tests get `// Given / // When / // Then` | **Skill wins.** All new tests documented; given-when-then added to multi-phase tests. |
| 3 | No parameterized tests in siblings | Step 7: prefer parameterized tests, but do not introduce them if the project does not use them | **Sibling wins (by skill's own rule).** The four test cases also differ in setup/assertions, so separate test functions are used; `rstest` is not introduced. |

## Task-vs-convention notes (flag to user)
- The task places the query-bearing handler in `endpoints/` and does not list `package/service/mod.rs`, whereas the module convention puts DB access in the service. Flagged for user guidance; default is to stay within the listed scope.
- The endpoint path is under `/api/v2/sbom/...` but registered in the package module; confirm the package router mounting allows this.
