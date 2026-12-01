# TC-9006 — Planning Record and Repository Impact Map

Feature: **TC-9006 — Add vulnerability remediation tracking dashboard**
Skill: `sdlc-workflow/plan-feature` v0.14.1 (eval run; all Jira writes simulated as files)

---

## Step 0 — Project Configuration validation

| Section | Status |
|---|---|
| Repository Registry | Present |
| Jira Configuration (Project key TC, Cloud ID, Feature type ID 10142) | Present |
| Code Intelligence | Present (no Serena instances; fallback to Read/Glob/Grep on fixtures) |

Eval note: the target repositories (`trustify-backend`, `trustify-ui`) are supplied as structure fixtures
(`repo-backend.md`, `repo-frontend.md`). Repository analysis was performed against these fixtures.

## Step 1 — Feature extraction

| Field | Value |
|---|---|
| Key | TC-9006 |
| Summary | Add vulnerability remediation tracking dashboard |
| Priority | Major (set — will be propagated) |
| fixVersions | RHTPA 1.5.0 (non-empty — will be propagated) |
| Figma link | None in description, none passed as argument |
| Parent | None |
| Documentation signals | **New Content** — document the remediation dashboard and aggregation endpoints; users need a dashboard guide, API consumers need endpoint reference |

## Step 1.5 — Parent link

Feature has no existing parent. Non-interactive eval run: the parent-link prompt was treated as
"skip (Enter)". No `edit_issue` call made.

## Step 2 — Figma

No Figma URL available. Custom sub-component extraction, rendering-scope and display-text
analysis were skipped. Frontend tasks use standard PatternFly 5 components; the absence of
mockups is recorded as an assumption (see "Assumptions and open questions").

## Step 2.5 — Issue type discovery and hierarchy

```
Type-to-role mapping:
  Feature: Feature (ID: 10142, level: 2)
  Epic:    Epic    (ID: <discovered at runtime>, level: 1)
  Task:    Task    (ID: <discovered at runtime>, level: 0)
```

- Exactly one level-1 type exists, named `Epic` (hierarchyLevel 1) → Epic creation **enabled**.
- Subtask (`subtask: true`) and level -1 types ignored.

**Grouping strategy: `by-repository`.**
Per the eval task statement, the Hierarchy Configuration default for this run is `by-repository`
(a valid strategy), so no interactive prompt was shown. Note: the checked-in repository CLAUDE.md
currently lists `by-sub-feature`; the eval-specified `by-repository` value was used as instructed.

---

## Step 3 — Repository analysis summary

### trustify-backend (Rust / Axum / SeaORM)
- Domain module pattern `model/ + service/ + endpoints/` (e.g. `modules/fundamental/src/advisory/`).
- Route registration per module in `endpoints/mod.rs`; all modules mounted in `server/src/main.rs`.
- Data needed for aggregation already exists: `entity/src/advisory.rs`, `entity/src/sbom.rs`,
  `entity/src/sbom_advisory.rs` (SBOM↔advisory correlation), `AdvisorySummary` severity field in
  `modules/fundamental/src/advisory/model/summary.rs`.
- Reusable helpers: `common/src/db/query.rs` (filtering/pagination/sorting),
  `common/src/model/paginated.rs::PaginatedResults<T>`, `common/src/error.rs::AppError`,
  `tower-http` caching middleware in route builders.
- Tests: `tests/api/*.rs` integration tests against PostgreSQL.
- Docs: `README.md`, `CONVENTIONS.md`. No `docs/testing-readiness.md`.

### trustify-ui (React 18 / TS / PatternFly 5 / React Query)
- API layer: `src/api/client.ts`, `src/api/models.ts`, `src/api/rest.ts`; hooks in `src/hooks/`.
- Pages under `src/pages/<Page>/` with `components/`; routes in `src/routes.tsx`.
- Reusable: `src/components/SeverityBadge.tsx`, `FilterToolbar.tsx`, `EmptyStateCard.tsx`,
  `LoadingSpinner.tsx`, `src/utils/severityUtils.ts`, `src/utils/formatDate.ts`.
- Tests: Vitest + RTL, MSW (`tests/mocks/handlers.ts`, `tests/mocks/fixtures/`), Playwright (`tests/e2e/`).
- Docs: `README.md`, `CONVENTIONS.md`. No `docs/testing-readiness.md`.
- No auto-generated client covers the new remediation endpoints → manual REST calls; backend API
  contracts are recorded below and embedded in frontend tasks.

### Discovered / planned backend API contracts (new)
- `GET /api/v2/remediation/summary` → `RemediationSummary { total, by_status: { open, in_progress, resolved }, by_severity: [{ severity, open, in_progress, resolved }] }`
- `GET /api/v2/remediation/by-product?offset&limit` → `PaginatedResults<ProductRemediation { product, total, open, in_progress, resolved }>`
- `GET /api/v2/remediation/vulnerabilities?severity&product&status&sort&offset&limit` → `PaginatedResults<RemediationItem { advisory_id, identifier, title, severity, product, sbom_id, status }>`
- `GET /api/v2/remediation/trend?days=30` → `RemediationTrend { points: [{ date, open, in_progress, resolved }] }`

### Shared-artifact analysis
No shared artifact with multiple producers is in scope: the feature is read-only aggregation over
existing tables. The only writer of the underlying data (`sbom_advisory` correlation) is the
ingestor (`modules/ingestor/src/graph/advisory/mod.rs`, `modules/ingestor/src/graph/sbom/mod.rs`),
which is **not modified**. Consumers are the four new endpoints and the dashboard.

### Testing readiness / eval infrastructure
- No `docs/testing-readiness.md` in either repo → no testing tasks generated.
- No task modifies a skill `SKILL.md` → eval coverage propagation not applicable.

---

## Step 4 — Repository Impact Map

```
trustify-backend:
  changes:
    - Add a new `remediation` domain module (model/service/endpoints) under modules/fundamental
    - Add GET /api/v2/remediation/summary aggregating counts by severity × status from existing data
    - Add GET /api/v2/remediation/by-product returning paginated per-product total/open/in-progress/resolved counts
    - Add GET /api/v2/remediation/vulnerabilities returning a paginated, filterable (severity, product, status), sortable list of tracked vulnerabilities
    - Add GET /api/v2/remediation/trend returning daily status counts for the last N (default 30) days
    - Mount the remediation routes in the server
    - Add integration tests for all remediation endpoints
    - Document the remediation dashboard and endpoints (New Content)

trustify-ui:
  changes:
    - Add remediation API types, REST functions, React Query hooks and MSW mocks
    - Add the /remediation dashboard page with summary cards and a 30-day progress chart
    - Add a filterable, sortable outstanding-vulnerabilities table (severity, product, status) to the dashboard
```

### Excluded / deferred requirements
| Requirement | Reason |
|---|---|
| Export remediation report as CSV (non-MVP) | Deferred: marked **Is MVP? = No** in the Feature. No CSV format/column specification or target audience details beyond "management reporting". Not decomposed into tasks in this plan; can be planned as a follow-up once the MVP endpoints exist and the column set is specified. |

### Assumptions and open questions (surfaced, not blocking)
1. **Remediation status source.** The Feature requires Open / In Progress / Resolved statuses and
   forbids new tables. The fixture does not show a status column on `entity/src/sbom_advisory.rs`.
   Task 1 must confirm the status source on `sbom_advisory` (existing column, or derivation from
   existing fields); if no such data exists, the implementer must stop and raise it — a schema
   change would conflict with the "no new database tables" NFR and needs product input.
2. **Trend data source.** The 30-day trend must be computed from existing timestamps (e.g.
   correlation created/updated timestamps); no snapshot table may be added. Task 4 records this.
3. **Product dimension.** "Product" is assumed to be derived from SBOM metadata on `entity/src/sbom.rs`
   (product name/CPE). Task 2 must confirm the field.
4. **No Figma.** Dashboard layout uses standard PatternFly 5 components (Card, Gallery, Toolbar,
   Table, Chart). PatternFly charts dependency (`@patternfly/react-charts`) must be verified in
   `package.json`.

---

## Step 4.5 — Workflow mode

**Selected mode: `direct-to-main`**

| Indicator | Found? | Rationale |
|---|---|---|
| Coordinated schema migrations | No | NFR forbids new tables; no migration planned |
| Breaking API changes | No | All endpoints are new and additive; no existing contract changes |
| Cross-cutting refactors | No | New module; existing modules untouched apart from route mounting |
| Tightly coupled components (neither side works independently) | No | Backend endpoints are independently usable and shippable; the frontend depends on the backend, which is handled by task ordering (frontend tasks depend on backend tasks) rather than an atomic branch |

All tasks target `main`. No bookend tasks; no `workflow:feature-branch` label.

---

## Step 5 — Epics and tasks

### Epics (by-repository)

| Epic | Summary | Tasks |
|---|---|---|
| Epic A | `TC-9006: trustify-backend` | Task 1, 2, 3, 4, 8 |
| Epic B | `TC-9006: trustify-ui` | Task 5, 6, 7 |

Epic descriptions: `epic-1-trustify-backend.md`, `epic-2-trustify-ui.md`.

### Tasks

| # | File | Summary | Repo | Epic | Depends on |
|---|---|---|---|---|---|
| 1 | task-1-remediation-summary-endpoint.md | Add remediation module and GET /api/v2/remediation/summary | trustify-backend | A | — |
| 2 | task-2-remediation-by-product-endpoint.md | Add GET /api/v2/remediation/by-product | trustify-backend | A | 1 |
| 3 | task-3-remediation-vulnerabilities-endpoint.md | Add filterable GET /api/v2/remediation/vulnerabilities | trustify-backend | A | 1 |
| 4 | task-4-remediation-trend-endpoint.md | Add GET /api/v2/remediation/trend | trustify-backend | A | 1 |
| 5 | task-5-remediation-api-client.md | Add remediation API client, models, hooks and mocks | trustify-ui | B | 1, 2, 3, 4 |
| 6 | task-6-remediation-dashboard-page.md | Add /remediation dashboard page with summary cards and progress chart | trustify-ui | B | 5 |
| 7 | task-7-remediation-vulnerability-table.md | Add filterable vulnerability table to remediation dashboard | trustify-ui | B | 5, 6 |
| 8 | task-8-remediation-documentation.md | Document the remediation dashboard and endpoints | trustify-backend | A | 1–7 |

---

## Step 6 — Simulated Jira creation log

### Field propagation (`additional_fields`)

- Priority: Feature = **Major** → propagated.
- fixVersions: Feature = **RHTPA 1.5.0**, `fixVersion scope` = `both` → propagated.

Applied to every Epic and Task:

```json
{
  "labels": ["ai-generated-jira"],
  "priority": {"name": "Major"},
  "fixVersions": [{"name": "RHTPA 1.5.0"}]
}
```

### 6a.0 — Epics

| Order | Call | Placeholder key |
|---|---|---|
| 1 | `create_issue(projectKey="TC", issueTypeName="Epic", summary="TC-9006: trustify-backend", parent="TC-9006", additional_fields=<above>)` | EPIC-A |
| 2 | `create_issue(projectKey="TC", issueTypeName="Epic", summary="TC-9006: trustify-ui", parent="TC-9006", additional_fields=<above>)` | EPIC-B |

### 6a — Tasks (issue type `Task`, parent = Epic)

| Order | Summary | parent | Placeholder key | Digest comment file |
|---|---|---|---|---|
| 1 | Add remediation module and GET /api/v2/remediation/summary endpoint | EPIC-A | TASK-1 | task-1-digest.md |
| 2 | Add GET /api/v2/remediation/by-product endpoint | EPIC-A | TASK-2 | task-2-digest.md |
| 3 | Add filterable GET /api/v2/remediation/vulnerabilities endpoint | EPIC-A | TASK-3 | task-3-digest.md |
| 4 | Add GET /api/v2/remediation/trend endpoint | EPIC-A | TASK-4 | task-4-digest.md |
| 5 | Add remediation API client, models, hooks and MSW mocks | EPIC-B | TASK-5 | task-5-digest.md |
| 6 | Add /remediation dashboard page with summary cards and progress chart | EPIC-B | TASK-6 | task-6-digest.md |
| 7 | Add filterable vulnerability table to the remediation dashboard | EPIC-B | TASK-7 | task-7-digest.md |
| 8 | Document the remediation dashboard and aggregation endpoints | EPIC-A | TASK-8 | task-8-digest.md |

Each task gets `additional_fields` as above (labels + priority Major + fixVersions RHTPA 1.5.0) and
a standalone description digest comment immediately after creation (no footnote).

### 6b — Links

Incorporates (Feature → Epics, not tasks):
- TC-9006 incorporates EPIC-A
- TC-9006 incorporates EPIC-B

Depend links (`link_type="Depend"`, inward = dependent, outward = dependency):
- TASK-2 → TASK-1
- TASK-3 → TASK-1
- TASK-4 → TASK-1
- TASK-5 → TASK-1, TASK-2, TASK-3, TASK-4
- TASK-6 → TASK-5
- TASK-7 → TASK-5, TASK-6
- TASK-8 → TASK-1, TASK-2, TASK-3, TASK-4, TASK-5, TASK-6, TASK-7

### Jira comments on TC-9006 (written as files)
- `impact-map-comment.md` — impact map + workflow mode decision (Steps 4 and 4.5)
- `summary-comment.md` — plan summary (Step 6c)
