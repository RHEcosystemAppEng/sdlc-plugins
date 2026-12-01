# Repository Impact Map — TC-9008: Gate release verification on a linked tracker issue

## Analysis context and documented decisions

- **Step 0 (Project Configuration):** Repository Registry, Jira Configuration (project key TC, Cloud ID, Feature issue type ID 10142), and Code Intelligence sections are all present. Validation passed.
- **Step 1 (Feature):** TC-9008, priority **Major** (id not available in the mock), fixVersions **empty** (unset). No "Documentation Considerations" section, so there are no documentation signals and no documentation task will be generated.
- **Step 1.5 (Parent link):** Feature has no parent. Running non-interactively, so the parent prompt was skipped and no parent link was created.
- **Step 2 (Figma):** No Figma URL in the arguments or the description. Design inspection skipped. The feature has no UI.
- **Step 2.5 (Issue types):** Jira is not reachable in this eval, so issue types could not be discovered. I applied the graceful-degradation path: no Epic-level type was confirmed, so tasks are created directly under the Feature, with Feature to Task "Incorporates" links. The `by-sub-feature` strategy from Hierarchy Configuration would apply if an Epic type were discovered. The suggested grouping is: Epic A, "Tracker authentication" (Task 1); Epic B, "Fail-closed verification gate" (Tasks 2 and 3).
- **Step 3 (Repository analysis):** `release-verifier` is not in the Repository Registry and has no Serena instance. Its structure comes from the Repository Structure table in the Feature description, and every file path below is taken from that table. The analysis found no `CONVENTIONS.md`, no `docs/testing-readiness.md` and no documentation files. As a result there is no convention enrichment, no testing tasks and no Documentation Updates. No eval infrastructure applies because no skill `SKILL.md` is modified.
- **Shared-artifact analysis:** No shared artifact (record, manifest, index or cache) is produced or consumed. Not applicable.
- **Fail-open risk analysis (Known Risks):** The Feature names a silent-success failure mode. The gateway returns HTTP 200 with an empty result for unauthenticated or under-privileged requests, so `search_issues` exits 0 with `[]`. `resolve_gated_issue` then returns `None` (skip), and the grep for 401/403 in `scripts/pre-verify.sh` never fires. This risk exists at three gate sites, and each one gets a code-level fail-closed acceptance criterion and test:
  1. `src/tracker/client.py::search_issues` (and `src/tracker/auth.py`): the source of the empty result.
  2. `src/gate/resolve_issue.py::resolve_gated_issue`: the skip site.
  3. `scripts/pre-verify.sh`: the wrapper's auth-failure detection, which keys only on 401/403 stderr.
  The Feature's suggested mitigation, "a live run after merge confirms the token works", is operational only. It is kept as a supplementary check and is **not** used as the coverage for this risk.

## Impact map

```
release-verifier:
  changes:
    - Authenticate tracker calls with the service-account token routed through the tracker API gateway, replacing the personal token (src/tracker/auth.py, src/tracker/client.py)
    - Make the tracker client fail closed when the gateway cannot be proven to have authenticated the request (an empty/200 response from an unauthenticated or under-privileged caller must raise/exit non-zero, not return [])
    - Look up the tracker issue linked to the pull request and run verification only when that issue is in "Ready for Verification"; log and skip otherwise (src/gate/resolve_issue.py)
    - Distinguish a proven-authenticated "no linked issue" skip from an unproven/degraded empty result in the gate, so the gate fails closed on the latter (src/gate/resolve_issue.py)
    - Make the pre-verify wrapper fail the run on any non-zero gate/client exit and on the explicit auth-unverified signal, instead of relying only on grepping stderr for 401/403 (scripts/pre-verify.sh)
    - Add tests that drive the degraded/empty-unauthenticated path and assert fail-closed outcomes (tests/tracker/test_client.py, tests/gate/test_resolve_issue.py)
```

## Excluded requirements

None. All three MVP requirements and all three acceptance criteria map to tasks:

| Requirement / AC | Task |
|---|---|
| Search the tracker for the issue linked to the PR | Task 2 |
| Verify only when the linked issue is "Ready for Verification", otherwise skip with a log | Task 2 |
| Authenticate with the service-account token via the gateway | Task 1 |
| AC: PRs linked to a "Ready for Verification" issue are verified | Task 2 (with Task 3 for the end-to-end wrapper) |
| AC: PRs with no linked issue are skipped | Task 2 (only when authentication is proven) |
| AC: Tracker calls use the service-account token through the gateway | Task 1 |
| Known Risk: an empty `[]` from an unauthenticated gateway is treated as a skip | Tasks 1, 2, 3 (fail-closed AC and test in each) |
| Known Risk: the wrapper reports auth failure only on a non-zero exit | Task 3 |

## Open points for the implementer (flagged, not blocking)

- The exact mechanism for proving that a gateway request was authenticated is not documented in the Feature. Candidates: an identity probe through the gateway that returns the service-account principal, or a gateway response header or field that identifies the authenticated principal. Task 1 asks the implementer to confirm which signal the gateway exposes, and to fail closed if no positive proof of authentication is available.

---

This comment was AI-generated by [sdlc-workflow/plan-feature](https://github.com/RHEcosystemAppEng/sdlc-plugins) v0.14.1.
