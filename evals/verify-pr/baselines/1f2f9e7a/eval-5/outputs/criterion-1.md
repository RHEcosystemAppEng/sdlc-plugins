# Criterion 1 — PASS

**Criterion:** `GET /api/v2/purl/recommend?purl=pkg:maven/org.apache/commons-lang3` returns versioned PURLs without qualifiers

## Code evidence
- `modules/fundamental/src/purl/service/mod.rs` (hunk `@@ -61,11 +58,12 @@`): the item mapping changed from `purl: p.to_string()` to
  `let simplified = p.without_qualifiers(); PurlSummary { purl: simplified.to_string() }`. This is the `without_qualifiers()` builder method the Implementation Notes prescribe.
- `modules/fundamental/src/purl/service/mod.rs` (hunk `@@ -42,18 +42,15 @@`): the `.join(JoinType::LeftJoin, purl::Relation::PurlQualifier.def())` was removed. The query now filters only on namespace and name, as the Implementation Notes ask.
- `modules/fundamental/src/purl/endpoints/recommend.rs`: the now-unused `use sea_orm::JoinType;` import was removed. The `let results = PurlService::new(&db)` -/+ pair has identical text, so it is a whitespace-only change.
- The version is kept, because `without_qualifiers()` strips only the `?...` qualifier part.

## Test evidence
- `tests/api/purl_recommend.rs::test_recommend_purls_basic` seeds `@3.12` and `@3.11` with `repository_url`/`type` qualifiers, then asserts `body.items[0].purl == "pkg:maven/org.apache/commons-lang3@3.12"`. This is exactly the example in the task description.
- `tests/api/purl_simplify.rs::test_simplified_purl_mixed_types` checks the npm case: it expects `pkg:npm/%40angular/core@16.0.0`.
- `tests/api/purl_simplify.rs::test_simplified_purl_no_version` checks a PURL with no version, which comes back unchanged.
- CI is passing.

## Caveats
- The query has no explicit `ORDER BY`, so the `items[0] == @3.12` assertion depends on row order. The base branch had the same weakness. This does not affect the criterion.

**Verdict: PASS**
