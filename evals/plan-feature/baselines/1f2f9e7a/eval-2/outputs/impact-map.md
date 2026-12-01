# Repository Impact Map — TC-9002: Improve search experience

(This content is the impact map comment that would be posted on TC-9002 via `jira.add_comment`.)

## Planning context

| Item | Value |
|---|---|
| Feature | TC-9002 — Improve search experience |
| Priority | Normal (set — propagated to all created issues) |
| Fix Versions | RHTPA 1.6.0 (set; `fixVersion scope: both` — propagated to all created issues) |
| Figma | None provided and none linked — no UI design input |
| Documentation Considerations | Section absent — no documentation task generated |
| Testing readiness template | `docs/testing-readiness.md` not present in trustify-backend — no testing tasks generated |
| Target repositories analyzed | trustify-backend (from `repo-backend.md`; no Serena instance — structure read from the fixture) |
| Parent link (Step 1.5) | Skipped (non-interactive eval run; Feature has no parent set) |

## Ambiguity assessment (important — read before approving)

The Feature description is **underspecified**. None of the requirements has measurable acceptance criteria, and the NFRs ("Should be fast enough", "Don't break existing functionality") are not testable as written. Specifically:

- "Search should be faster" — no current latency, no target latency, no slow query examples, no dataset size.
- "Results should be more relevant" — no example queries, no definition of relevance, no expected ordering.
- "Add filters" — "some kind of filtering capability"; no filter fields specified.
- "Better UI" — "make it look nicer"; no design, no frontend repository in scope.

Because this run cannot ask the user, the plan below **proceeds with explicitly labelled assumptions** grounded in the existing code structure, so that the work is concrete and small. Each task's Description states its assumption and references the Open Question that would invalidate it. **These tasks should not be started until the Open Questions are answered by the Feature owner**; if answers differ from the assumptions, the affected task must be re-scoped.

### Open Questions (clarification required from Feature owner)

1. **Q1 — Where is search slow?** Which endpoint/screen, which queries, and how slow today (p50/p95)? Is the slowness in the backend `GET /api/v2/search` or in the UI? (Task 1 assumes DB query cost in `SearchService`.)
2. **Q2 — What is "fast enough"?** Provide a numeric latency target and the dataset size it must hold for. (Task 4 provisionally uses p95 < 500 ms on the test dataset.)
3. **Q3 — What does "irrelevant results" mean?** Please provide 2–3 example queries with the results users got and the results they expected. (Task 2 assumes "best matches are not ranked first".) Other possible meanings — wrong entity types, no fuzzy/typo tolerance, stale data — would need different work.
4. **Q4 — Which filters?** Which fields must be filterable, and for which entity types? (Task 3 assumes entity type, advisory severity, package license, because those fields already exist on `AdvisorySummary` / `PackageSummary`.)
5. **Q5 — "Better UI"** — Please provide Figma mockups and identify the frontend repository; it must be added to the Repository Registry before it can be planned.
6. **Q6 — Which entities does "search" cover?** Is it only the unified `GET /api/v2/search` endpoint, or also the per-entity list endpoints (`/api/v2/sbom`, `/api/v2/advisory`, `/api/v2/package`) and `AdvisoryService` search?

## Impact map

```
trustify-backend:
  changes:
    - Add a migration creating GIN full-text expression indexes for the columns searched by SearchService (SBOM, advisory, package)    [Task 1 — "faster", assumption Q1]
    - Order GET /api/v2/search results by full-text relevance score and expose a score field per result item                          [Task 2 — "more relevant", assumption Q3]
    - Add optional type / severity / license filter query parameters to GET /api/v2/search, rejecting invalid values with 400          [Task 3 — "add filters", assumption Q4]
    - Apply the standard tower-http caching configuration to the search route and add a search latency regression test               [Task 4 — "faster" + NFR "fast enough", assumption Q2]
    - Preserve existing search behavior when no new parameters are supplied (covered by regression tests in Tasks 2–4)                 [NFR "don't break existing functionality"]
```

Files touched (all real paths from `repo-backend.md`):

| File | Tasks |
|---|---|
| `migration/src/lib.rs` | 1 |
| `migration/src/m0002_search_indexes/mod.rs` (new) | 1 |
| `modules/search/src/service/mod.rs` | 2, 3 |
| `modules/search/src/endpoints/mod.rs` | 2, 3, 4 |
| `tests/api/search.rs` | 2, 3, 4 |
| `README.md` (doc update) | 2, 3 |

Not changed: `server/src/main.rs` (route mounting unchanged), entity structs (indexes only, no new columns), `modules/fundamental/*` (read for reference/reuse only).

## Excluded requirements

| Requirement | MVP? | Reason excluded / missing input |
|---|---|---|
| Better UI ("Make it look nicer") | No | **No design mockups** (no Figma link on the Feature or in arguments) and **no frontend repository** in the Repository Registry / provided inputs. The requirement also has no concrete specification of what should change. Provide Figma designs and register the frontend repository, then re-run plan-feature for this requirement. |
| Concrete performance target (NFR "Should be fast enough") | — | Not excluded from planning, but **not specified**: Task 4 uses a provisional 500 ms p95 budget that must be confirmed (Q2). The criterion is not considered satisfied until a real target is agreed. |

## Workflow mode decision (Step 4.5)

**Selected mode: `direct-to-main`**

Atomicity indicators evaluated:

1. Coordinated schema migrations — **not present.** Task 1 adds only expression indexes; no column is added and no other task's code depends on the schema change. Tasks 2–4 are functionally correct with or without the indexes.
2. Breaking API changes — **not present.** All API changes to `GET /api/v2/search` are additive (new optional query parameters, new `score` field); existing clients are unaffected.
3. Cross-cutting refactors — **not present.** No renames, module reorganizations, or shared type changes.
4. Tightly coupled frontend/backend components — **not present.** Only the backend is in scope; the UI requirement is excluded.

No atomicity indicator found → each task's PR leaves `main` working → `direct-to-main`. All tasks target `main`; no bookend tasks; the `workflow:feature-branch` label is **not** applied to TC-9002. Task dependencies are for sequencing (shared files) only.

## Issue type discovery and hierarchy (Steps 2.5 / 5)

- Jira issue type discovery (`jira.get_project_issue_types`) could not be performed in this offline eval run.
- Decision: proceed with the **graceful-degradation Feature → Task hierarchy** (no Epic creation), which the skill mandates when no level-1 type is confirmed. Tasks are linked to TC-9002 with "Incorporates" links.
- Note: CLAUDE.md `## Hierarchy Configuration` sets `Default epic grouping strategy: by-sub-feature`. If the project does expose a level-1 Epic type, the suggested by-sub-feature grouping would be:
  - `TC-9002: Search performance` — Task 1, Task 4
  - `TC-9002: Search relevance` — Task 2
  - `TC-9002: Search filtering` — Task 3

## Task creation log (Step 6 — what would be sent to Jira)

Project: TC. Issue type: Task. No `parent` field (no Epics).

`additional_fields` applied to **every** created task:

```json
{
  "labels": ["ai-generated-jira"],
  "priority": {"name": "Normal"},
  "fixVersions": [{"name": "RHTPA 1.6.0"}]
}
```

- `priority`: Feature priority is "Normal" (not "Undefined") → propagated.
- `fixVersions`: Feature has `RHTPA 1.6.0` and `fixVersion scope` is `both` → propagated.

| # | Summary | File | Placeholder key | Depends on |
|---|---|---|---|---|
| 1 | TC-9002: Add GIN full-text indexes for SBOM, advisory, and package search | `task-1-search-fulltext-indexes.md` | TASK-1 | — |
| 2 | TC-9002: Order /api/v2/search results by full-text relevance score | `task-2-search-relevance-ranking.md` | TASK-2 | Task 1 |
| 3 | TC-9002: Add entity-type, severity, and license filters to /api/v2/search | `task-3-search-filters.md` | TASK-3 | Task 2 |
| 4 | TC-9002: Cache /api/v2/search responses and add latency regression test | `task-4-search-latency-tests-and-caching.md` | TASK-4 | Task 1, Task 3 |

After each creation, a description digest comment is posted on the task (`task-N-digest.md`).

Links (Step 6b):

- Incorporates: TC-9002 → TASK-1, TASK-2, TASK-3, TASK-4
- Depend: TASK-2 → TASK-1; TASK-3 → TASK-2; TASK-4 → TASK-1; TASK-4 → TASK-3

Feature summary comment (Step 6c): `summary-comment.md`.

---
This comment was AI-generated by [sdlc-workflow/plan-feature](https://github.com/RHEcosystemAppEng/sdlc-plugins) v0.14.1.
