# File 1 – CREATE `modules/fundamental/src/advisory/model/severity_summary.rs`

Purpose: response struct for `GET /api/v2/sbom/{id}/advisory-summary`.

Conventions applied: one struct per model file, PascalCase name, serde derives matching
`AdvisorySummary` / `AdvisoryDetails`, `utoipa::ToSchema` if siblings derive it,
`///` docs on struct and every field. `Default` makes every level default to 0
(acceptance criterion).

```rust
use serde::{Deserialize, Serialize};
use utoipa::ToSchema;

/// Counts of unique advisories affecting an SBOM, grouped by severity level.
///
/// Returned by `GET /api/v2/sbom/{id}/advisory-summary` so dashboards can render
/// severity breakdowns without client-side counting. Every level defaults to 0.
#[derive(Serialize, Deserialize, Debug, Clone, Default, PartialEq, Eq, ToSchema)]
pub struct SeveritySummary {
    /// Number of unique advisories with Critical severity.
    pub critical: u64,
    /// Number of unique advisories with High severity.
    pub high: u64,
    /// Number of unique advisories with Medium severity.
    pub medium: u64,
    /// Number of unique advisories with Low severity.
    pub low: u64,
    /// Sum of the four severity counts above.
    pub total: u64,
}

impl SeveritySummary {
    /// Adds `count` advisories to the bucket matching `severity` (case-insensitive).
    ///
    /// Unknown or missing severities are ignored so they do not skew the totals.
    /// `total` is recomputed after each addition to stay consistent with the buckets.
    pub fn add(&mut self, severity: Option<&str>, count: u64) {
        match severity.map(str::to_ascii_lowercase).as_deref() {
            Some("critical") => self.critical += count,
            Some("high") => self.high += count,
            Some("medium") => self.medium += count,
            Some("low") => self.low += count,
            _ => return,
        }
        self.total = self.critical + self.high + self.medium + self.low;
    }
}
```

Notes:
- If Step 4 finds an existing severity enum (e.g. the type of `AdvisorySummary.severity`),
  `add` takes that enum instead of `Option<&str>` and matches on its variants (reuse rule).
- `Option` handling is the defensive guard for advisories whose severity is null.
- `ToSchema` derive kept only if sibling models use utoipa.
