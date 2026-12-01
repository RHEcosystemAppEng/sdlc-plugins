# Test Plan — TC-9208 (`tests/api/package_license.rs`)

## Approach
- Follow sibling structure: integration tests against the real PostgreSQL test DB, same setup/fixture helpers and HTTP client harness as `tests/api/sbom.rs` / `advisory.rs`, `assert_eq!(resp.status(), StatusCode::...)` for status codes.
- **Assertion style deviates from siblings (skill wins):** do NOT use the sibling `.filter(..).any(|_| true)` / `.count() > 0` existence checks. Assert on exact values: deserialize the body into `LicenseSummary` and compare with `assert_eq!` against a fully constructed expected value, so a failure shows exactly which category/license changed.
- License lists are returned sorted (BTreeSet), so vector equality is deterministic.
- Every test has a `///` doc comment; non-trivial tests use `// Given`, `// When`, `// Then`.
- No `rstest` parameterization — siblings don't use it and the cases differ in setup and assertions.
- Assertions only encode what the contract states (counts, identifiers, dedup within a category, 404); no extra constraints such as cross-category uniqueness beyond what classification implies.

## Tests

### 1. `license_summary_returns_categorized_counts`
```rust
/// Verifies that an SBOM with known package licenses returns correct counts and identifiers per category.
#[test_context(TrustifyContext)]
#[tokio::test]
async fn license_summary_returns_categorized_counts(ctx: &TrustifyContext) -> anyhow::Result<()> {
    // Given an SBOM with packages licensed MIT, Apache-2.0, GPL-3.0-only and a custom license
    let sbom_id = ingest_sbom_with_licenses(ctx, &["MIT", "Apache-2.0", "GPL-3.0-only", "LicenseRef-custom"]).await?;

    // When requesting the license summary
    let resp = get(ctx, &format!("/api/v2/sbom/{sbom_id}/license-summary")).await;

    // Then each category contains exactly the expected identifiers and counts
    assert_eq!(resp.status(), StatusCode::OK);
    let summary: LicenseSummary = resp.json().await?;
    assert_eq!(summary, LicenseSummary {
        permissive: LicenseCategorySummary { count: 2, licenses: vec!["Apache-2.0".into(), "MIT".into()] },
        copyleft:   LicenseCategorySummary { count: 1, licenses: vec!["GPL-3.0-only".into()] },
        unknown:    LicenseCategorySummary { count: 1, licenses: vec!["LicenseRef-custom".into()] },
    });
    Ok(())
}
```
Contrast with sibling style that would be rejected:
`assert!(summary.permissive.licenses.iter().any(|l| l == "MIT"))` or `assert!(summary.permissive.count > 0)`.

### 2. `license_summary_returns_404_for_missing_sbom`
- `/// Verifies that requesting a license summary for a non-existent SBOM returns 404.`
- Trivial (single request, single assertion): `assert_eq!(resp.status(), StatusCode::NOT_FOUND);` — no given-when-then needed.

### 3. `license_summary_empty_sbom_returns_zeros`
- `/// Verifies that an SBOM with no packages returns zero counts and empty license lists.`
- Given an ingested SBOM with no packages; When GET; Then `assert_eq!(status, OK)` and `assert_eq!(summary, LicenseSummary::default())` (all three categories `count: 0, licenses: vec![]`) — an exact value check, not just `count == 0`.

### 4. `license_summary_deduplicates_licenses_within_category`
- `/// Verifies that duplicate licenses within a category are counted once.`
- Given an SBOM with three packages licensed MIT, MIT, Apache-2.0; When GET; Then
  `assert_eq!(summary.permissive, LicenseCategorySummary { count: 2, licenses: vec!["Apache-2.0".into(), "MIT".into()] })`
  plus `assert_eq!(summary.copyleft, LicenseCategorySummary::default())` and same for `unknown`.

## Optional unit coverage (in-scope file only)
A `#[cfg(test)] mod tests` in `model/license_summary.rs` testing `LicenseSummary::from_licenses` directly (classification + dedup) with exact `assert_eq!` values — cheap and fast; included only if it stays within the created file.

## Execution
Resolve crates with `cargo metadata`, then run `cargo test -p <fundamental crate>` and `cargo test -p <tests crate> --test ...` plus CI checks from `CONVENTIONS.md`; fix failures before commit (stop after 3 identical failures).
