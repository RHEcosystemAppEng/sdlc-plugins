# Epics to create (Step 6a.0) — strategy: by-sub-feature

All Epics: issue type Epic (level 1, assumed; see impact-map.md Step 2.5), `parent` = TC-9005.

`additional_fields`:
```json
{"labels": ["ai-generated-jira"], "priority": {"name": "High"}, "fixVersions": [{"name": "RHTPA 2.0.0"}]}
```

## Epic 1 — TC-9005: Schema migration and entity model
Replaces the advisory_status lookup table with the advisory_status_enum column through a reversible, single-transaction migration, and updates the SeaORM advisory entity to use an AdvisoryStatus active enum. Tasks: Task 2 (migration), Task 3 (entity).

## Epic 2 — TC-9005: Query and ingestion migration
Moves all advisory consumers and producers to the new advisory.status column. The advisory service, endpoints, and search drop the lookup join while keeping the API response shape. The ingestion pipeline writes enum values directly and rejects unknown statuses. Tasks: Task 4 (queries), Task 5 (ingestion).

## Epic 3 — TC-9005: Delivery coordination and documentation
Feature-branch lifecycle and documentation: create the TC-9005 feature branch, update the internal architecture docs, and merge the feature branch to main as one atomic change. Tasks: Task 1 (create-branch bookend), Task 6 (docs), Task 7 (merge-branch bookend).
