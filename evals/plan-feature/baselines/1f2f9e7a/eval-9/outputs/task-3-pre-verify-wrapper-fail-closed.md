# Task 3 — Make the pre-verify wrapper fail closed on gate and auth failures

**Jira fields:** Issue type: Task | Labels: `ai-generated-jira` | Priority: Major (inherited from TC-9008) | fixVersions: omitted (Feature has none) | Parent: none (linked to TC-9008 via "Incorporates")

## Repository
release-verifier

## Target Branch
main

## Description
`scripts/pre-verify.sh` runs the gate before verification. It reports an authentication failure only by grepping the client's stderr for 401/403, which happens only when the client exits non-zero. The gateway's unauthenticated response is an empty `[]` with exit code 0, so the wrapper never reports it (Known Risk). The run continues as a normal skip and finishes green.

This task makes the wrapper **fail closed**. Any non-zero exit from the gate or client fails the pre-verify step. The new auth-unverified signal (from Tasks 1 and 2) is reported as an authentication failure. The wrapper passes control to "skip" only on the gate's explicit, successful skip outcome, never because no error string was found.

## Files to Modify
- `scripts/pre-verify.sh` — check the gate's exit status directly, for example `set -euo pipefail` plus an explicit `$?` check. Treat any non-zero exit as failure. Report `tracker auth unverified` as well as 401/403 as authentication failures. Remove the reliance on stderr grep as the only failure detector.

## Implementation Notes
- **Gate/skip site for the fail-open risk:** `scripts/pre-verify.sh`, at the step that invokes the gate and then greps client stderr for 401/403. That grep is currently the wrapper's only auth-failure detector. Move the decision to the **exit code**: non-zero means fail the run, and the stderr grep is used only to choose the error message (auth failure versus other gate failure).
- Make sure the gate's exit code is not masked by pipes (for example `gate ... 2>&1 | tee` without `pipefail`) or by `|| true`. Capture stderr to a temp file if it is still needed for the message.
- The skip outcome must be explicit: only a zero exit together with the gate's "skip" result (`None` from `resolve_gated_issue`, emitted by the gate entry point) leads to skipping verification. Confirm how the gate entry point currently tells the shell about skip versus verify, and keep that contract.
- The Feature's suggested mitigation ("a live run after merge confirms the token works") may be done as an extra post-merge smoke check. It is **not** a substitute for the fail-closed tests below.
- Constraints (docs/constraints.md): §1.4 and §5.1 (scope to `scripts/pre-verify.sh` and its test); §5.2 (inspect the script before editing); §5.8 (consistent failure reporting with the client's auth-unverified message from Task 1); §5.11–5.13 (test doc comments and given-when-then); §2.1–2.3 (commit rules); §3.1–3.3 (PR rules, `--base main`).

## Reuse Candidates
- `scripts/pre-verify.sh` (existing 401/403 grep and error reporting) — keep the existing message format and extend it with the auth-unverified case.
- `src/gate/resolve_issue.py::resolve_gated_issue` — the gate whose exit status and skip result the wrapper consumes (made fail-closed in Task 2).

## Acceptance Criteria
- [ ] **Fail-closed:** when the gate or client exits non-zero for any reason, including the auth-unverified exit from Tasks 1 and 2 for the gateway's empty-but-unauthenticated response, `scripts/pre-verify.sh` exits non-zero and verification is not reported as skipped or passed.
- [ ] An auth-unverified failure is reported as an authentication failure, as 401/403 failures are today.
- [ ] The wrapper never skips verification merely because no 401/403 string appeared in stderr. A skip happens only on the gate's explicit successful skip outcome.
- [ ] A PR whose linked issue is "Ready for Verification" proceeds to verification through the wrapper.

## Test Requirements
- [ ] **Fail-closed test:** invoke `scripts/pre-verify.sh` with a stubbed gate/client that prints `tracker auth unverified` to stderr and exits non-zero, which simulates the gateway returning an empty `[]` for an unauthenticated request. Assert that the script exits non-zero and reports an authentication failure.
- [ ] **Fail-closed test:** invoke the script with a stubbed gate that exits non-zero with **no** 401/403 text in stderr. Assert that the script still exits non-zero, which shows that detection relies on the exit code and not on the grep.
- [ ] Test that a stubbed gate returning an explicit skip with exit 0 makes the script skip verification and exit 0.
- [ ] Test that a stubbed gate returning a "Ready for Verification" issue makes the script proceed to verification.
- [ ] Place the wrapper tests alongside the existing gate tests in `tests/gate/test_resolve_issue.py` (driving the script with `subprocess`), or in a new test module under `tests/gate/`, matching existing test layout. Confirm the location at implementation time.

## Verification Commands
- `pytest tests/gate` — all tests pass, including the wrapper fail-closed cases.

## Dependencies
- Depends on: Task 1 — Authenticate tracker calls with the service-account token via the gateway, and fail closed when authentication is unproven. Task 1 provides the auth-unverified exit and message.
- Depends on: Task 2 — Gate verification on a "Ready for Verification" linked issue, and fail closed on unproven empty results. Task 2 provides the gate's fail-closed exit and its explicit skip outcome.
