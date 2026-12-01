# Task Creation Log — TC-9003 (simulated; no Jira calls were made)

## 6a.0 – Epics
Skipped — no level-1 issue type confirmed (Jira issue-type discovery unavailable offline) → Feature → Task hierarchy.

## 6a – Tasks (jira.create_issue, projectKey=TC, issueType=Task)

All tasks use:

```json
additional_fields: {
  "labels": ["ai-generated-jira"],
  "priority": {"name": "Critical"},
  "fixVersions": [{"name": "RHTPA 1.5.0"}]
}
```
`parent`: omitted.

| # | Placeholder key | Summary | Repository | Target Branch | Description file | Digest comment |
|---|---|---|---|---|---|---|
| 1 | TC-NEW-1 | Create feature branch TC-9003 from main | trustify-ui | main | task-1-create-feature-branch.md | task-1-digest.md |
| 2 | TC-NEW-2 | TC-9003: Add SBOM comparison diff model and SbomService::compare | trustify-backend | TC-9003 | task-2-backend-sbom-diff-model-service.md | task-2-digest.md |
| 3 | TC-NEW-3 | TC-9003: Add GET /api/v2/sbom/compare endpoint with integration tests | trustify-backend | TC-9003 | task-3-backend-compare-endpoint.md | task-3-digest.md |
| 4 | TC-NEW-4 | TC-9003: Add SBOM comparison API types, compareSboms() and useSbomComparison hook | trustify-ui | TC-9003 | task-4-frontend-compare-api-client-hook.md | task-4-digest.md |
| 5 | TC-NEW-5 | TC-9003: Add SBOM comparison page shell, toolbar selectors and URL-shareable state | trustify-ui | TC-9003 | task-5-frontend-compare-page-shell.md | task-5-digest.md |
| 6 | TC-NEW-6 | TC-9003: Render SBOM diff sections (tables, count badges, critical highlight, virtualization) | trustify-ui | TC-9003 | task-6-frontend-diff-sections.md | task-6-digest.md |
| 7 | TC-NEW-7 | TC-9003: Add two-SBOM selection and "Compare selected" action to SbomListPage | trustify-ui | TC-9003 | task-7-frontend-sbom-list-compare-selection.md | task-7-digest.md |
| 8 | TC-NEW-8 | TC-9003: Add Export JSON/CSV dropdown to SBOM comparison page | trustify-ui | TC-9003 | task-8-frontend-export-diff.md | task-8-digest.md |
| 9 | TC-NEW-9 | TC-9003: Document SBOM comparison endpoint and comparison workflow | trustify-backend | TC-9003 | task-9-documentation.md | task-9-digest.md |
| 10 | TC-NEW-10 | Merge feature branch TC-9003 to main | trustify-ui | main | task-10-merge-feature-branch.md | task-10-digest.md |

Digest note: on a live run the description is re-fetched from Jira after creation and hashed with `scripts/sha256-digest.py`. Offline, the digest was computed with the same script over each task markdown file (including its metadata header), so the values are illustrative and will differ from the Jira-persisted description.

Feature label update: `jira.edit_issue(TC-9003, fields={"labels": ["ai-generated-jira", "workflow:feature-branch"]})`.

## 6b – Links

Incorporates (Feature → Task, no Epics): TC-9003 → TC-NEW-1 … TC-NEW-10 (10 links).

Depend (inward = dependent, outward = dependency):

| Dependent | Depends on |
|---|---|
| 2 | 1 |
| 3 | 1, 2 |
| 4 | 1, 3 |
| 5 | 1, 4 |
| 6 | 1, 5 |
| 7 | 1, 5 |
| 8 | 1, 6 |
| 9 | 3, 6, 7, 8 |
| 10 | 2, 3, 4, 5, 6, 7, 8, 9 |
