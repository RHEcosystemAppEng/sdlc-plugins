# Triage Outcome: TC-8010 (CVE-2026-44492, axios, [rhtpa-2.2])

## Decision

**No new remediation tasks. The CVE is covered by existing remediation task TC-8009 (from CVE-2026-42035 / TC-8008).**

Recommendation: close TC-8010 as covered by TC-8009, after engineer confirmation. Step 4.3 found that TC-8009 bumps axios 1.7.4 → **1.9.0**, which meets or exceeds this CVE's fix threshold of **1.8.2**. Both issues share the same Upstream Affected Component (axios), PS Component (`pscomponent:org/rhtpa-ui`) and Stream (`rhtpa-2.2`).

## Rationale

1. CVE-2026-44492 affects axios < 1.8.2 and is fixed in 1.8.2.
2. TC-8008 (CVE-2026-42035, same component and stream) has a `Depend`-linked remediation Task TC-8009 that bumps axios to 1.9.0.
3. 1.9.0 >= 1.8.2, so completing TC-8009 also fixes CVE-2026-44492. A second bump task for the same library in the same stream would duplicate work and could conflict.
4. TC-8008's own threshold (>= 1.8.0) would **not** be enough for this CVE on its own. Coverage comes from TC-8009's actual bump target (1.9.0), which is the value Step 4.3 compares.

## Proposed Jira mutations (each needs explicit confirmation; none executed)

| # | Step | Mutation |
|---|------|----------|
| 1 | 0.8 | Assign TC-8010 to the current user. Transition New → Assigned. |
| 2 | 4.3a | Create a **Related** link TC-8010 ↔ TC-8008 (none exists). |
| 3 | 4.3b | Create a **Depend** link TC-8010 → TC-8009 (none exists). |
| 4 | 4.3c | Post the cross-CVE overlap comment on TC-8010 (with the Comment Footnote; no ProdSec @mention because none is configured). |
| 5 | Post-triage | Add label `ai-cve-triaged` to TC-8010. |
| 6 | Post-triage | Post the summary comment: overlap finding, links, outcome, no new tasks created, dedup result (covered by TC-8009), @mention of the TC-8010 reporter, Comment Footnote. |
| 7 | Close (on confirmation) | Close TC-8010 as covered by TC-8009. Because TC-8009 is still **In Progress**, the engineer may prefer to keep TC-8010 open and move it with TC-8009 (Depend link) rather than close it immediately. The product does still ship vulnerable axios until TC-8009 lands, so "Not a Bug" / VEX "not affected" does **not** apply. |

## Effect on later steps

- **Step 3 (Affects Versions):** no correction. There is no npm lock-file evidence for 2.2.x, so PSIRT's RHTPA 2.2.0 stays as is.
- **Step 5 (Lifecycle):** not evaluated. No lifecycle page was fetched.
- **Step 6 (Already fixed):** not already fixed. The covering task is still In Progress.
- **Step 7 (Concurrent triage):** TC-8008 is In Progress on the same component, but its remediation already exists and covers this CVE. That is overlap, not a concurrent-triage race.
- **Step 7.5.3 (Cross-CVE dedup):** consistent with the above. The existing remediation covers axios in rhtpa-2.2, so the stream is marked dedup'd and the CVE is linked to the existing task.
- **Step 8:** no Case A/B/C task creation. Case C (Not a Bug) does not apply because the stream ships a vulnerable axios (1.7.4 per TC-8009) until the bump merges.

## Caveats and configuration gaps

- The mock CLAUDE.md lacks the Upstream Affected Component, PS Component and Stream custom field entries. Without them a real run would **skip** Step 4.3. Add `customfield_10632`, `customfield_10669` and `customfield_10832` to Security Configuration.
- The security matrix has no npm / `rhtpa-ui` Ecosystem Mapping, so automated version impact analysis for axios is unsupported. Version impact needs manual assessment. The overlap decision relies on Jira data (TC-8009's bump target), not on lock-file evidence.
- The security matrix is 156 days stale (Last-Updated 2026-06-28). A refresh is recommended.
- The external CVE databases (MITRE, OSV) were not queried, so the fix threshold 1.8.2 comes from the Jira description only (reduced confidence).
- The due date 2026-08-01 has already passed. Prioritize completing TC-8009.
- The engineer should confirm that TC-8009's merged change really lands axios >= 1.8.2 (for example, check the lock file after merge) before final closure or verification.
