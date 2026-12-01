# Criterion 3: The count reflects unique advisories only (no duplicates from multiple SBOMs)

**Verdict: FAIL**

## What was checked
- `modules/fundamental/src/package/service/mod.rs`, which is where the task's Implementation Notes say the correlated subquery should go:
  `SELECT COUNT(DISTINCT a.id) FROM sbom_package sp JOIN sbom_advisory sa ON sp.sbom_id = sa.sbom_id JOIN advisory a ON sa.advisory_id = a.id WHERE sp.package_id = p.id`
- The whole PR diff, searched for any query against `sbom_package`, `sbom_advisory`, or `advisory`, any `COUNT`/`DISTINCT`, or any SeaORM join or subquery.

## Evidence
- No subquery, join, or count exists anywhere in the diff. The service maps each entity row to a `PackageSummary` with `vulnerability_count: 0, // TODO: implement subquery`.
- Because no advisories are counted at all, the question of counting them uniquely never arises. The value is always 0.
- The PR's own test `test_vulnerability_count_deduplicates_across_sboms` expects `vulnerability_count == 2`, and `test_package_with_vulnerabilities_has_count` expects `3`. With the hardcoded `0`, both tests would fail if they ran. CI is reported as passing, so these tests are probably not compiled or run. The new file also lacks imports for `PaginatedResults`, `PackageSummary` and `test_context`, and nothing shows it registered in a test target. This is a significant inconsistency.

## Conclusion
Not met. The vulnerability count is not implemented. The field is a hardcoded placeholder marked with a TODO.
