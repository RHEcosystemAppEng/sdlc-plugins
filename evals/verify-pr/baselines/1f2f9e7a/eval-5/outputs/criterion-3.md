# Criterion 3 — FAIL

**Criterion:** Duplicate entries that were previously distinct due to different qualifiers are deduplicated in the response

## Code evidence
`modules/fundamental/src/purl/service/mod.rs` adds `.dedup_by(|a, b| a.purl == b.purl)`. It runs on the iterator **after** `.offset(...)`, `.limit(...)` and `.all(&self.db)`, which means after pagination and in memory. That causes three problems:

1. **Only adjacent duplicates are removed.** `dedup_by` (itertools or `Vec::dedup_by`) collapses consecutive equal elements only. The query has no `ORDER BY` to put rows with the same simplified PURL next to each other. If the DB returns `@3.12?repo1, @3.11?..., @3.12?repo2`, the response is `[@3.12, @3.11, @3.12]` and the duplicate survives.
2. **Duplicates are only removed within one page.** Two variants that land on different pages are never deduplicated. For example, with `limit=1`, page 1 and page 2 (`offset=1`) both return `pkg:maven/org.apache/commons-lang3@3.12`.
3. **`total` is not deduplicated.** The count query is `select_only().column(purl::Column::Id).group_by(purl::Column::Id).count()`. It counts distinct purl row IDs, not distinct simplified PURLs. Rows that differ only by qualifier have separate IDs. In the dedup scenario the response is `items.len() == 1` but `total == 2`.

## Test evidence
- `tests/api/purl_recommend.rs::test_recommend_purls_dedup` seeds two `@3.12` rows that differ only by `repository_url`. It asserts `items.len() == 1` and the simplified PURL. It passes only because the two rows come back adjacent on a single page.
- The test does **not** assert `body.total`, so it misses the inconsistency in problem 3.
- No test covers non-adjacent duplicates or duplicates across a page boundary.

## Assessment
Dedup works only in the narrow case the test exercises. The response as a whole (paged items plus `total`) is not reliably deduplicated. The correct approach is to deduplicate in SQL: select distinct by namespace, name and version, or group by the simplified PURL, with a deterministic `ORDER BY`. Offset, limit and the count must all apply to that distinct set.

**Verdict: FAIL**
