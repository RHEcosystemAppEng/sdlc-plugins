# Repository Impact Map — TC-9003: SBOM comparison view

> Posted as a comment on TC-9003 (Step 4) with the workflow-mode decision appended (Step 4.5).

## Inputs and pre-flight decisions

| Step | Result |
|---|---|
| Step 0 – Project Configuration | Present in CLAUDE.md: Repository Registry, Jira Configuration (project TC, Cloud ID, Feature type 10142), Code Intelligence. Proceeded. Note: the registry lists only `sdlc-plugins`; per the eval inputs, the target repositories are `trustify-backend` (repo-backend.md) and `trustify-ui` (repo-frontend.md). Neither has a Serena instance, so analysis used the provided repository structure (Glob/Grep/Read fallback). |
| Step 1 – Feature | TC-9003 "SBOM comparison view"; priority **Critical**; fixVersions **[RHTPA 1.5.0]**; Figma link present. |
| Step 1 – Documentation signals | "Documentation Considerations" present — Doc impact: **New Content** (endpoint reference + comparison UI guide). |
| Step 1.5 – Parent link | Feature has no parent. Interactive prompt not possible in this run → **skipped** (optional step). |
| Step 2 – Figma | Design context from figma-context.md (SBOMCompare / Comparison View): header toolbar (2 Select, Compare, Export), 6 ExpandableSections, EmptyState, Skeleton loading. |
| Step 2.5 – Issue types | Jira not reachable in this run, so issue types could not be discovered dynamically (constraint 1.62 forbids hardcoding). **Decision:** no level-1 (Epic) type confirmed → graceful degradation to **Feature → Task** hierarchy; Epic creation skipped (CLAUDE.md `Default epic grouping strategy: by-sub-feature` is therefore not applied; if a level-1 type is discovered on a live run, group as: "TC-9003: Comparison API" = Tasks 2–3; "TC-9003: Comparison UI" = Tasks 4–8; "TC-9003: Documentation" = Task 9). Task type assumed "Task". |
| Step 3 – CONVENTIONS.md | Present at both repo roots. Conventions used are those summarised under "Key Conventions" in each repo structure. |
| Step 3 – Testing readiness | No `docs/testing-readiness.md` in either repository → no testing tasks generated. |
| Step 3 – Shared-artifact analysis | Not applicable: the feature reads existing SBOM/package/advisory data and computes the diff on-the-fly; it adds no shared artifact with multiple producers. |
| Step 3 – Eval infrastructure | Not applicable: no task modifies a skill `SKILL.md`. |

## Discovered backend API contracts

- `GET /api/v2/sbom` — existing; returns `PaginatedResults<SbomSummary>` = `{ items: SbomSummary[], total: number }` (`modules/fundamental/src/sbom/endpoints/list.rs`, `common/src/model/paginated.rs`). Consumed by existing `fetchSboms()` / `useSboms`.
- `GET /api/v2/sbom/{id}` — existing; returns `SbomDetails` (`modules/fundamental/src/sbom/endpoints/get.rs`, `model/details.rs`).
- `GET /api/v2/sbom/compare?left={id1}&right={id2}` — **does not exist**; to be created (Tasks 2–3). Contract agreed with Figma:
  `{ added_packages[{name,version,license,advisory_count}], removed_packages[...same], version_changes[{name,left_version,right_version,direction}], new_vulnerabilities[{advisory_id,severity,title,affected_package}], resolved_vulnerabilities[{advisory_id,severity,title,previously_affected_package}], license_changes[{name,left_license,right_license}] }`; 400 missing param, 404 unknown SBOM.

## Impact map

```
trustify-backend:
  changes:
    - Add SbomComparison diff model (six categories) under modules/fundamental/src/sbom/model/
    - Add SbomService::compare computing the diff on-the-fly from sbom_package, package, package_license, sbom_advisory, advisory (no new tables/migrations, constant query count, p95 < 1s @ 2000 packages)
    - Add GET /api/v2/sbom/compare?left&right endpoint, registered in sbom endpoints/mod.rs, fail-closed 400/404
    - Add integration tests in tests/api/sbom.rs
    - Document the comparison endpoint and comparison workflow (New Content)

trustify-ui:
  changes:
    - Add SbomComparison TS types, compareSboms() REST function, useSbomComparison hook, MSW handler + fixture
    - Add /sbom/compare page (lazy route) with left/right SBOM Select typeahead, Compare button, URL-encoded left/right state, empty/loading/error states
    - Render six collapsible diff sections with coloured count badges, sortable tables, critical-row highlight, virtualization > 100 rows
    - Add two-SBOM row selection and "Compare selected" action on the SBOM list page
    - Add Export JSON/CSV dropdown (non-MVP)
```

## Requirement coverage

| Requirement | MVP | Covered by |
|---|---|---|
| `GET /api/v2/sbom/compare` structured diff | Yes | Tasks 2, 3 (consumed by 4) |
| Frontend comparison page `/sbom/compare` with collapsible sections | Yes | Tasks 5, 6 |
| URL-shareable comparison | Yes | Task 5 |
| Export diff as JSON or CSV | No | Task 8 (planned because Figma includes the Export dropdown; can be deferred) |
| Highlight packages with new critical vulnerabilities | Yes | Task 6 |
| NFR: p95 < 1s @ 2000 packages | — | Tasks 2, 3 |
| NFR: virtualized lists > 100 changed packages | — | Task 6 |
| NFR: no new DB tables | — | Task 2 |
| UC-1 entry point (select two SBOMs on list page) | — | Task 7 |
| Documentation (New Content) | — | Task 9 |

## Excluded requirements

- **Add comparison endpoint to the API latency Grafana dashboard** (Customer Information/Supportability) — excluded: no repository containing Grafana dashboard definitions is in the Repository Registry or the provided inputs. Task 3 adds a tracing span so the endpoint is instrumentable; the dashboard panel needs a target repo.
- **Monitor for timeouts on large SBOM comparisons (>2000 packages)** — excluded for the same reason (no monitoring/alerting configuration repository available). Provide the monitoring repo to plan this.
- **Enforce that both SBOMs belong to the same product/project** (Customer Considerations) — excluded / open question: no product/project relationship was identified in the provided backend structure (`entity/src/sbom.rs` contents not available), and the feature does not specify whether to block, warn, or allow. Needs a product decision and confirmation of the data model.
- **Pagination or filtering for very large diffs (>1000 package changes)** (Customer Considerations, phrased as "may require") — partially covered by virtualization (Task 6); server-side pagination of the diff is not planned because the Figma design specifies "no pagination" and the response shape has no paging fields. Revisit if the p95 target cannot be met.

## Workflow mode decision (Step 4.5)

**Mode: `feature-branch`**

Atomicity indicators found:
- **Tightly coupled feature components (indicator 4):** the new UI page (Tasks 4–8) calls `GET /api/v2/sbom/compare`, which does not exist yet (Tasks 2–3). Merging the frontend to `main` alone would ship a page that calls a missing endpoint; neither side delivers user value alone.
- No coordinated schema migrations (no new tables), no breaking change to existing APIs, no cross-cutting refactor.

Interdependent tasks: Task 3 (endpoint) ↔ Tasks 4, 5, 6, 7, 8 (UI consuming it); Task 2 → Task 3.

Consequences:
- Intermediate tasks (2–9) target branch `TC-9003`; bookends (1, 10) target `main`.
- Bookend tasks are generated in `trustify-ui` (majority repository: 5 of 8 intermediate tasks).
- Bookend idempotency guard: TC-9003 has no linked issues → no existing bookends → bookends generated.
- The `workflow:feature-branch` label is added to TC-9003 in Step 6a (existing label `ai-generated-jira` preserved).

**Multi-repo feature-branch note:** the bookend rules allow a single repository per bookend, but Tasks 2, 3 and 9 target `TC-9003` in `trustify-backend`. The `TC-9003` branch must also be created in `trustify-backend` before Task 2 starts, and merged to backend `main` before/with Task 10's frontend merge. Flagged for the engineer; no additional bookend tasks were generated to stay within the skill's bookend rules.

## Field propagation (additional_fields for every created issue)

```json
{
  "labels": ["ai-generated-jira"],
  "priority": {"name": "Critical"},
  "fixVersions": [{"name": "RHTPA 1.5.0"}]
}
```

- priority: Feature priority "Critical" (not "Undefined") → **propagated**.
- fixVersions: Feature has [RHTPA 1.5.0] and CLAUDE.md `fixVersion scope: both` → **propagated**.
- parent: omitted (no Epic level; Feature → Task hierarchy).

## Planned tasks

| # | Repository | Target Branch | Summary | Depends on |
|---|---|---|---|---|
| 1 | trustify-ui | main | Create feature branch TC-9003 from main (bookend: create-branch) | — |
| 2 | trustify-backend | TC-9003 | Add SBOM comparison diff model and SbomService::compare | 1 |
| 3 | trustify-backend | TC-9003 | Add GET /api/v2/sbom/compare endpoint with integration tests | 1, 2 |
| 4 | trustify-ui | TC-9003 | Add SBOM comparison API types, compareSboms() and useSbomComparison hook | 1, 3 |
| 5 | trustify-ui | TC-9003 | Add SBOM comparison page shell, toolbar selectors and URL-shareable state | 1, 4 |
| 6 | trustify-ui | TC-9003 | Render SBOM diff sections (tables, count badges, critical highlight, virtualization) | 1, 5 |
| 7 | trustify-ui | TC-9003 | Add two-SBOM selection and "Compare selected" action to SbomListPage | 1, 5 |
| 8 | trustify-ui | TC-9003 | Add Export JSON/CSV dropdown to SBOM comparison page (non-MVP) | 1, 6 |
| 9 | trustify-backend | TC-9003 | Document SBOM comparison endpoint and comparison workflow | 3, 6, 7, 8 |
| 10 | trustify-ui | main | Merge feature branch TC-9003 to main (bookend: merge-branch) | 2–9 |

---

This comment was AI-generated by [sdlc-workflow/plan-feature](https://github.com/RHEcosystemAppEng/sdlc-plugins) v0.14.1.
