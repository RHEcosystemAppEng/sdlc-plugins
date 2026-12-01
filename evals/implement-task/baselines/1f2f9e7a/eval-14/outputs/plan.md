# Implementation Plan: Eval coverage for the Container Images CPE requirement

Simulation only. I made no Jira calls, ran no external services, and changed no repository files. I read repository files only to understand the existing code (Step 4).

## Step 0: Project Configuration
CLAUDE.md has the Repository Registry (sdlc-plugins, `./`), the Jira Configuration (project key TC, Cloud ID, Feature issue type ID 10142) and the Code Intelligence section (no Serena instances). The check passes.

## Steps 0.5 to 3: Jira (simulated)
- **Step 1, parse the task.** Repository is `sdlc-plugins` and Target Branch is `main`. There is no Target PR and no Bookend Type, so the mode is **default**. All required sections are present.
- **Step 1.5, digest check.** Skipped. There are no Jira comments in this simulation, so no digest was found and the run would only log a warning.
- **Step 2, dependencies.** None.
- **Step 3, assign and transition.** Skipped in this simulation. A real run would assign the issue to the current user and move it to In Progress.

## Step 4: Understand the code
- File to modify: `evals/setup/evals.json` (`skill_name: "setup"`). Each entry in `evals` has `id`, `prompt`, `expected_output`, `files` and `assertions`. Assertions are natural-language strings that each check one thing.
- Related existing coverage: eval **id 7** (security matrix population) already uses the fixture `files/security-matrix-image-identity.md`. That fixture has separate 2.1.0 `api-rhel9` and `api-rhel10` rows that share the CPE `cpe:2.3:a:example:trustify_api:2.1.0:*:*:*:*:*:*:*`. Its `expected_output` says: "The CPE may be shared across platforms when it identifies the same product version; do not invent platform-specific CPEs." One assertion already says "...retain the fixture's trustify_api:2.1.0 CPE on both api-rhel9 and api-rhel10 rows without requiring CPE uniqueness across platforms...".
- CONVENTIONS.md applies:
  - Fixture files need a header comment. The fixture already has a `SYNTHETIC TEST DATA` header.
  - CI checks are `uvx skillsaw`, `claude plugin validate plugins/sdlc-workflow`, and pytest. Pytest is only needed when `scripts/` changes.
- Conventions found in sibling evals:
  - Each assertion checks one specific value and names the output file.
  - Assertions quote fixture values exactly.
  - Assertions state explicitly which constraints do not apply (for example "without requiring CPE uniqueness").

## Step 6/7: Check the proposed assertion against the requirement and the fixture

| Source | What it says |
|---|---|
| Description | Add eval coverage for the CPE requirement in a Container Images table |
| Acceptance Criteria | "Every image row includes a non-empty CPE value." Presence only. Nothing about uniqueness. |
| Supplied fixture | Both 2.1.0 rows (`api-rhel9`, `api-rhel10`) have the **same** CPE `cpe:2.3:a:example:trustify_api:2.1.0:*:*:*:*:*:*:*` |
| Test Requirements (proposed assertion) | "Every image row has a CPE, **and every CPE value is unique across all rows**." |

**Conflict.** The uniqueness clause adds a rule that neither the Acceptance Criteria nor the Description states. It also contradicts the supplied fixture: two rows share one CPE because they are the same product version on different platforms. If we added the assertion as written, a correct output that copies the fixture would fail. It would also push the skill under test to invent platform-specific CPEs, which eval 7's expected_output explicitly forbids.

**Resolution (following the skill's "Eval assertion/fixture consistency" rule).** The Acceptance Criteria and the fixture are the authority. I would:
- keep the fixture and the Acceptance Criteria as they are;
- correct the assertion by removing the uniqueness clause and stating that a repeated CPE is allowed.

Corrected assertion, to be appended to the `assertions` array of eval id 7 in `evals/setup/evals.json` (the existing Setup eval case that uses this fixture):

```json
"Every Container Images row in outputs/security-matrix-review.md has a non-empty CPE value; the 2.1.0 api-rhel9 and api-rhel10 rows both carry the fixture's cpe:2.3:a:example:trustify_api:2.1.0:*:*:*:*:*:*:* value, and a CPE repeated across rows is accepted (CPE uniqueness is not required)"
```

Other details of the change:
- The 2.1.1 `api-rhel10` row is blocked in eval 7 because of the revision mismatch. It is still a Container Images row and still needs a non-empty CPE, which the fixture supplies. The assertion therefore covers all rows.
- No new eval case is needed. This is the only Setup case that produces a Container Images table from populated image evidence.
- `expected_output` stays as it is. It already says shared CPEs are acceptable.
- The rewording would be recorded as a deviation from the Test Requirements in the PR description and in the Jira comment.

Alternative: if the user meant to require uniqueness, the Acceptance Criteria would need to say so and the fixture would need distinct CPEs. That is a contract change, so I would ask the user rather than make it silently. Nothing in the task or the existing eval suggests uniqueness is intended, so the plan goes ahead with the corrected assertion.

## Step 8: Acceptance Criteria
- "Every image row includes a non-empty CPE value." The corrected assertion checks this directly and the fixture satisfies it. **Met.**

## Step 9: Self-verification (planned)
1. **Scope containment.** PASS. Only `evals/setup/evals.json` changes.
3. **Sensitive patterns.** PASS. The fixture data is synthetic.
8. **Eval coverage.** Not triggered. No SKILL.md is modified.
10. **Cross-section references.** PASS. The fixture path `files/security-matrix-image-identity.md` exists, and the CPE value matches the fixture exactly.
14. **CI checks.** Would run `uvx skillsaw` and `claude plugin validate plugins/sdlc-workflow`. Would also confirm the JSON is valid with `python3 -m json.tool evals/setup/evals.json`. Pytest is not required because `scripts/` is unchanged.

## Step 10: Commit and PR (not executed)
```
git checkout main && git pull && git checkout -b <TASK-ID>
git commit --trailer="Assisted-by: Claude Code (Claude Opus 5.5)" -m "test(setup): add CPE presence assertion for Container Images rows

Asserts every image row has a non-empty CPE. The uniqueness clause from the
task's Test Requirements was dropped: the acceptance criteria require only
presence, and the supplied fixture legitimately repeats the 2.1.0 CPE across
api-rhel9 and api-rhel10.

Implements <TASK-ID>"
gh pr create --base main ...
```
The PR description would include `Implements [<TASK-ID>](<webUrl>)` and would note the assertion deviation.

## Step 11: Jira (not executed)
- Set `customfield_10875` to the PR URL in ADF format.
- Add a comment with the PR link, a summary, and the deviation: the uniqueness constraint was removed because it conflicts with the Acceptance Criteria and the fixture. The comment ends with the implement-task footnote.
- Transition the issue to In Review.
