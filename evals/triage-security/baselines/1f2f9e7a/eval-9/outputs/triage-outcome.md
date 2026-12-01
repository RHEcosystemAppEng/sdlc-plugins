# Triage Outcome: TC-8011 (CVE-2026-45678, webpack, [rhtpa-2.2])

## Decision

**Do NOT close TC-8011.** The existing webpack remediation from a related CVE does not cover this CVE. A new remediation task is required for the 2.2.x stream, bumping webpack to **>= 5.98.0** in rhtpa-ui. The final Case B confirmation depends on manual version-impact assessment, because npm is not in the matrix ecosystem mappings.

## Rationale

1. **Cross-CVE overlap (Step 4.3): related CVE found, but its fix does not cover this CVE.**
   - TC-8012 (CVE-2026-43210) has the same Upstream Affected Component (webpack), PS Component (pscomponent:org/rhtpa-ui), and Stream (rhtpa-2.2).
   - Its remediation task TC-8013 bumped webpack 5.95.0 to **5.96.1**.
   - CVE-2026-45678 requires **5.98.0**. Since 5.96.1 < 5.98.0, the existing bump still leaves webpack vulnerable.
   - So the "covering remediation" path (Related and Depend links, overlap comment, close recommendation) does **not** apply. The skill presents the "related CVEs exist but no covering remediation" table and continues to new remediation.

2. **No same-CVE duplicates or preemptive tasks** (Steps 4.1, 4.2, 4.4): nothing to dedup or reconcile.

3. **Already-fixed check (Step 6):** TC-8012 is resolved, but it is a different CVE and its fix is below the threshold. It is not evidence that TC-8011 is fixed.

4. **Step 7.5.3 dedup guard:** do not skip task creation because of TC-8013, even though it matches on the `webpack` component. Its version is insufficient and it is closed.

## Proposed Remediation (Step 8, Case B, scoped to 2.2.x), pending engineer confirmation

npm is a source-dependency ecosystem, so 2 tasks are proposed:
1. **Upstream: bump webpack to >= 5.98.0 in rhtpa-ui** on the 2.2.x upstream branch. If Step 2.5 cannot confirm a fix-available upstream path, this becomes a backport task.
2. **Downstream propagation**: pick up the bumped rhtpa-ui in the Konflux release repo `rhtpa-release.0.4.z`.

Each task gets a `Depend` link to TC-8011 and Blocks/Related links to the 2.2.x release Task (Step 7.5). As an optional traceability step, the engineer may add a `Related` link from TC-8011 to TC-8012, since both affect the same component. This is informational only and must not use a Depend link to TC-8013.

Case A check: no 2.1.x webpack data exists, and the issue is scoped to 2.2.x. Cross-stream impact cannot be assessed automatically.

## Caveats and Blockers Raised to the Engineer

- **Unsupported ecosystem for automated Step 2:** the 2.2.x security matrix maps only Cargo and RPM. There is no npm/`package-lock.json` mapping for rhtpa-ui and no webpack lock data. Per-version impact (2.2.0 through 2.2.4) and the Step 3 Affects Versions correction need **manual assessment**. No versions were invented. Affects Versions stays at RHTPA 2.2.0 until it is verified.
- **Stale matrix:** last updated 2026-06-28, about 156 days ago (threshold is 14 days). A refresh is recommended.
- **Missing config:** the Upstream Affected Component, PS Component, and Stream custom fields should be added to Security Configuration in CLAUDE.md. rhtpa-ui should be added to Source Repositories and the npm ecosystem mapping.
- **Due date 2026-08-15 has passed.** Prioritize accordingly.
- **No Jira mutations performed.** This was eval mode: no MCP calls, git show, or external APIs. Every proposed mutation would need explicit engineer confirmation, and any comment would include the triage-security Comment Footnote.
