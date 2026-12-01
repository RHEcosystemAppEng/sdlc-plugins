# Steps 4–8 – Remediation and Post-Triage Summary: TC-8001

## Steps 4–7 (simulated, no Jira calls)

| Step | Result |
|---|---|
| 4 / 4.1–4.2 Sibling check | JQL `project = TC AND labels = 'CVE-2026-31812' AND issuetype = 10024 AND key != TC-8001` was not executed (no Jira access in this eval). No sibling data was provided, so the simulation assumes **no same-stream duplicate** and **no 2.1.x companion issue**. |
| 4.3 Cross-CVE overlap | Skipped. The Upstream Affected Component / PS Component / Stream fields are not configured. |
| 4.4 Preemptive reconciliation | No existing `security-preemptive` task for CVE-2026-31812 (rhtpa-2.2) was provided. Proceeding. |
| 5 Lifecycle | The product pages were not fetched (no external calls). The simulation assumes 2.1.x and 2.2.x are supported, because both are configured Version Streams. |
| 6 Already fixed | No resolved siblings. However, the version impact table shows that the fix **already shipped in RHTPA 2.2.3** (quinn-proto 0.11.14). |
| 7 Concurrent triage | Skipped. The Upstream Affected Component field is not configured. |
| 7.5 Release Jira | No non-preemptive remediation tasks are proposed for 2.2.x (see below), so no release Epic or Task is needed for 2.2.x. Preemptive 2.1.x tasks are not linked to release Jira. 7.5.3 dedup is skipped because the field is not configured. |

## Step 8 – Remediation decision

The issue is **scoped** (2.2.x), and the in-scope versions 2.2.0, 2.2.1 and 2.2.2 are affected. Stream 2.1.x is also affected, which triggers **Case A**.

### In-scope stream 2.2.x (Case B evaluation)
- Ecosystem: Cargo, a source dependency.
- Step 2.5: `release/0.4.z` already ships quinn-proto 0.11.14. That version was released in **RHTPA 2.2.3** (`v0.4.11`) and RHTPA 2.2.4 (`v0.4.12`).
- **Recommendation:** Do not create new 2.2.x remediation tasks. A dependency bump and a downstream propagation would both be no-ops, because the Konflux release repo `rhtpa-release.0.4.z` already pins `v0.4.11` and later. The remediation for 2.2.x is "fixed in RHTPA 2.2.3". The engineer should confirm. If they prefer the strict Case B template, they would create the dependency-bump plus downstream-propagation pair for 2.2.x, linked with Depend.

### Cross-stream 2.1.x (Case A, preemptive)
Cross-stream impact comment:
> Cross-stream impact: quinn-proto < 0.11.14 also affects stream 2.1.x (RHTPA 2.1.0, 2.1.1 ship quinn-proto 0.11.9) based on lock file analysis. This stream is tracked by companion issues (see Related links) or may require separate PSIRT triage.

There is no 2.1.x CVE Jira (assumed), and `release/0.3.z` is not fixed. That calls for two preemptive tasks: an upstream backport plus a downstream propagation.

| # | Proposed summary | Labels | Links |
|---|---|---|---|
| 1 | Remediate CVE-2026-31812: bump quinn-proto to 0.11.14 (rhtpa-2.1) | ai-generated-jira, Security, CVE-2026-31812, security-preemptive | Related → TC-8001 |
| 2 | Propagate CVE-2026-31812 fix: update rhtpa-backend ref in rhtpa-release.0.3.z (rhtpa-2.1) | ai-generated-jira, Security, CVE-2026-31812, security-preemptive | Related → TC-8001; Blocked by #1 |

- Repository: rhtpa-backend (`backend`). Target branch: `release/0.3.z`. Source commits: `v0.3.8`, `v0.3.12`.
- The dependency type is unverified (direct vs transitive could not be determined from the mock data). The task notes the two-tier approach: bump the direct dependency (e.g., quinn) first, and pin quinn-proto as a fallback.
- No Coordination Guidance subsection is added, because the Deployment Context column is absent.
- Each task gets the parent Vulnerability's security level (if any) and a description digest comment before its links.
- Task keys below are placeholders (`<TASK-1>`, `<TASK-2>`) because no Jira issues were created in this eval.

### Pre-creation checklist
- [x] Task count per stream: Cargo gives 2 tasks for 2.1.x. 2.2.x is already fixed in a release (no new tasks, pending engineer confirmation).
- [x] Cross-stream coverage: 2.1.x is covered by preemptive tasks.
- [x] Link types: Related for preemptive tasks to TC-8001, Blocks for upstream to downstream.
- [x] Preemptive labels: `security-preemptive` on both 2.1.x tasks.
- [x] Coordination guidance: not applicable (no Deployment Context column).
- [x] Release Jira linking: not applicable (no non-preemptive tasks).
- [x] Dedup consistency: not applicable (dedup skipped).

### Post-triage label
Add `ai-cve-triaged` to TC-8001.

---

## Post-triage summary comment to post on TC-8001

---

**Triage summary for CVE-2026-31812 (quinn-proto < 0.11.14, fixed in 0.11.14)**

**Version impact** (lock file analysis at pinned commits from security-matrix.md):

| Stream | Version | quinn-proto | Affected? | Notes |
|--------|---------|-------------|-----------|-------|
| 2.1.x | RHTPA 2.1.0 | 0.11.9 | YES | Outside issue scope |
| 2.1.x | RHTPA 2.1.1 | 0.11.9 | YES | Outside issue scope |
| 2.2.x | RHTPA 2.2.0 | 0.11.9 | YES | |
| 2.2.x | RHTPA 2.2.1 | 0.11.12 | YES | |
| 2.2.x | RHTPA 2.2.2 | 0.11.12 | YES | Same as 2.2.1 (retag) |
| 2.2.x | RHTPA 2.2.3 | 0.11.14 | NO | |
| 2.2.x | RHTPA 2.2.4 | 0.11.14 | NO | |

**Affects Versions correction:** [RHTPA 2.0.0] → [RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2]. Scoped to stream 2.2.x per the `[rhtpa-2.2]` suffix.

**Outcome:** Affected (stream 2.2.x). The fix is already shipped in RHTPA 2.2.3 and later (backend `v0.4.11` / `release/0.4.z` carries quinn-proto 0.11.14), so no new 2.2.x remediation tasks were created.

**Cross-stream impact:** Stream 2.1.x (RHTPA 2.1.0, 2.1.1) is also affected. Preemptive remediation tasks were created for streams without CVE Jiras:
- rhtpa-2.1: `<TASK-1>`, upstream backport: bump quinn-proto to 0.11.14 on `release/0.3.z` (security-preemptive)
- rhtpa-2.1: `<TASK-2>`, downstream propagation: update the rhtpa-backend ref in rhtpa-release.0.3.z, blocked by `<TASK-1>` (security-preemptive)

These tasks use the "Related" link type. When PSIRT creates a 2.1.x CVE Jira, Step 4.4 reconciliation will link them and remove the preemptive label.

**Release Jira:** None created. There are no non-preemptive remediation tasks.
**Dedup:** Not applicable. The Upstream Affected Component field is not configured.

Note: the issue due date (2026-07-15) has passed.

@psirt-analyst, for your awareness: triage is complete and Affects Versions were corrected as described above.

---

This comment was AI-generated by [sdlc-workflow/triage-security](https://github.com/RHEcosystemAppEng/sdlc-plugins) v0.14.1.

## ADF mention and footnote nodes (as included in the posted comment)

```json
{ "type": "paragraph", "content": [
  { "type": "mention", "attrs": { "id": "557058:psirt-analyst-mock-id", "text": "@psirt-analyst" } },
  { "type": "text", "text": " — for your awareness: triage complete; Affects Versions corrected as above." } ] },
{ "type": "rule" },
{ "type": "paragraph", "content": [
  { "type": "text", "text": "This comment was AI-generated by " },
  { "type": "text", "text": "sdlc-workflow/triage-security", "marks": [ { "type": "link", "attrs": { "href": "https://github.com/RHEcosystemAppEng/sdlc-plugins" } } ] },
  { "type": "text", "text": " v0.14.1." } ] }
```
