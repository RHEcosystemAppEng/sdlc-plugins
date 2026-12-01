# Criterion 4 — FAIL

**Criterion:** Existing pagination and sorting behavior is preserved

## Code evidence
- **Pagination:** `offset`/`limit` still apply to raw purl rows, but in-memory `dedup_by` then shrinks the page. Two consequences:
  - A request with `limit=N` can return fewer than N items even though more distinct results exist.
  - Offsets count rows the client never sees.
- **`total`:** `group_by(purl::Column::Id).count()` counts raw rows. Without the join each row is already unique by Id, so the `group_by` does nothing. When qualifier-only variants exist, `total` is larger than the number of distinct results a client can page through.
  - On the base branch, `total` and `items` were derived from the same row set.
  - This PR breaks that invariant whenever qualifier-only duplicates exist, which is exactly the data this task targets.
- **Sorting:** neither the base nor the PR query has an `order_by`. The PR does not change sort order, and dedup keeps the relative order of the items it retains. Sorting is therefore not regressed, but it is not deterministic either.

## Test evidence
- `tests/api/purl_recommend.rs::test_recommend_purls_pagination` is unchanged from base. It seeds 5 distinct versions and asserts that `limit=2` returns 2 items with `total == 5`. It still passes because its data has no qualifier-only duplicates.
- `tests/api/purl_simplify.rs::test_simplified_purl_ordering_preserved` asserts `items.len() == 2` and `total == 3` using distinct versions.
  - Despite its name, it never asserts item order, so the sorting claim is unverified.
- No test combines pagination with duplicates, which is the case where behavior regresses.

## Assessment
When the data has no qualifier-only duplicates, pagination is unchanged. When it does, which is the case this task exists for, `total` and the page sizes no longer agree with the items returned. This regression has the same root cause as the criterion 3 failure: dedup runs after pagination.

**Verdict: FAIL**
