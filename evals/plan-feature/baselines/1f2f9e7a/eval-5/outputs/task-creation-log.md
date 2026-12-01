# TC-9005 — Task creation log (Step 6, simulated; no Jira calls made)

Jira keys below are placeholders (`<EPIC-n>`, `<TASK-n>`) because no issues were created.

## 6a.0 — Epics

| Order | Summary | Issue type | parent | additional_fields |
|---|---|---|---|---|
| E1 | TC-9005: Schema migration and entity model | Epic | TC-9005 | labels `[ai-generated-jira]`, priority `High`, fixVersions `[RHTPA 2.0.0]` |
| E2 | TC-9005: Query and ingestion migration | Epic | TC-9005 | same |
| E3 | TC-9005: Delivery coordination and documentation | Epic | TC-9005 | same |

## 6a — Tasks

Each task is followed immediately by its description digest comment (`task-N-digest.md`).

| Order | File | Summary | Issue type | parent | additional_fields | Digest comment |
|---|---|---|---|---|---|---|
| 1 | task-1-create-feature-branch.md | Create feature branch TC-9005 from main | Task | `<EPIC-3>` | labels `[ai-generated-jira]`, priority `{"name":"High"}`, fixVersions `[{"name":"RHTPA 2.0.0"}]` | task-1-digest.md |
| 2 | task-2-advisory-status-enum-migration.md | TC-9005: Migration — replace advisory.status_id / advisory_status table with advisory_status_enum column | Task | `<EPIC-1>` | same | task-2-digest.md |
| 3 | task-3-entity-advisory-status-enum.md | TC-9005: Entity — map advisory.status to a SeaORM ActiveEnum and remove the advisory_status entity | Task | `<EPIC-1>` | same | task-3-digest.md |
| 4 | task-4-advisory-queries-status-column.md | TC-9005: Queries — remove advisory_status join from advisory service, endpoints, and search | Task | `<EPIC-2>` | same | task-4-digest.md |
| 5 | task-5-ingestion-enum-status.md | TC-9005: Ingestion — write advisory status as an enum value directly, without inserting into the lookup table | Task | `<EPIC-2>` | same | task-5-digest.md |
| 6 | task-6-architecture-docs.md | TC-9005: Docs — update internal architecture docs for the advisory.status enum column | Task | `<EPIC-3>` | same | task-6-digest.md |
| 7 | task-7-merge-feature-branch.md | Merge feature branch TC-9005 to main | Task | `<EPIC-3>` | same | task-7-digest.md |

Feature label update (after all tasks exist):
`jira.edit_issue(TC-9005, fields={"labels": ["ai-generated-jira", "workflow:feature-branch"]})`. The existing label is preserved.

## 6b — Issue links

Incorporates (Epics are available, so the Feature links to each Epic, not to individual Tasks):
- TC-9005 incorporates `<EPIC-1>`
- TC-9005 incorporates `<EPIC-2>`
- TC-9005 incorporates `<EPIC-3>`

Depend (inward = dependent task, outward = dependency):
- Task 2 → Task 1
- Task 3 → Task 1, Task 2
- Task 4 → Task 1, Task 3
- Task 5 → Task 1, Task 3
- Task 6 → Task 2, Task 3, Task 4, Task 5
- Task 7 → Task 2, Task 3, Task 4, Task 5, Task 6

## 6c — Summary comment
See `summary-comment.md`.
