# Criterion 1 — `GET /api/v2/sbom/{id}/advisory-summary?threshold=high` returns counts for critical and high only

**Verdict: FAIL**

## What was checked
The `advisory_summary` handler in `modules/fundamental/src/advisory/endpoints/get.rs` (the only file with substantive changes; the `advisory.rs` hunk contains context lines only).

## Findings
The per-severity zeroing is correct for `high` (`threshold_idx == 1`):

```rust
critical: summary.critical,
high: if threshold_idx <= 1 { summary.high } else { 0 },
medium: if threshold_idx <= 2 { summary.medium } else { 0 },
low: if threshold_idx <= 3 { summary.low } else { 0 },
```

However, `total` is computed from the **unfiltered** counts:

```rust
total: summary.critical + summary.high + summary.medium + summary.low,
```

So for an SBOM with 1 critical, 2 high, 3 medium, 4 low, `?threshold=high` returns
`{critical:1, high:2, medium:0, low:0, total:10}` instead of `total:3`. The response still
reflects medium and low advisories via `total`, so it does not return counts "for critical and
high only", and the response is internally inconsistent.

Minor: the task description says medium/low are "omitted"; the implementation returns them as `0`
rather than omitting them. This alone might be tolerable, but the `total` bug is not.

Additional deviation: the Implementation Notes required extending the aggregation query in
`advisory.rs` with a WHERE clause on severity rank; instead filtering is done post-hoc in the handler.

No test covers this criterion (`tests/api/advisory_summary.rs` was not created).
