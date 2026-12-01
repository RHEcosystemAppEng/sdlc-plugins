# File 3 – MODIFY `modules/fundamental/src/advisory/service/advisory.rs`

Add `severity_summary` to `AdvisoryService`, following the `fetch` signature pattern
(`&self, <id>, tx: &Transactional<'_>`), inserted after `fetch` via
`mcp__serena_backend__insert_after_symbol(name_path="AdvisoryService/fetch")`.

Existing callers are unaffected (new method only; `find_referencing_symbols` not needed
for backward compatibility, but run on `AdvisoryService` to confirm no trait it
implements requires listing new methods).

## New imports
```rust
use crate::advisory::model::severity_summary::SeveritySummary;
use sea_orm::{ColumnTrait, EntityTrait, FromQueryResult, QueryFilter, QuerySelect, JoinType, RelationTrait};
use sea_orm::sea_query::Expr;
use trustify_entity::{advisory, sbom, sbom_advisory};
```
(Exact set adjusted to what the file already imports.)

## New method
```rust
/// Aggregates unique advisories linked to an SBOM into per-severity counts.
///
/// Returns `Ok(None)` when the SBOM does not exist so the endpoint can respond 404,
/// consistent with `fetch`. Advisories linked to the SBOM multiple times are counted
/// once (`COUNT(DISTINCT advisory.id)`). Counting happens in a single grouped query
/// so the cost does not grow with per-row round trips.
pub async fn severity_summary(
    &self,
    sbom_id: Id,
    tx: &Transactional<'_>,
) -> Result<Option<SeveritySummary>, Error> {
    let connection = self.db.connection(tx);

    // 404 parity with existing SBOM endpoints: same lookup as SbomService::fetch.
    if sbom::Entity::find_by_id(sbom_id.clone())
        .one(&connection)
        .await
        .context("failed to look up SBOM for advisory severity summary")?
        .is_none()
    {
        return Ok(None);
    }

    /// Row shape for the grouped severity count query.
    #[derive(FromQueryResult)]
    struct SeverityCount {
        severity: Option<String>,
        count: i64,
    }

    let rows = advisory::Entity::find()
        .select_only()
        .column(advisory::Column::Severity)
        .column_as(Expr::col((advisory::Entity, advisory::Column::Id)).count_distinct(), "count")
        .join(JoinType::InnerJoin, advisory::Relation::SbomAdvisory.def())
        .filter(sbom_advisory::Column::SbomId.eq(sbom_id))
        .group_by(advisory::Column::Severity)
        .into_model::<SeverityCount>()
        .all(&connection)
        .await
        .context("failed to aggregate advisory severities for SBOM")?;

    let mut summary = SeveritySummary::default();
    for row in rows {
        summary.add(row.severity.as_deref(), u64::try_from(row.count).unwrap_or_default());
    }

    Ok(Some(summary))
}
```

## Design notes
- **Source of severity**: the `severity` column backing `AdvisorySummary.severity`
  (Implementation Notes). If that field is an enum/derived value rather than a column,
  group by the underlying column and map via the existing conversion.
- **Dedup**: `COUNT(DISTINCT advisory.id)` handles duplicate rows in `sbom_advisory`.
  Grouping by severity is safe because each advisory has exactly one severity.
- **Performance (<200ms / 500 advisories)**: one existence lookup by PK + one aggregate
  query filtered on `sbom_advisory.sbom_id` (indexed FK); no rows loaded into memory.
- **Errors**: `.context()` wrapping matches `common/src/error.rs` usage; no `unwrap()`.
- **Defensive access**: null severity handled through `Option`; negative/overflow count
  impossible but guarded with `try_from(...).unwrap_or_default()`.
- If the join relation is not defined on `advisory::Entity`, join from
  `sbom_advisory::Entity` instead (`sbom_advisory::Relation::Advisory`).
