# File 6 – CREATE `tests/api/advisory_summary.rs`

Integration tests against the real PostgreSQL test DB, using the same test context,
seeding helpers, and HTTP client as `tests/api/advisory.rs` / `tests/api/sbom.rs`.
Each test: `///` doc comment, Given/When/Then sections, status asserted with
`assert_eq!(resp.status(), StatusCode::...)` (sibling convention) and body asserted by
value against a full `SeveritySummary` (skill rule: value-based assertions).
Four individual tests rather than parameterized - setup differs per case and siblings
don't use rstest.

```rust
use axum::http::StatusCode;
use trustify_module_fundamental::advisory::model::severity_summary::SeveritySummary;

use crate::common::{TestContext, seed_advisory, seed_sbom, link_sbom_advisory};

/// Verifies that an SBOM with known advisories returns the correct count per severity level.
#[test_context(TestContext)]
#[tokio::test]
async fn advisory_summary_returns_counts_per_severity(ctx: &TestContext) {
    // Given an SBOM linked to 2 critical, 1 high, 3 medium and 1 low advisories
    let sbom = seed_sbom(ctx, "sbom-known").await;
    for (i, severity) in ["critical", "critical", "high", "medium", "medium", "medium", "low"]
        .iter()
        .enumerate()
    {
        let advisory = seed_advisory(ctx, &format!("ADV-{i}"), severity).await;
        link_sbom_advisory(ctx, &sbom.id, &advisory.id).await;
    }

    // When requesting the advisory summary
    let resp = ctx.get(&format!("/api/v2/sbom/{}/advisory-summary", sbom.id)).await;

    // Then the response contains the exact counts and total
    assert_eq!(resp.status(), StatusCode::OK);
    let body: SeveritySummary = resp.json().await;
    assert_eq!(
        body,
        SeveritySummary { critical: 2, high: 1, medium: 3, low: 1, total: 7 }
    );
}

/// Verifies that requesting the summary for a non-existent SBOM returns 404.
#[test_context(TestContext)]
#[tokio::test]
async fn advisory_summary_unknown_sbom_returns_not_found(ctx: &TestContext) {
    // Given an SBOM ID that does not exist
    let missing_id = "urn:uuid:00000000-0000-0000-0000-000000000000";

    // When requesting the advisory summary
    let resp = ctx.get(&format!("/api/v2/sbom/{missing_id}/advisory-summary")).await;

    // Then the endpoint responds 404, like other SBOM endpoints
    assert_eq!(resp.status(), StatusCode::NOT_FOUND);
}

/// Verifies that an SBOM with no linked advisories returns zero for every level and total.
#[test_context(TestContext)]
#[tokio::test]
async fn advisory_summary_no_advisories_returns_all_zeros(ctx: &TestContext) {
    // Given an SBOM with no linked advisories
    let sbom = seed_sbom(ctx, "sbom-empty").await;

    // When requesting the advisory summary
    let resp = ctx.get(&format!("/api/v2/sbom/{}/advisory-summary", sbom.id)).await;

    // Then all counts default to zero
    assert_eq!(resp.status(), StatusCode::OK);
    let body: SeveritySummary = resp.json().await;
    assert_eq!(
        body,
        SeveritySummary { critical: 0, high: 0, medium: 0, low: 0, total: 0 }
    );
}

/// Verifies that an advisory linked to the same SBOM more than once is counted only once.
#[test_context(TestContext)]
#[tokio::test]
async fn advisory_summary_deduplicates_advisory_links(ctx: &TestContext) {
    // Given an SBOM linked twice to the same high advisory and once to a low advisory
    let sbom = seed_sbom(ctx, "sbom-dup").await;
    let high = seed_advisory(ctx, "ADV-HIGH", "high").await;
    let low = seed_advisory(ctx, "ADV-LOW", "low").await;
    link_sbom_advisory(ctx, &sbom.id, &high.id).await;
    link_sbom_advisory(ctx, &sbom.id, &high.id).await;
    link_sbom_advisory(ctx, &sbom.id, &low.id).await;

    // When requesting the advisory summary
    let resp = ctx.get(&format!("/api/v2/sbom/{}/advisory-summary", sbom.id)).await;

    // Then the duplicate link contributes a single advisory
    assert_eq!(resp.status(), StatusCode::OK);
    let body: SeveritySummary = resp.json().await;
    assert_eq!(
        body,
        SeveritySummary { critical: 0, high: 1, medium: 0, low: 1, total: 2 }
    );
}
```

Notes:
- Helper names (`TestContext`, `seed_sbom`, `seed_advisory`, `link_sbom_advisory`,
  `ctx.get`) are placeholders for whatever `tests/api/advisory.rs` uses; reuse existing
  fixtures/ingest helpers rather than adding new ones.
- Dedup test: if `sbom_advisory` has a unique constraint on `(sbom_id, advisory_id)`,
  duplicates are instead produced by ingesting two SBOM/advisory documents that
  correlate to the same advisory (e.g. via different package paths) - adjust seeding
  accordingly; the assertion stays the same.
- If `tests/Cargo.toml` requires an explicit `[[test]]` entry or a `mod advisory_summary;`
  in a test main file, that edit is out of listed scope -> Step 9 scope flag for approval.
- Run: `cargo test -p <tests-crate-from-cargo-metadata> advisory_summary`.
