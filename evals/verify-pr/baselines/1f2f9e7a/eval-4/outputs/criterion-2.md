# Criterion 2: Packages with no vulnerabilities show `vulnerability_count: 0`

**Verdict: PASS (only by coincidence; see caveat)**

## What was checked
- `modules/fundamental/src/package/service/mod.rs`, which builds the `PackageSummary` values.
- `tests/api/package_vuln_count.rs::test_package_without_vulnerabilities_has_zero_count`.

## Evidence
The service builds every `PackageSummary` with a hardcoded value:

```rust
vulnerability_count: 0, // TODO: implement subquery
```

So a package with no vulnerabilities does return `vulnerability_count: 0`. Taken literally, the criterion holds, and the zero-count test asserts this.

## Caveat
The criterion is met only because the field is **always** 0, whatever the real data is. No count is computed at all. The same hardcoded value makes packages that do have vulnerabilities report 0 too, which breaks the core purpose of the task (see Criterion 3). This PASS must not be read as evidence that the counting logic works.

## Conclusion
Met as written. The behavior is a placeholder, not a real implementation.
