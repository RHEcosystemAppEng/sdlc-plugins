# Criterion 2: `GET /api/v2/package?license=MIT,Apache-2.0` returns packages with either license

**Verdict: PASS**

## Code evidence
- `validate_license_param` in `list.rs` splits the value with `license.split(',').map(|s| s.trim().to_string())`. This gives `["MIT", "Apache-2.0"]`, and each entry is validated on its own.
- `service/mod.rs` uses `package_license::Column::License.is_in(licenses...)` inside `Condition::any()`. That becomes SQL `IN ('MIT', 'Apache-2.0')`, which matches packages with either license (a union, not an intersection).

## Test evidence
- `test_list_packages_multi_license_filter` seeds MIT, Apache-2.0 and GPL-3.0-only packages, then requests `?license=MIT,Apache-2.0`.
- It asserts status 200, `items.len() == 2`, and that every item's license is MIT or Apache-2.0. The GPL package is excluded.

## Notes
- Non-blocking: a package that has both MIT and Apache-2.0 license rows could appear twice because of the INNER JOIN. Adding `.distinct()` would make this robust. The test data does not cover that case.
