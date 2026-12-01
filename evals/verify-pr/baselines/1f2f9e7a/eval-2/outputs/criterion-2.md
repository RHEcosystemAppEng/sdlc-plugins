# Criterion 2 — Request without threshold returns all severity counts (backward compatible)

**Verdict: PASS**

## What was checked
The `Query<SummaryParams>` extractor and the `None` arm of the filtering match in
`modules/fundamental/src/advisory/endpoints/get.rs`.

## Findings
- `SummaryParams.threshold` is `Option<String>`, so the query extractor deserializes successfully when the parameter is absent.
- When absent, the aggregated summary is returned unchanged:

```rust
None => summary,
```

Existing callers receive the same response shape and values as before (all four severity
counts plus the original `total`). No test was added to confirm this behavior.
