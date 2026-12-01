# Task 5 — Write advisory status enum directly in the advisory ingestion pipeline

**Summary:** TC-9005: Ingestion — write advisory status as an enum value directly, without inserting into the lookup table
**Issue type:** Task
**Parent (Epic):** Epic 2 — TC-9005: Query and ingestion migration
**Labels:** ai-generated-jira
**Priority:** High (inherited from TC-9005)
**Fix Versions:** RHTPA 2.0.0 (inherited from TC-9005; fixVersion scope = both)

---

## Repository
trustify-backend

## Target Branch
TC-9005

## Description
Today the advisory ingestion pipeline writes to the `advisory_status` lookup table first (insert or find the status row) and then sets `advisory.status_id`. After Task 2 drops that table, the pipeline has to map the feed's status string to `entity::advisory::AdvisoryStatus` and insert the advisory row with `status` set directly. This covers UC-2 (Advisory ingestion) and delivers the TC-9005 requirement "Update advisory ingestion pipeline to write enum values directly".

## Files to Modify
- `modules/ingestor/src/graph/advisory/mod.rs` — advisory ingestion (parse, store, correlate):
  - remove the `advisory_status` lookup insert/find step
  - parse the feed status string into `AdvisoryStatus`
  - set `advisory::ActiveModel.status` directly on insert/update
- `modules/ingestor/src/service/mod.rs` — `IngestorService`: update or remove any status-lookup caching, pre-seeding, or `advisory_status` references used by the advisory path, so that a parse error surfaces as an ingestion failure

## Implementation Notes
- **Mapping:** use `AdvisoryStatus::from_str` (Task 3) as the single mapping from feed strings to enum values. If feeds use a different casing or synonym (for example `"fixed"` or `"analysing"`), add the normalization in one place next to the parse call and document each accepted alias. Do not duplicate the label table.
- **Fail-closed on unknown status:** the old lookup-table insert would silently create a new status row for an unexpected value. The new path must **not** silently coerce an unknown or missing status to `New` or skip the field. An unmappable status must make ingestion of that advisory fail with an `AppError` / ingestion error that names the advisory ID and the offending value. It must not be stored, and it must not be reported as a successful ingest. The guard belongs in `modules/ingestor/src/graph/advisory/mod.rs` at the point where the parsed advisory is converted into `advisory::ActiveModel`.
- **Call-site enumeration:** run `grep -rn "advisory_status\|status_id\|StatusId" modules/ingestor/` and update every match. If the SBOM ingestion path (`modules/ingestor/src/graph/sbom/mod.rs`) creates or links advisories with a status (for example through `sbom_advisory` correlation), it is also a producer of `advisory.status`. Add it to this task's changes and tests, and record it in the PR description.
- **Re-ingestion / update semantics:** when an already-ingested advisory is re-ingested with a changed status, the existing row's `status` must be updated in place. The advisory ID stays stable and no duplicate row is created. Preserve the current upsert behaviour of the pipeline.
- Per CONVENTIONS.md §Error handling: wrap the status parse failure with `.context()` and propagate it as `AppError`, never `unwrap()`. Applies: task modifies `modules/ingestor/src/graph/advisory/mod.rs` matching the convention's Rust (`.rs`) source file scope.
- Constraints (docs/constraints.md):
  - §1.4/§5.1: scope.
  - §2.1–2.3: commit rules.
  - §3.3: `gh pr create --base TC-9005`.
  - §5.4: reuse `AdvisoryStatus` parsing, no duplicated mapping.
  - §5.6: trace feed → parse → `ActiveModel` → DB → API.
  - §5.8: parity with SBOM ingestion error handling.

## Reuse Candidates
- `entity/src/advisory.rs::AdvisoryStatus` (from Task 3) — `FromStr`/`Display`. The single source of truth for status labels.
- `modules/ingestor/src/graph/sbom/mod.rs` — sibling ingestion path. Follow its error-propagation and store patterns.
- `common/src/error.rs::AppError` — error type for unmappable status values

## Acceptance Criteria
- [ ] Advisory ingestion inserts advisory rows with `status` set to the parsed `AdvisoryStatus` and performs no insert/select against `advisory_status`
- [ ] Each of the four feed status values (`New`, `Analyzing`, `Fixed`, `Rejected`) ingests and is stored as the matching enum value
- [ ] A feed advisory with an unknown or missing status fails ingestion with an error identifying the advisory and value. It is not stored, not defaulted to `New`, and not reported as success
- [ ] Re-ingesting an existing advisory with a changed status updates `status` in place, with the same advisory ID and no duplicate row
- [ ] No reference to `advisory_status` or `status_id` remains under `modules/ingestor/`

## Test Requirements
- [ ] Ingestion test: ingest a fixture advisory for each of the four statuses, then assert the stored `advisory.status` value and that `GET /api/v2/advisory/{id}` returns the matching status string
- [ ] Fail-closed test: ingest an advisory whose status is `"Closed"` (unknown) and one with no status. Assert that ingestion returns an error, no advisory row is created, and the result is not counted as a successful ingest
- [ ] Update-semantics test: ingest an advisory as `Analyzing`, re-ingest the same advisory as `Fixed`, and assert a single row with an unchanged ID and `status = Fixed`

## Verification Commands
- `cargo test -p ingestor` — ingestion tests pass
- `grep -rn "advisory_status\|status_id" modules/ingestor/` — no matches

## Dependencies
- Depends on: Task 1 — Create feature branch TC-9005 from main
- Depends on: Task 3 — Entity (`AdvisoryStatus` enum and `advisory::Model.status`)
