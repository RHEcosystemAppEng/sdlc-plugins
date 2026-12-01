# TC-9001 — Repository Impact Map and Planning Log

**Feature**: TC-9001 — Add advisory severity aggregation endpoint
**Skill**: sdlc-workflow/plan-feature (eval run, offline — no Jira/Figma/Serena calls; outputs written to files)

---

## Step 0 — Project Configuration validation

| Section | Status |
|---|---|
| Repository Registry | Present (eval target repository `trustify-backend` taken from `repo-backend.md`) |
| Jira Configuration | Present — Project key `TC`, Cloud ID `2b9e35e3-6bd3-4cec-b838-f4249ee02432`, Feature issue type ID `10142` |
| Code Intelligence | Present — no Serena instances configured; fallback to Glob/Grep/Read over the provided repository structure |

Result: validation passed.

## Step 1 — Feature extraction

- **Title**: Add advisory severity aggregation endpoint
- **Priority**: Major (set — will be propagated)
- **fixVersions**: `RHTPA 1.5.0` (non-empty — will be propagated)
- **Links**: none (no Figma link)
- **Documentation signals**: Doc impact type = **Updates** — "add endpoint to REST API reference"; user purpose: API consumers need endpoint path, parameters, response shape; reference material: existing SBOM advisory endpoint docs.

## Step 1.5 — Parent link

Feature has no parent. Eval is non-interactive: decision = **skip** (step is optional).

## Step 2 — Figma

No Figma URL provided as argument or in the description. Step skipped (backend-only feature).

## Step 2.5 — Issue type discovery

`jira.get_project_issue_types` cannot be called in this offline eval. Documented decision: no level-1 (Epic) type could be discovered, so the skill uses its fallback.

> "No Epic-level type found in project — tasks will be created directly under the Feature."

```
Type-to-role mapping:
  Feature: Feature (ID: 10142, level: 2)   # from CLAUDE.md Jira Configuration
  Epic:    (none discovered)
  Task:    Task (level: 0)
```

The CLAUDE.md `## Hierarchy Configuration` sets `Default epic grouping strategy: by-sub-feature`. That setting is recorded but **not applied**, because Epic creation needs a discovered level-1 type. If a level-1 type does exist when this runs live, the by-sub-feature grouping would be:
- `TC-9001: Severity summary API` — Tasks 1, 2, 3, 4
- `TC-9001: Validation and documentation` — Tasks 5, 6, 7

## Step 3 — Repository analysis (trustify-backend)

Analysis source: `repo-backend.md` (directory tree plus Key Conventions). No Serena instance, so Glob/Read-style analysis was done over the provided structure.

### Relevant modules and symbols
- `entity/src/sbom_advisory.rs` — SBOM–Advisory join table. This is the data source for the aggregation, so no new tables are needed (NFR).
- `entity/src/advisory.rs`, `entity/src/sbom.rs` — Advisory and SBOM entities.
- `modules/fundamental/src/advisory/model/summary.rs` — `AdvisorySummary` (has the `severity` field). This is the severity source and its type should be reused.
- `modules/fundamental/src/sbom/service/sbom.rs` — `SbomService` (fetch, list, ingest). The new aggregation query goes here.
- `modules/fundamental/src/sbom/endpoints/mod.rs` — route registration for `/api/v2/sbom`. The new route and cache layer go here.
- `modules/fundamental/src/sbom/endpoints/get.rs` — `GET /api/v2/sbom/{id}`. This is the pattern for 404-on-missing-SBOM.
- `modules/fundamental/src/sbom/model/` — `summary.rs`, `details.rs`. The new response model goes here.
- `common/src/error.rs` — `AppError` (implements `IntoResponse`). Use it for the 404.
- `common/src/db/query.rs` — shared query builder helpers. Reuse for filtering.
- `modules/ingestor/src/graph/advisory/mod.rs` — advisory ingestion: "parse, store, correlate". This writes `sbom_advisory` links.
- `modules/ingestor/src/graph/sbom/mod.rs` — SBOM ingestion: "parse, store, link packages". This may also create `sbom_advisory` links when an SBOM is ingested after advisories exist.
- `server/src/main.rs` — mounts module routes. No change is expected because the sbom module routes are already mounted.
- `tests/api/sbom.rs`, `tests/api/advisory.rs` — integration test locations (real PostgreSQL; `assert_eq!(resp.status(), StatusCode::OK)` pattern).

### Discrepancy found
The Feature says the frontend currently calls `GET /api/v2/sbom/{id}/advisories`, but `modules/fundamental/src/sbom/endpoints/` contains only `list.rs` and `get.rs`. That endpoint (or the query behind it) may live in `get.rs`, `advisory/endpoints/list.rs` (filtered by SBOM), or `advisory/service/advisory.rs`. Task 1 tells the implementer to locate it and reuse its SBOM→advisory join query rather than duplicating it.

### CONVENTIONS.md lookup
`CONVENTIONS.md` exists at the repository root. Its content is represented by the fixture's "Key Conventions" section. The convention sections used are: Framework, Module pattern, Error handling, Endpoint registration, Response types, Query helpers, Testing, Caching. All of them are Rust/`.rs`-scoped (Axum/SeaORM backend code and `tests/api/*.rs`).

### Documentation files discovered
- `README.md` (root)
- `CONVENTIONS.md`
- `docs/testing-readiness.md`
- No dedicated REST API reference file appears in the tree. The documentation task leaves it to the implementer to find the target doc.

### Testing readiness template
`docs/testing-readiness.md` was found. Parsed categories:
1. **Smoke Tests** — 3 criteria
2. **Performance Benchmarks** — 3 criteria

So two testing tasks are generated (Tasks 6 and 7).

### Eval infrastructure
Not applicable. No task modifies a `plugins/<plugin>/skills/<skill>/SKILL.md`.

### Shared-artifact producer/consumer analysis
**Artifact: cached advisory-summary response** (keyed by SBOM ID, 5-minute TTL). It is derived from `sbom_advisory` joined with `advisory.severity`.

| Role | Path | Coverage |
|---|---|---|
| Producer (cache populate) | `modules/fundamental/src/sbom/endpoints/mod.rs` (cache layer on the new route) / `SbomService` aggregation in `modules/fundamental/src/sbom/service/sbom.rs` | Task 1, Task 2; tests in `tests/api/sbom.rs` |
| Writer of underlying data (primary) | `modules/ingestor/src/graph/advisory/mod.rs` — advisory correlate step inserts `sbom_advisory` rows | Task 4 (invalidate on link); test in `tests/api/advisory.rs` |
| Writer of underlying data (secondary) | `modules/ingestor/src/graph/sbom/mod.rs` — SBOM (re-)ingestion may correlate with existing advisories | Task 4 (verify, then invalidate if it writes `sbom_advisory`); test in `tests/api/sbom.rs` |
| Writer (on-demand) | `modules/ingestor/src/service/mod.rs` — `IngestorService` entry point used by upload/API ingestion | Task 4 (invalidation hook lives in the shared graph layer, so all entry points pass through it) |
| Consumer | `GET /api/v2/sbom/{id}/advisory-summary` handler | Task 2 |

Unresolved: whether advisory **updates** that change severity (re-ingesting an existing advisory) should invalidate. Task 4 covers this by invalidating whenever an advisory linked to an SBOM is upserted. No path is excluded by scope, so there is no scope conflict.

---

## Step 4 — Repository Impact Map

```
trustify-backend:
  changes:
    - Add an AdvisorySeveritySummary response model (critical, high, medium, low, total)
    - Add a SbomService method that aggregates unique advisory counts by severity for an SBOM using the existing sbom_advisory join table, returning not-found when the SBOM does not exist
    - Add GET /api/v2/sbom/{id}/advisory-summary endpoint, registered in the sbom endpoints module, returning 404 for unknown SBOMs
    - Cache the advisory-summary response for 5 minutes using the existing tower-http caching middleware
    - Invalidate cached advisory summaries when the advisory ingestion pipeline links new advisories to an SBOM (and on any other sbom_advisory write path)
    - (Non-MVP) Support optional ?threshold=<severity> query parameter on the advisory-summary endpoint
    - Update REST API reference documentation with the new endpoint
    - Validate the feature via smoke tests and performance benchmarks per docs/testing-readiness.md
```

### Excluded requirements

| Requirement | Missing input |
|---|---|
| "Add the new endpoint to the API latency Grafana dashboard" (Customer Information/Supportability) | No target repository for Grafana dashboards / observability config in the Repository Registry. Provide the dashboard-config repository to plan this. |
| "Alert if p95 exceeds 500ms" (Customer Information/Supportability) | No target repository for alerting rules (Prometheus/Alertmanager) in the Repository Registry. Provide the monitoring-config repository to plan this. |
| Frontend dashboard widget change (UC-1: "Widget renders severity breakdown bar chart"; Goal "Eliminate client-side counting logic from the dashboard") | No frontend repository in the registry and no Figma design. Only the backend endpoint is in scope. A follow-up frontend feature/task is needed. |

### Open questions (decisions documented, so planning was not blocked)
1. **Advisories with no or unknown severity**: decided that `total` = number of unique advisories linked to the SBOM. An advisory with no severity, or a severity outside the four levels, counts toward `total` but not toward any bucket. Task 1 records this.
2. **Threshold semantics** (non-MVP): the requirement says "filter counts above a severity" and UC-2 says "only critical count is returned". Decided that `threshold=<level>` returns only buckets at or above that level, with `total` equal to their sum. An invalid value returns 400. Task 3 records this.

---

## Step 4.5 — Workflow mode

**Selected mode: `direct-to-main`**

| Atomicity indicator | Found? | Rationale |
|---|---|---|
| Coordinated schema migrations | No | NFR forbids new tables, so no migration is needed |
| Breaking API changes | No | Purely additive new endpoint; existing endpoints are unchanged |
| Cross-cutting refactors | No | No renames or shared type changes |
| Tightly coupled feature components | No | Each task builds on the previous one and leaves `main` working. Task 1 adds an unused service method, Task 2 exposes it, Task 4 adds invalidation. |

Note: if Task 2 merges before Task 4, cached summaries can be up to 5 minutes stale after ingestion. This is bounded by the TTL and does not break `main`, so it is not an atomicity constraint.

Target Branch for all tasks: `main`. No bookend tasks.

---

## Step 5/6 — Task creation log

| # | File | Summary | Depends on |
|---|---|---|---|
| 1 | task-1-severity-aggregation-service.md | Add advisory severity aggregation model and SbomService method | — |
| 2 | task-2-advisory-summary-endpoint.md | Add GET /api/v2/sbom/{id}/advisory-summary endpoint with 5-minute cache | Task 1 |
| 3 | task-3-threshold-query-param.md | Support optional threshold query parameter on advisory-summary (non-MVP) | Task 2 |
| 4 | task-4-cache-invalidation-on-ingestion.md | Invalidate cached advisory summaries on advisory–SBOM link changes | Task 2 |
| 5 | task-5-docs-rest-api-reference.md | Document advisory-summary endpoint in REST API reference | Tasks 1–4 |
| 6 | task-6-smoke-tests.md | Smoke tests for advisory severity aggregation | Tasks 1–4 |
| 7 | task-7-performance-benchmarks.md | Performance benchmarks for advisory severity aggregation | Tasks 1–4 |

### additional_fields applied to every created task

```json
{
  "labels": ["ai-generated-jira"],
  "priority": {"name": "Major"},
  "fixVersions": [{"name": "RHTPA 1.5.0"}]
}
```

- `priority`: Feature priority is `Major` (not "Undefined"), so it is propagated.
- `fixVersions`: Feature has `RHTPA 1.5.0` and `fixVersion scope: both`, so it is propagated.
- `parent`: omitted, because no Epic type was discovered (Feature → Task fallback).
- Issue type: Task. Project: `TC`.

### Issue links (6b)
- Incorporates: TC-9001 → each of Tasks 1–7 (no Epics)
- Depend links:
  - Task 2 → Task 1
  - Task 3 → Task 2
  - Task 4 → Task 2
  - Task 5 → Tasks 1, 2, 3, 4
  - Task 6 → Tasks 1, 2, 3, 4
  - Task 7 → Tasks 1, 2, 3, 4

### Feature issue label
Not changed. `workflow:feature-branch` is not applied because the mode is direct-to-main.

### Digest comments
One digest comment per task: `task-N-digest.md`. In this offline run the digest is computed with `scripts/sha256-digest.py` over the local task markdown, because there is no Jira re-fetch. A live run must hash the description re-fetched from Jira.
