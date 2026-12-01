# Task 2 — Gate verification on a "Ready for Verification" linked issue, and fail closed on unproven empty results

**Jira fields:** Issue type: Task | Labels: `ai-generated-jira` | Priority: Major (inherited from TC-9008) | fixVersions: omitted (Feature has none) | Parent: none (linked to TC-9008 via "Incorporates")

## Repository
release-verifier

## Target Branch
main

## Description
Implement the TC-9008 gate. For each pull request, search the tracker for the linked issue using the existing search client. Run verification only when the linked issue is in the "Ready for Verification" state. In all other cases, skip with a log message.

Today `resolve_gated_issue(pr_url)` returns `None` (skip) whenever `search_issues` returns an empty result. With the new gateway, an unauthenticated request also produces an empty result (Known Risk), so the gate silently skips and the verifier run finishes green without verifying the PR. This task makes the gate **fail closed**. "No linked issue" is a legitimate skip only when the search was proven authenticated. An auth-unverified result must make the gate fail with a non-zero exit, never skip.

## Files to Modify
- `src/gate/resolve_issue.py` — add the "Ready for Verification" status check and a log message for each skip reason. Propagate `TrackerAuthUnverifiedError` as a gate failure instead of converting it to `None`.
- `tests/gate/test_resolve_issue.py` — add tests for the status-based gating and the fail-closed degraded path.

## Implementation Notes
- **Gate/skip site for the fail-open risk:** `src/gate/resolve_issue.py::resolve_gated_issue`. Its current `if not results: return None` branch is the exact place where an unauthenticated empty `[]` becomes a silent skip. After Task 1, `search_issues` raises `TrackerAuthUnverifiedError` when authentication is unproven. `resolve_gated_issue` must **not** catch that error and return `None`. Let it propagate, or re-raise a gate-level error, so that the gate entry point exits non-zero.
- Keep a clear three-way outcome and log each one:
  1. Linked issue found and its status is "Ready for Verification": return the issue, and verification runs.
  2. Linked issue found with any other status, or proven-authenticated empty result (no linked issue): return `None` and log the skip reason, including the PR URL and the issue key/status where available.
  3. Auth unverified or tracker error: fail (raise and exit non-zero), and never skip.
- Compare the status by name ("Ready for Verification") in one module-level constant so it is not duplicated.
- Build the search query with the existing JQL construction in `resolve_gated_issue`, and call the existing `src/tracker/client.py::search_issues`. Do not add a second search path.
- If more than one linked issue is returned, gate on whether any linked issue is "Ready for Verification" and log the keys considered. Confirm the existing multi-result behavior in `resolve_gated_issue` and keep it consistent.
- Constraints (docs/constraints.md): §1.4 and §5.1 (scope to the listed files); §5.2 (inspect `resolve_issue.py` first); §5.3 and §5.4 (reuse `search_issues` and the existing JQL building); §5.6 (trace the PR URL → search → status check → verify/skip/fail lifecycle end to end); §5.8 (error-handling parity with the client); §5.9, §5.10 (parameterize the status cases only if the existing tests already use parametrization); §5.11–5.13 (test doc comments and given-when-then); §2.1–2.3 (commit rules); §3.1–3.3 (PR rules, `--base main`).

## Reuse Candidates
- `src/tracker/client.py::search_issues` — the existing search client required by the Feature. After Task 1 it raises `TrackerAuthUnverifiedError`.
- `src/gate/resolve_issue.py::resolve_gated_issue` — the existing PR-to-issue resolution and JQL construction. Extend it in place.
- `tests/gate/test_resolve_issue.py` — the existing gate test fixtures and `search_issues` mocking patterns.

## Acceptance Criteria
- [ ] A PR whose linked issue is in "Ready for Verification" resolves to that issue, and verification proceeds.
- [ ] A PR whose linked issue is in any other status is skipped, with a log message naming the issue key and its status.
- [ ] A PR with no linked issue (proven-authenticated empty search) is skipped, with a log message naming the PR.
- [ ] **Fail-closed:** when `search_issues` signals that authentication is unverified (`TrackerAuthUnverifiedError`, which covers the gateway's empty-but-unauthenticated response), `resolve_gated_issue` does **not** return `None` and the gate exits non-zero. An empty result from a source that cannot be proven authenticated is never treated as a skip.
- [ ] Tracker errors other than authentication (for example network failures or 5xx responses) also fail the gate instead of skipping.

## Test Requirements
- [ ] Test that a linked issue in "Ready for Verification" returns the issue.
- [ ] Test that a linked issue in another status (for example "In Progress") returns `None` and logs the skip reason.
- [ ] Test that a proven-authenticated empty result returns `None` and logs "no linked issue".
- [ ] **Fail-closed test:** mock `search_issues` to raise `TrackerAuthUnverifiedError`, which simulates the gateway returning an empty `[]` for an unauthenticated request. Assert that `resolve_gated_issue` raises (does not return `None`) and that the gate entry point exits non-zero.
- [ ] **Fail-closed test:** mock `search_issues` to raise a generic tracker/HTTP error. Assert that the gate fails rather than skipping.

## Verification Commands
- `pytest tests/gate/test_resolve_issue.py` — all tests pass, including the fail-closed cases.

## Dependencies
- Depends on: Task 1 — Authenticate tracker calls with the service-account token via the gateway, and fail closed when authentication is unproven. Task 1 provides `TrackerAuthUnverifiedError`.
