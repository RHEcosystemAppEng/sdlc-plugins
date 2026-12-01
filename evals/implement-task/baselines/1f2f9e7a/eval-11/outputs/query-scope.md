# Query-Scope Verification (Step 9, check 12): TC-9209

**Why the check fires:** the task adds a data migration, which is a batch operation over database records (`sbom`, `source_document`, `sbom_package`).

## 1. What the task targets

From the task Description and Implementation Notes:

- **Type qualifier:** "re-processes all **SPDX** SBOMs". The target is a subset of SBOMs, not all of them.
- **Explicit exclusion:** "Only SPDX SBOMs need re-processing — CycloneDX documents already have supplier information populated."
- **Acceptance criterion:** "CycloneDX documents are **not loaded** or processed by the migration." This is about loading, not only processing, so filtering after the load does not satisfy it.
- **Data volume:** production has hundreds of thousands of CycloneDX documents and far fewer SPDX documents. The note says "only load and process SPDX documents to avoid unnecessary I/O."
- **Available filter at the data source:** `sbom.labels` (jsonb) holds `{"type": "spdx"}` or `{"type": "cyclonedx"}`.

**Target scope:** rows in `sbom` where `labels->>'type' = 'spdx'`, plus their `source_document` and `sbom_package` rows.

## 2. Query scope chosen

| Stage | Query | Scope |
|---|---|---|
| Select SBOMs | `SELECT sbom_id FROM sbom WHERE labels->>'type' = 'spdx'` (SeaORM: `sbom::Entity::find().select_only().column(SbomId).filter(Expr::cust("labels->>'type' = 'spdx'"))`), paginated or streamed in batches | SPDX only, IDs only |
| Load raw data | `SourceDocument::find_by_sbom_id(id)` for each SPDX id | SPDX only |
| Write | `UPDATE sbom_package SET supplier = $1 WHERE sbom_id = $2 AND <pkg key> = $3 AND supplier IS NULL` | Packages of SPDX SBOMs only; idempotent |

An equivalent predicate is `labels @> '{"type":"spdx"}'::jsonb`, which can use a GIN index on `labels`. Pick whichever matches existing filtering conventions in `common/src/db/query.rs` or the ingestor. If neither index exists, the filter is still applied in the database, so CycloneDX rows are never sent to the application.

## 3. Rejected alternatives

| Alternative | Why rejected |
|---|---|
| `sbom::Entity::find().all(db)` then `if labels.type == "spdx"` in Rust | Loads every SBOM, including hundreds of thousands of CycloneDX rows, then discards them. Breaks the "not loaded" criterion and wastes I/O and memory. This is the exact anti-pattern check 12 is meant to catch. |
| Iterate `source_document` for every SBOM and detect the format by parsing the bytes | Worse: reads every raw document blob just to find out its type. |
| Load all SPDX SBOMs in full (`.all()` with every column) | Correct scope, but unbounded memory. Select only IDs and process them in batches. |

## 4. Check outcome

- Target scope: SPDX SBOMs only (type qualifier `labels.type = spdx`).
- Actual query scope: SPDX only, filtered in SQL on the `sbom.labels` jsonb column before any row or document is loaded.
- Filter available: yes (`labels->>'type'`, optionally index-backed).
- Performance impact: the migration's I/O scales with the number of SPDX documents (small) rather than all SBOMs (hundreds of thousands). No CycloneDX `source_document` blobs are read.

**Result: PASS.** The batch query is narrowed to the target subset at the data source. A code comment in `up()` records the rationale for the filter, so a reviewer can see why a type-filtered query is used instead of `find().all()`.

The test `test_backfill_suppliers_skips_cyclonedx` checks this behaviourally: a CycloneDX SBOM with NULL suppliers must still be NULL after the migration.
