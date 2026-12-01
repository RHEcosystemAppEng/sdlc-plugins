# Criterion 6 — Endpoint returns 404 for non-existent SBOM IDs (existing behavior preserved)

**Verdict: PASS**

## What was checked
The SBOM lookup at the top of the `advisory_summary` handler in
`modules/fundamental/src/advisory/endpoints/get.rs`.

## Findings
The SBOM fetch is unchanged (appears only as diff context):

```rust
let sbom = SbomService::new(&db)
    .fetch(sbom_id.id)
```

The surrounding not-found handling between the two hunks was not modified. The new
`Query<SummaryParams>` extractor cannot fail (the parameter is optional), and filtering runs only
after a successful fetch, so the existing 404 path is preserved.

Caveat: this is verified by the code being untouched, not by direct observation — `SbomService::fetch`
is not visible in the diff, and the required 404 test (Test Requirements) was not added since
`tests/api/advisory_summary.rs` is absent.
