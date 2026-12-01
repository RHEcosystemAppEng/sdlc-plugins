# Task 1 — Authenticate tracker calls with the service-account token via the gateway, and fail closed when authentication is unproven

**Jira fields:** Issue type: Task | Labels: `ai-generated-jira` | Priority: Major (inherited from TC-9008) | fixVersions: omitted (Feature has none) | Parent: none (no Epic type confirmed, so this is linked to TC-9008 via "Incorporates")

## Repository
release-verifier

## Target Branch
main

## Description
Replace the personal tracker token with the new service-account token and send all tracker calls through the tracker API gateway (TC-9008 requirement: "Authenticate tracker calls with the service-account token via the gateway").

The gateway answers an unauthenticated or under-privileged request with a **successful, empty** search response (Known Risk). Today `search_issues(jql)` exits non-zero only on HTTP 401/403. Against the gateway it therefore returns `[]` with exit code 0, and nothing downstream can tell this apart from "no matching issue". This task makes the client **fail closed**: a search result is returned only when the request can be positively proven to have been authenticated as the service account. In every other case the client raises a distinct auth-unverified error and exits non-zero.

## Files to Modify
- `src/tracker/auth.py` — build the `Authorization` header from the service-account token instead of the personal token. Fail fast with a clear error when the service-account token is missing or empty, rather than sending an unauthenticated request.
- `src/tracker/client.py` — route requests through the tracker API gateway. Add the authentication-proof check and the typed auth-unverified error to `search_issues`. Exit non-zero on unproven authentication, not only on 401/403.
- `tests/tracker/test_client.py` — add fail-closed tests for the degraded/empty path and tests for the service-account header.

## Implementation Notes
- **Gate site for the fail-open risk:** `src/tracker/client.py::search_issues`. The function currently treats any non-401/403 response as success and returns the parsed list. This is where the guard belongs: an empty list must never be returned unless authentication has been positively proven for that request or session.
- **Proving authentication:** the Feature does not specify the gateway's auth signal. At implementation time, confirm what the gateway exposes. Options are an identity/"current user" probe through the gateway that returns the authenticated principal, or a response header or field that identifies the principal. Implement whichever exists, and assert that the principal is the configured service account, not anonymous. If the gateway offers no positive proof, treat authentication as **unproven** and fail closed. Do not fall back to "assume authenticated".
- Introduce a dedicated exception, such as `TrackerAuthUnverifiedError`, in `src/tracker/client.py` so that callers (Task 2) can tell "auth unproven" apart from "authenticated, zero results". Keep the existing 401/403 handling, mapped to the same error type.
- The CLI/exit path of `search_issues` must exit **non-zero** with a distinctive stderr message (for example `tracker auth unverified`) whenever this error is raised. Task 3's wrapper relies on the exit code first and on this message second.
- `src/tracker/auth.py`: keep the existing header-construction function shape and change only the token source to the service-account token, so current callers stay compatible. A missing or empty token must raise before any request is sent. Never send a request with no `Authorization` header.
- Do not log the token value. Log only the principal name once it is proven.
- Constraints (docs/constraints.md): §1.4 and §5.1 (scope changes to the files listed above); §5.2 (inspect `client.py`/`auth.py` before editing); §5.3 and §5.4 (reuse the existing header builder and HTTP client, no parallel client); §5.8 (keep error handling consistent between the 401/403 path and the new unverified path); §5.11–5.13 (test doc comments and given-when-then); §2.1–2.3 (commit footer `Implements <task-key>`, Conventional Commits, `Assisted-by:` trailer); §3.1–3.3 (branch named after the task key, PR link posted to Jira, `gh pr create --base main`).

## Reuse Candidates
- `src/tracker/auth.py` (existing `Authorization` header builder) — extend it with the service-account token source. Do not write a second builder.
- `src/tracker/client.py::search_issues` — the existing HTTP request and 401/403 handling. Extend it, do not replace it.
- `tests/tracker/test_client.py` — the existing client test fixtures and HTTP mocking patterns. Follow them for the new tests.

## Acceptance Criteria
- [ ] All tracker requests go through the tracker API gateway with an `Authorization` header built from the service-account token. The personal token is no longer read or used.
- [ ] A missing or empty service-account token raises an error before any HTTP request is sent.
- [ ] **Fail-closed:** when the gateway returns a successful (2xx) empty search response and authentication as the service account cannot be positively proven, `search_issues` raises `TrackerAuthUnverifiedError` and the client exits **non-zero**. It does not return `[]` or exit 0.
- [ ] HTTP 401/403 responses still produce a non-zero exit, now via the same auth error type.
- [ ] When authentication is proven, `search_issues` returns the issue list unchanged, and an empty list in that case is returned as a legitimate "no results".

## Test Requirements
- [ ] **Fail-closed test:** mock the gateway to return HTTP 200 with an empty result for an unauthenticated/anonymous principal (the auth-proof signal is absent or not the service account). Assert that `search_issues` raises `TrackerAuthUnverifiedError` and that the CLI exit code is non-zero.
- [ ] **Fail-closed test:** mock an under-privileged principal (authenticated, but not the configured service account). Assert the same fail-closed outcome.
- [ ] Test that a missing or empty service-account token raises before any request is made. Assert that the HTTP mock was never called.
- [ ] Test that requests carry the service-account `Authorization` header and target the gateway base URL.
- [ ] Test that a proven-authenticated empty result returns `[]` with exit 0, so the legitimate "no linked issue" path is preserved.
- [ ] Test that 401 and 403 responses still exit non-zero.

## Verification Commands
- `pytest tests/tracker/test_client.py` — all tests pass, including the new fail-closed cases.

## Dependencies
- None.
