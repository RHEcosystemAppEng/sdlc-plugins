# Criterion 5 — Response includes a `threshold_applied` boolean field

**Verdict: FAIL**

## What was checked
The constructed `AdvisorySummary` response in `modules/fundamental/src/advisory/endpoints/get.rs`
and whether the model (`modules/fundamental/src/advisory/model/summary.rs`) was changed.

## Findings
The filtered `AdvisorySummary` literal sets only `critical`, `high`, `medium`, `low`, and `total`:

```rust
AdvisorySummary {
    critical: summary.critical,
    high: ...,
    medium: ...,
    low: ...,
    total: summary.critical + summary.high + summary.medium + summary.low,
}
```

There is no `threshold_applied` field. The model file `summary.rs` is not in the diff, and since
Rust struct literals must initialize every field (and CI compiles), the struct cannot already have
such a field. Clients have no indication of whether filtering is active.
