# File 4 – CREATE `modules/fundamental/src/advisory/endpoints/severity_summary.rs`

GET handler for `/api/v2/sbom/{id}/advisory-summary`, modeled on
`modules/fundamental/src/advisory/endpoints/get.rs` (Path<Id> -> service -> JSON).
State/extension extraction and the `utoipa::path` attribute are copied from `get.rs`
exactly (whatever `get.rs` uses, this file uses).

```rust
use axum::{
    extract::{Path, State},
    Json,
};
use trustify_common::{db::Transactional, error::AppError, id::Id};

use crate::advisory::{model::severity_summary::SeveritySummary, service::AdvisoryService};

/// Returns per-severity counts of unique advisories affecting the given SBOM.
///
/// Responds 404 when the SBOM does not exist, matching existing SBOM endpoints.
#[utoipa::path(
    get,
    tag = "advisory",
    path = "/api/v2/sbom/{id}/advisory-summary",
    params(("id" = Id, Path, description = "SBOM identifier")),
    responses(
        (status = 200, description = "Advisory severity summary for the SBOM", body = SeveritySummary),
        (status = 404, description = "The SBOM could not be found"),
    ),
)]
pub async fn get(
    State(service): State<AdvisoryService>,
    Path(id): Path<Id>,
) -> Result<Json<SeveritySummary>, AppError> {
    let summary = service
        .severity_summary(id, &Transactional::None)
        .await
        .context("failed to compute advisory severity summary")?
        .ok_or(AppError::NotFound("SBOM not found".into()))?;

    Ok(Json(summary))
}
```

Notes:
- `.ok_or(AppError::NotFound(..))` mirrors how `sbom/endpoints/get.rs` produces 404;
  exact variant/constructor copied from that sibling.
- Response returned as the struct wrapped in `Json` (Implementation Notes).
- If siblings name handlers by verb (`get`) this file uses `get`; otherwise
  `get_severity_summary` - follow whatever `get.rs` uses.
