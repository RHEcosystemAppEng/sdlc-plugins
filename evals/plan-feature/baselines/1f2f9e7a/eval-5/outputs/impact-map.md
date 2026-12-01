# TC-9005 — Repository Impact Map and Planning Record

**Feature:** TC-9005 — Drop status table and migrate to enum column
**Priority:** High
**Fix Versions:** RHTPA 2.0.0
**Existing labels:** ai-generated-jira

---

## Planning decisions (eval run: no external services, no user prompts)

| Step | Decision |
|---|---|
| Step 0 — Project Configuration | CLAUDE.md has Repository Registry, Jira Configuration (Project key TC, Cloud ID, Feature type 10142), and Code Intelligence. Validation passed. The target repository `trustify-backend` is not in the registry (the registry lists only `sdlc-plugins`), so the eval fixture `repo-backend.md` was used as the repository source. |
| Step 0.5 — Jira access | No Jira access (eval). Every Jira write is written to a file in this directory. |
| Step 1 — Fetch issue | Read from `feature-feature-branch.md`. Priority = `High` (set, propagated). fixVersions = `[RHTPA 2.0.0]` (non-empty, propagated). |
| Step 1 — Documentation signals | Documentation Considerations present. Doc impact = **Updates to existing content** ("Minor — update internal architecture docs to reflect schema change"). No external API doc changes. Reference: SeaORM enum mapping docs. A documentation task (Task 6) is generated. |
| Step 1.5 — Parent link | Feature has no parent. Prompt skipped (non-interactive eval), so the Feature is not linked to an Outcome. |
| Step 2 — Figma | No Figma URL in the arguments or the description. Skipped (backend-only feature). |
| Step 2.5 — Issue types | No Jira access to call `get_project_issue_types`. **Assumed** the TC project has the standard Jira Cloud hierarchy: Feature (ID 10142, level 2), Epic (level 1), Task (level 0). Assumption basis: CLAUDE.md contains `## Hierarchy Configuration`, which the setup skill writes only when Epic grouping is relevant. If the real project has no level-1 type, skip the Epics and link the Feature to the Tasks directly (graceful degradation). |
| Step 2.5 — Hierarchy Configuration | `Default epic grouping strategy: by-sub-feature` (from CLAUDE.md). The suggested groupings would normally go to the user for approval. In this eval they are accepted as documented below. |
| Step 3 — Code intelligence | No Serena instance. Analysis is based on the fixture repository structure (`repo-backend.md`). |
| Step 3 — CONVENTIONS.md | `CONVENTIONS.md` exists at the repo root, but its body is not in the fixture. The "Key Conventions" section of `repo-backend.md` is treated as its contents: §Module pattern, §Error handling, §Endpoint registration, §Response types, §Query helpers, §Testing, §Caching. All are Rust (`.rs`) scoped. Each was applied only where a task's Files to Modify/Create match. |
| Step 3 — Documentation files | `README.md` and `CONVENTIONS.md`. No `docs/` architecture file or OpenAPI spec was found. |
| Step 3 — Testing readiness template | `docs/testing-readiness.md` is not present in trustify-backend, so no testing tasks were generated. |
| Step 3 — Eval infrastructure | Not applicable. No task modifies a skill `SKILL.md`. |
| Step 3 — Backend API discovery for a frontend | Not applicable (no frontend repository is involved). |

---

## Repository Impact Map

```
trustify-backend:
  changes:
    - Add a reversible, single-transaction migration (m0002_advisory_status_enum) that creates the advisory_status_enum type (New, Analyzing, Fixed, Rejected), adds advisory.status, backfills it from the status_id join, makes it NOT NULL, drops advisory.status_id and its FK, and drops the advisory_status table
    - Register the new migration in migration/src/lib.rs
    - Add the AdvisoryStatus SeaORM ActiveEnum to entity/src/advisory.rs, replace status_id with status, and remove the advisory_status relation and entity module (entity/src/lib.rs)
    - Remove the advisory_status join from AdvisoryService (list/fetch/search) and filter directly on advisory.status
    - Populate AdvisorySummary / AdvisoryDetails status from the enum column, keeping the string API shape unchanged
    - Parse the status filter on GET /api/v2/advisory into the enum, rejecting unknown values with 400 (fail-closed)
    - Remove the advisory status join from SearchService advisory results
    - Make advisory ingestion write AdvisoryStatus directly (no lookup-table insert), failing closed on unknown or missing status
    - Update the advisory and search integration-test fixtures and add tests for the status filter, response shape, and migration up/down/rollback
    - Update internal architecture docs (README.md / CONVENTIONS.md or the team's architecture doc) for the schema change
```

### Producer and consumer trace for `advisory.status` (shared data-model artifact)

| Role | Path | Covered by |
|---|---|---|
| Producer (schema + backfill) | `migration/src/m0002_advisory_status_enum/mod.rs` (new), `migration/src/lib.rs` | Task 2 |
| Producer (ingestion, primary) | `modules/ingestor/src/graph/advisory/mod.rs`, `modules/ingestor/src/service/mod.rs` | Task 5 |
| Producer (possible, to verify) | `modules/ingestor/src/graph/sbom/mod.rs`, if SBOM ingestion creates or correlates advisories with a status | Task 5 (grep-driven call-site check; added to scope if a match is found) |
| Type definition | `entity/src/advisory.rs`, `entity/src/lib.rs` | Task 3 |
| Consumer | `modules/fundamental/src/advisory/service/advisory.rs`, `model/summary.rs`, `model/details.rs`, `endpoints/list.rs`, `endpoints/get.rs` | Task 4 |
| Consumer | `modules/search/src/service/mod.rs` | Task 4 |
| Consumer (possible, to verify) | `modules/fundamental/src/sbom/service/sbom.rs`, if SBOM details embed advisory status through `sbom_advisory` | Task 4 (grep-driven call-site check) |
| Tests | `tests/api/advisory.rs`, `tests/api/search.rs`, migration tests, ingestor tests | Tasks 2, 4, 5 |

There are no fallback, recovery, or manual write paths to `advisory.status` in the repository structure beyond ingestion and migration.

### Discrepancies and open questions

1. **`entity/advisory_status.rs` not found.** The Feature asks to remove `entity/advisory_status.rs`, but the analyzed entity crate (`entity/src/`) has no such file. Task 3 tells the implementer to locate the lookup-entity definition (standalone file or inline in `entity/src/advisory.rs`), delete it, and report what was found. It is not listed in Files to Modify because the path could not be verified.
2. **Zero downtime vs. atomic all-at-once delivery.** The NFRs require zero downtime and also require that all changes land together. During a rolling deploy, old application instances still join `advisory_status` after the migration has dropped it, so they fail until they are replaced. A fully zero-downtime rollout would need an expand/contract sequence across two releases (add the column and dual-write first, drop later), and that contradicts "drop in the same change". **Needs stakeholder decision.** The plan follows the explicit requirement (single migration, single merge) and treats "zero downtime" as "the migration itself takes no long exclusive locks". Deploy sequencing (migrate and roll all instances together) is an operational concern.

### Excluded requirements

| Requirement | Reason it cannot be planned as a task | Missing input |
|---|---|---|
| Goal: "Remove the `advisory_status` table **and its migration history**" | The table drop is planned (Task 2). Deleting or rewriting the history in `m0001_initial` would break databases that have already applied it, and SeaORM tracks applied migrations by name. | A decision on whether migration squashing/rebaselining is wanted, and the rebaseline strategy for existing deployments |
| NFR: "Migration must be tested against a production-sized dataset before deployment" | The repository has no performance or large-dataset test infrastructure, and no dataset is specified. | Access to, or a spec for, a production-sized dataset and the environment to run it in (operational task, outside the repository) |
| Goal: "Reduce advisory list endpoint p95 latency by ~40ms" | The join removal that causes the improvement is planned (Task 4). Measuring p95 needs benchmark or monitoring infrastructure that does not exist in the repository. | Benchmark harness or production metrics baseline to verify against |

---

## Workflow Mode Decision (Step 4.5)

**Selected mode: `feature-branch`**

Atomicity indicators found:

1. **Coordinated schema migration** — Task 2 drops `advisory.status_id` and `advisory_status`. Every read path (Task 4) and the ingestion path (Task 5) depend on those objects today, and on `advisory.status` after the change.
2. **Cross-cutting refactor (shared type change)** — Task 3 removes `advisory::Column::StatusId` and `advisory_status::Entity`, which are used by the fundamental, search, and ingestor modules. Merged alone, it would leave `main` failing to compile.
3. The Feature states it explicitly: "All changes must land together: merging the migration without the code changes would break all advisory queries … and merging the code changes without the migration would reference a column that does not exist."

Interdependent tasks: Task 2 (migration) ↔ Task 3 (entity) ↔ Task 4 (queries) ↔ Task 5 (ingestion).

Effects:
- The `workflow:feature-branch` label is appended to TC-9005 (resulting labels: `ai-generated-jira`, `workflow:feature-branch`) in Step 6a.
- Intermediate tasks (2–6) target the `TC-9005` branch. Bookends (1, 7) target `main`.
- Bookend idempotency guard: TC-9005 has no linked issues ("Linked Issues: None"), so no existing bookends were found and both are generated.

---

## Epic grouping (by-sub-feature)

| Epic | Summary | Tasks |
|---|---|---|
| Epic 1 | TC-9005: Schema migration and entity model | Task 2, Task 3 |
| Epic 2 | TC-9005: Query and ingestion migration | Task 4, Task 5 |
| Epic 3 | TC-9005: Delivery coordination and documentation | Task 1 (create-branch bookend), Task 6 (docs), Task 7 (merge-branch bookend) |

---

## Tasks

| # | Summary | Repository | Target Branch | Epic | Depends on |
|---|---|---|---|---|---|
| 1 | Create feature branch TC-9005 from main | trustify-backend | main | Epic 3 | — |
| 2 | TC-9005: Migration — replace advisory.status_id / advisory_status table with advisory_status_enum column | trustify-backend | TC-9005 | Epic 1 | 1 |
| 3 | TC-9005: Entity — map advisory.status to a SeaORM ActiveEnum and remove the advisory_status entity | trustify-backend | TC-9005 | Epic 1 | 1, 2 |
| 4 | TC-9005: Queries — remove advisory_status join from advisory service, endpoints, and search | trustify-backend | TC-9005 | Epic 2 | 1, 3 |
| 5 | TC-9005: Ingestion — write advisory status as an enum value directly, without inserting into the lookup table | trustify-backend | TC-9005 | Epic 2 | 1, 3 |
| 6 | TC-9005: Docs — update internal architecture docs for the advisory.status enum column | trustify-backend | TC-9005 | Epic 3 | 2, 3, 4, 5 |
| 7 | Merge feature branch TC-9005 to main | trustify-backend | main | Epic 3 | 2, 3, 4, 5, 6 |

Requirement coverage:

| Feature requirement | Task |
|---|---|
| Create enum type `advisory_status_enum` (reversible) | 2 |
| Add + backfill `status` column | 2 |
| Drop `status_id` FK column | 2 |
| Drop `advisory_status` table | 2 |
| Update all advisory queries (service + endpoints) | 4 |
| Update SeaORM entities | 3 |
| Update ingestion pipeline | 5 |
| NFR atomic migration | 2 (single-transaction + rollback tests) |
| Docs: internal architecture update | 6 |

---

## `additional_fields` for created issues

Inheritance rules applied:
- `priority`: the Feature priority is `High` (not "Undefined"), so it is **propagated**.
- `fixVersions`: the Feature has `[RHTPA 2.0.0]` and `fixVersion scope: both`, so it is **propagated**.
- The Feature already has priority and fixVersion, so the "Prompt for priority/fixVersion" settings do not trigger a prompt.

Epics (6a.0), issue type Epic, `parent` = TC-9005:
```json
{
  "labels": ["ai-generated-jira"],
  "priority": {"name": "High"},
  "fixVersions": [{"name": "RHTPA 2.0.0"}]
}
```

Tasks (6a), issue type Task, `parent` = the assigned Epic key:
```json
{
  "labels": ["ai-generated-jira"],
  "priority": {"name": "High"},
  "fixVersions": [{"name": "RHTPA 2.0.0"}]
}
```

Feature TC-9005 edit (after all tasks are created):
```json
{"labels": ["ai-generated-jira", "workflow:feature-branch"]}
```

See `task-creation-log.md` for the per-issue creation sequence and links.
