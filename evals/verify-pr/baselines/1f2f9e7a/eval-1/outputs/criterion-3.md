# Criterion 3: `GET /api/v2/package?license=INVALID-999` returns 400 Bad Request with an error message

**Verdict: PASS**

## Code evidence
- `validate_license_param` in `list.rs` runs `Expression::parse(id)` from the `spdx` crate on each identifier. On a parse failure it maps the error to `AppError::BadRequest(format!("Invalid SPDX license identifier: {}", id))` and returns early with `?`.
- The handler calls validation before it builds the service query, so an invalid value never reaches the database.
- `AppError` implements `IntoResponse` (see `common/src/error.rs` in the repo description). `BadRequest` maps to HTTP 400 and the formatted message goes in the response body. This follows the Implementation Note: "return `AppError::BadRequest` for invalid values".

## Test evidence
- `test_list_packages_invalid_license_returns_400` requests `?license=INVALID-999` and asserts `StatusCode::BAD_REQUEST`.

## Notes
- The test checks only the status code, not the error message in the body. The code clearly produces a descriptive message, so the criterion is met. An assertion on the message would make the test stronger. This is non-blocking.
