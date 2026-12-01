# Criterion 2 — PASS

**Criterion:** Response PURLs do not contain `?` query parameters (no qualifiers present)

## Code evidence
- `modules/fundamental/src/purl/service/mod.rs`: every item passes through `p.without_qualifiers()` before `to_string()`, and no code path serializes the raw model any more. The qualifier join is gone, so qualifier data can no longer reach the serialized PURL.

## Test evidence
- `test_recommend_purls_basic`: `assert!(!body.items[0].purl.contains('?'))` and the same check for `items[1]`.
- `test_simplified_purl_no_version`: `assert!(!body.items[0].purl.contains('?'))`.
- `test_simplified_purl_ordering_preserved`: `!contains('?')` on both returned items.
- `test_simplified_purl_mixed_types`: `!contains("vcs_url")`, plus an exact-value check with no `?`.
- CI is passing.

## Caveats
None of significance.

**Verdict: PASS**
