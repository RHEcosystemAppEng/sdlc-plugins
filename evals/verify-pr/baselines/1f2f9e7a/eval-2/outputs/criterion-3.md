# Criterion 3 — `?threshold=invalid` returns 400 Bad Request

**Verdict: FAIL**

## What was checked
Threshold parsing in `modules/fundamental/src/advisory/endpoints/get.rs`, and any use of
`AppError` for validation.

## Findings
Unknown threshold values are silently mapped to index 0 (`critical`) instead of being rejected:

```rust
let threshold_idx = severity_order.iter()
    .position(|&s| s == threshold.to_lowercase())
    .unwrap_or(0);
```

For `?threshold=invalid`, `position(...)` returns `None`, `unwrap_or(0)` yields `0`, and the
handler returns **200 OK** with only the critical count retained (and an unfiltered `total`).
No validation path, no `AppError` variant producing 400, and no `Severity` enum parsing were
added — contrary to the Implementation Notes ("Reuse `common/src/error.rs::AppError` for
validation errors (return 400 for invalid threshold values)").

No test for the 400 case exists; such a test would fail against this code.
