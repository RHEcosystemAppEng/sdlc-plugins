# TC-8003 — Triage Outcome

## Decision: Close as Duplicate of TC-7999

| Item | Value |
|------|-------|
| Issue | TC-8003 (CVE-2026-31812, quinn-proto, [rhtpa-2.2]) |
| Canonical issue | TC-7999 (In Progress, same CVE, same stream 2.2.x) |
| Resolution | Duplicate |
| Remediation tasks created | **None.** Remediation belongs to TC-7999 |
| VEX Justification | Not set. VEX applies only to "Not a Bug / not affected" closures, and the product *is* affected |

## Rationale

1. **Same CVE, same stream, same component.** TC-7999 and TC-8003 both carry the `CVE-2026-31812` and `pscomponent:org/rhtpa-server` labels and the `[rhtpa-2.2]` suffix, which maps to stream 2.2.x. PSIRT creates one issue per stream, so a second issue for the same stream is a duplicate, not a companion tracker.
2. **Sibling is open.** TC-7999 is In Progress. Step 4.1 says that when a same-stream sibling is open or in progress, the current issue is closed as Duplicate.
3. **Version overlap confirmed by lock file analysis.** TC-8003 claims RHTPA 2.2.0, and TC-7999 already tracks RHTPA 2.2.0 and 2.2.1. At pinned tags, 2.2.0 ships quinn-proto 0.11.9 and 2.2.1 ships 0.11.12. Both are below the 0.11.14 fix threshold.
4. **Avoid duplicate remediation.** Creating remediation Tasks from TC-8003 would duplicate work already under way on TC-7999 for the same `release/0.4.z` upstream branch and Konflux repo.

## Version Impact Summary (for the audit trail)

| Version | quinn-proto | Affected |
|---------|-------------|----------|
| RHTPA 2.1.0 | 0.11.9 | YES (other stream) |
| RHTPA 2.1.1 | 0.11.9 | YES (other stream) |
| RHTPA 2.2.0 | 0.11.9 | YES |
| RHTPA 2.2.1 | 0.11.12 | YES |
| RHTPA 2.2.2 | 0.11.12 (same as 2.2.1, retag) | YES |
| RHTPA 2.2.3 | 0.11.14 | NO |
| RHTPA 2.2.4 | 0.11.14 | NO |

## Effect on the remaining steps

- **Step 3 (Affects Versions correction):** not applied to TC-8003 because the issue is being closed. The correct scoped set would be [RHTPA 2.2.0, 2.2.1, 2.2.2]. The gap (2.2.2) is raised on TC-7999 instead.
- **Steps 5–6 (Lifecycle, Already Fixed):** do not affect the outcome. No sibling is resolved as Done, so this is not an "already fixed" case. The duplicate closure comes first.
- **Step 7 (Concurrent triage):** skipped because the Upstream Affected Component field is not configured.
- **Steps 7.5 / 8 (Release Jira, Remediation):** no release Jira linking and no remediation Tasks for TC-8003. Case A, B, and C do not apply to a duplicate.

## Proposed Jira actions (each needs engineer confirmation; none were executed in this eval)

1. **TC-8003:** assign to the current user, then transition New -> Assigned (Step 0.8).
2. **TC-8003:** add the duplicate comment, with Comment Footnote:
   > Duplicate of TC-7999: same CVE (CVE-2026-31812) tracked for the same stream 2.2.x ([rhtpa-2.2]). Version impact analysis confirms overlap (RHTPA 2.2.0 is tracked on TC-7999). Lock file analysis also found RHTPA 2.2.2 (retag of 2.2.1, quinn-proto 0.11.12) affected, and stream 2.1.x (RHTPA 2.1.0/2.1.1, quinn-proto 0.11.9) affected with no companion issue. Both points are flagged on TC-7999.
3. **TC-8003:** link to TC-7999 (Duplicate/Related), after an idempotency check against existing `issuelinks`.
4. **TC-8003:** transition to Closed with resolution **Duplicate**, using a dynamically discovered transition ID.
5. **TC-8003:** add the `ai-cve-triaged` label.
6. **TC-8003:** post a summary comment containing the version impact table, the outcome (Duplicate of TC-7999, no remediation created), an @mention of the issue reporter (mandatory ADF mention node), and the Comment Footnote.
7. **TC-7999 (advisory, owned by another engineer):** comment, with Comment Footnote, recommending that RHTPA 2.2.2 be added to Affects Versions and noting the unaddressed 2.1.x impact for cross-stream (Case A) handling.

## Caveats

- The security matrix is 156 days stale (last updated 2026-06-28). Newer 2.2.x releases may exist. This does not change the duplicate decision, but TC-7999's triage should refresh the matrix.
- External CVE enrichment (MITRE/OSV), lifecycle lookup, development-stream HEAD, and upstream branch checks were not run because external calls are prohibited in this eval. The Jira description fix threshold (0.11.14) was used.
