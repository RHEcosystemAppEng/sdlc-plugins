# Criterion 4 — Severity ordering is correct: critical > high > medium > low

**Verdict: PASS**

## What was checked
The ordering array and index comparisons in `modules/fundamental/src/advisory/endpoints/get.rs`.

## Findings

```rust
let severity_order = ["critical", "high", "medium", "low"];
```

With the `<=` comparisons, each threshold retains exactly the severities at or above it:
- `critical` (0) → critical only
- `high` (1) → critical, high
- `medium` (2) → critical, high, medium
- `low` (3) → all four

Matching is case-insensitive (`to_lowercase()`), and the ordering behavior is correct.

Note (non-blocking for this criterion): the Implementation Notes asked for a `Severity` enum with
`Critical/High/Medium/Low` variants implementing `Ord`; the PR uses an ad-hoc string array in the
handler instead. Ordering semantics are nevertheless correct. No tests exercise the ordering.
