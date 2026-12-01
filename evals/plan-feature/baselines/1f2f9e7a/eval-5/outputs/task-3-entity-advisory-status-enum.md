# Task 3 — Update SeaORM advisory entity to use AdvisoryStatus enum and remove advisory_status entity

**Summary:** TC-9005: Entity — map advisory.status to a SeaORM ActiveEnum and remove the advisory_status entity
**Issue type:** Task
**Parent (Epic):** Epic 1 — TC-9005: Schema migration and entity model
**Labels:** ai-generated-jira
**Priority:** High (inherited from TC-9005)
**Fix Versions:** RHTPA 2.0.0 (inherited from TC-9005; fixVersion scope = both)

---

## Repository
trustify-backend

## Target Branch
TC-9005

## Description
Update the SeaORM entity definitions to match the schema produced by Task 2:

- Add an `AdvisoryStatus` enum (`DeriveActiveEnum`) mapped to the PostgreSQL enum type `advisory_status_enum`. Its variants are `New`, `Analyzing`, `Fixed`, `Rejected`.
- Replace the `status_id` field on the advisory `Model` with `status: AdvisoryStatus`.
- Remove the `Relation` / `Related` impls between `advisory` and `advisory_status`.
- Remove the `advisory_status` entity module.

This delivers the TC-9005 requirement "Update SeaORM entity definitions to reflect the new schema (`entity/advisory.rs` and remove `entity/advisory_status.rs`)". Every downstream query (Task 4) and the ingestion pipeline (Task 5) build on this type.

## Files to Modify
- `entity/src/advisory.rs` — add the `AdvisoryStatus` `DeriveActiveEnum` (`db_type = "Enum"`, `enum_name = "advisory_status_enum"`), replace `status_id` with `status: AdvisoryStatus` on `Model`, and remove the `advisory_status` relation variant and its `Related<advisory_status::Entity>` impl
- `entity/src/lib.rs` — remove the `pub mod advisory_status;` declaration (and any prelude re-export)

## Implementation Notes
- **Path discrepancy:** the Feature names `entity/advisory.rs` and `entity/advisory_status.rs`. In the analyzed repository the entity crate lives at `entity/src/`, and `entity/src/advisory_status.rs` is **not present** in the repository structure (only `sbom.rs`, `advisory.rs`, `sbom_advisory.rs`, `package.rs`, `sbom_package.rs`, `package_license.rs`). Before editing:
  - Check whether the lookup entity is defined somewhere else, for example inline in `entity/src/advisory.rs` or as a module under another name. Search for `advisory_status` and `status_id` across `entity/src/`.
  - If a standalone `entity/src/advisory_status.rs` does exist, delete it and remove its `mod` line from `entity/src/lib.rs`.
  - If the definition is inline in `entity/src/advisory.rs`, remove it there.
  - Record what you found in the PR description.
- **Enum mapping:** use `#[derive(Debug, Clone, PartialEq, Eq, EnumIter, DeriveActiveEnum, Serialize, Deserialize)]` with `#[sea_orm(rs_type = "String", db_type = "Enum", enum_name = "advisory_status_enum")]`. Each variant gets `#[sea_orm(string_value = "New")]` (and likewise for `Analyzing`, `Fixed`, `Rejected`). The string values must match the labels created by Task 2 exactly. See the SeaORM enum mapping documentation, which the Feature lists as reference material.
- **Keep the API string shape:** also implement `Display` / `as_str()` (or `FromStr`) on `AdvisoryStatus` that return exactly `"New"`, `"Analyzing"`, `"Fixed"`, `"Rejected"`. Task 4 uses this so that `AdvisorySummary` / `AdvisoryDetails` keep serializing `status` as the same string. Task 5 uses `FromStr` to parse feed values, and it must return an error for unknown strings.
- Follow the existing entity style in `entity/src/sbom.rs` and `entity/src/sbom_advisory.rs` (derive set, `Relation` enum, `ActiveModelBehavior`).
- **Cross-cutting change:** removing `advisory_status::Entity` and `advisory::Column::StatusId` breaks every consumer. Task 4 lists the known call sites (advisory service, endpoints, search service, tests). Task 5 covers the ingestor. This task only changes the entity crate. It is expected that `cargo build` for the workspace fails until Tasks 4 and 5 land on the TC-9005 branch, which is exactly why this feature uses feature-branch mode. `cargo build -p entity` must still succeed on its own.
- Per CONVENTIONS.md §Error handling: return errors from fallible conversions such as `FromStr for AdvisoryStatus` instead of panicking, so callers can wrap them with `.context()`. Applies: task modifies `entity/src/advisory.rs` matching the convention's Rust (`.rs`) source file scope.
- Constraints (docs/constraints.md):
  - §1.4/§5.1: keep changes to the listed files, plus the conditional `advisory_status.rs` deletion described above.
  - §2.1–2.3: commit format, Jira footer, and `Assisted-by:` trailer.
  - §3.3: `gh pr create --base TC-9005`.
  - §5.2: inspect before modifying.
  - §5.7: the `ActiveEnum` trait implementation must be complete.

## Reuse Candidates
- `entity/src/sbom.rs` — reference SeaORM entity layout (derives, Relation enum, ActiveModelBehavior)
- `entity/src/sbom_advisory.rs` — reference for how advisory relations are declared, in case relations need adjusting

## Acceptance Criteria
- [ ] `entity::advisory::AdvisoryStatus` exists with variants `New`, `Analyzing`, `Fixed`, `Rejected`, mapped to `advisory_status_enum` with matching string values
- [ ] `entity::advisory::Model` has `status: AdvisoryStatus` and no `status_id` field
- [ ] No `advisory_status` entity module, `Relation` variant, or `Related` impl remains in `entity/src/`
- [ ] `AdvisoryStatus` string conversion round-trips for all four values (`"Fixed"` ↔ `AdvisoryStatus::Fixed`), and parsing an unknown string returns an error (no silent default)
- [ ] `cargo build -p entity` succeeds

## Test Requirements
- [ ] Unit test: each `AdvisoryStatus` variant converts to its exact string label and back
- [ ] Unit test: parsing an unknown status string (e.g., `"Closed"`, `""`, `"fixed"` with the wrong case) returns `Err`
- [ ] Integration (run with Task 2's migration applied): insert and read back an advisory through the entity with each status value, and assert the round-trip through the `advisory_status_enum` column

## Verification Commands
- `cargo build -p entity` — compiles without errors
- `cargo test -p entity` — enum conversion tests pass
- `grep -rn "advisory_status::\|StatusId" entity/src/` — no matches

## Dependencies
- Depends on: Task 1 — Create feature branch TC-9005 from main
- Depends on: Task 2 — Migration (the entity must match the migrated schema and the enum labels)
