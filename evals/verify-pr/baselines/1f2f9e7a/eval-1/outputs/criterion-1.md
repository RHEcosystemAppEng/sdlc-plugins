# Criterion 1: `GET /api/v2/package?license=MIT` returns only packages with MIT license

**Verdict: PASS**

## Code evidence
- `modules/fundamental/src/package/endpoints/list.rs`: the new field `pub license: Option<String>` on `PackageListParams` reads the `license` query parameter through the existing `Query<PackageListParams>` extraction.
- The handler validates the value with `validate_license_param(license)?`, which returns `Vec<String>`. It then passes the result to `PackageService::list(params.offset, params.limit, license_filter.as_deref())`.
- `modules/fundamental/src/package/service/mod.rs`: when `license_filter` is `Some`, the query gets `Condition::any().add(package_license::Column::License.is_in(licenses.iter().cloned()))` plus an `InnerJoin` on `package::Relation::PackageLicense`. With a single value `["MIT"]`, this keeps only packages that have an MIT license row.
- With no `license` parameter, `license_filter` is `None` and the query is unchanged, so existing behavior is kept.

## Test evidence
- `test_list_packages_single_license_filter` seeds pkg-a (MIT), pkg-b (Apache-2.0) and pkg-c (MIT), then requests `?license=MIT`.
- It asserts status 200, `items.len() == 2`, and that every item has `license == "MIT"`.

## Notes
- Non-blocking: the INNER JOIN on `package_license` could return a package twice if it has more than one matching license row. Adding `.distinct()` would prevent this. A single-license MIT filter is unlikely to hit this case.
