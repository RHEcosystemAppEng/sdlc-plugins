# Step 2 – Version Impact Analysis: CVE-2026-55123 (tokio < 1.42.0)

Source: the Step 2 lock-file results supplied in the TC-8020 mock (simulated `git show <tag>:Cargo.lock` output) plus the supportability matrix in security-matrix-mock.md. The fix threshold is 1.42.0.

## Version impact table

| Version | Stream | Backend tag | tokio | Affected? | In issue scope? | Notes |
|---------|--------|-------------|-------|-----------|-----------------|-------|
| RHTPA 2.1.0 | rhtpa-2.1 (2.1.x) | v0.3.8 | 1.40.0 | **YES** | No (cross-stream) | 1.40.0 < 1.42.0 |
| RHTPA 2.1.1 | rhtpa-2.1 (2.1.x) | v0.3.12 | 1.40.0 | **YES** | No (cross-stream) | 1.40.0 < 1.42.0 |
| RHTPA 2.2.0 | rhtpa-2.2 (2.2.x) | v0.4.5 | 1.41.1 | **YES** | Yes | 1.41.1 < 1.42.0 |
| RHTPA 2.2.1 | rhtpa-2.2 (2.2.x) | v0.4.8 | 1.41.1 | **YES** | Yes | 1.41.1 < 1.42.0 |
| RHTPA 2.2.2 | rhtpa-2.2 (2.2.x) | v0.4.8 (retag) | — | **YES** | Yes | same as 2.2.1 (backend retag of 2.2.1) |
| RHTPA 2.2.3 | rhtpa-2.2 (2.2.x) | v0.4.11 | not provided | UNVERIFIED | Yes | no tokio lock-file data supplied; needs `git show v0.4.11:Cargo.lock` |
| RHTPA 2.2.4 | rhtpa-2.2 (2.2.x) | v0.4.12 | not provided | UNVERIFIED | Yes | no tokio lock-file data supplied; needs `git show v0.4.12:Cargo.lock` |

Notes:
- Following the "do not fabricate data" rule, we have not assumed tokio versions for 2.2.3 and 2.2.4. The engineer must confirm them before Affects Versions is finalized.
- Development stream (Step 2.2): there is no unreleased Jira version data and no dev stream in the Version Streams table, so no dev-HEAD row is included.
- Dependency chain (Step 2.3.5): tokio is normally a direct dependency of the Rust backend workspace. This is not verified against Cargo.toml, so the task templates include both the direct and the transitive approaches.

## Cross-stream impact summary

| Stream | In scope of TC-8020? | Affected? | Own CVE Jira for CVE-2026-55123? | Action |
|--------|----------------------|-----------|-----------------------------------|--------|
| rhtpa-2.2 (2.2.x) | Yes | YES (2.2.0, 2.2.1, 2.2.2) | TC-8020 | Case B: standard remediation tasks (Depend) |
| rhtpa-2.1 (2.1.x) | No | YES (2.1.0, 2.1.1 — tokio 1.40.0 < 1.42.0) | **None** (Step 4 JQL returned no sibling) | Case A: cross-stream comment + **preemptive** tasks (Related, `security-preemptive`) |

## Step 2.5 – Upstream fix status

| Stream | Ecosystem | Repository | Upstream Branch | tokio at HEAD | Fixed? |
|--------|-----------|------------|-----------------|---------------|--------|
| 2.1.x | Cargo | backend (rhtpa-backend) | release/0.3.z | not provided | Not confirmed |
| 2.2.x | Cargo | backend (rhtpa-backend) | release/0.4.z | not provided | Not confirmed |

No fix has been confirmed upstream, so remediation uses the **upstream backport + downstream propagation** pair (2 tasks per stream) rather than the dependency-bump variant.

## Step 3 – Affects Versions correction (scoped to 2.2.x, proposed)

- Current: [RHTPA 2.2.0, RHTPA 2.2.1]
- Proposed: [RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2], plus 2.2.3 and 2.2.4 only if the engineer's lock-file checks show tokio < 1.42.0.
- RHTPA 2.1.0 and 2.1.1 are **not** added. They belong to stream 2.1.x, which is outside this issue's scope.
- Version IDs would come from `getJiraIssueTypeMetaWithFields` (TC, issue type 10024). None are hardcoded.
- Correction comment (with Comment Footnote; no ProdSec @mention because none is configured):
  > Corrected Affects Versions: [RHTPA 2.2.0, RHTPA 2.2.1] -> [RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2]. Based on lock file analysis at pinned commits from security-matrix.md (2.2.2 is a backend retag of 2.2.1). Scoped to stream 2.2.x per issue suffix.

## Steps 4–7

- **4.1 / 4.2 Siblings:** the JQL `project = TC AND labels = 'CVE-2026-55123' AND issuetype = 10024 AND key != TC-8020` returned no results. There is no same-stream duplicate and no companion issue for rhtpa-2.1.
- **4.3 Cross-CVE overlap:** skipped, because the Upstream Affected Component field is not in the Security Configuration.
- **4.4 Preemptive reconciliation:** no existing `security-preemptive` task with label CVE-2026-55123 was found for 2.2.x, so we proceed.
- **5 Lifecycle:** the product pages were not queried (eval). 2.1.x and 2.2.x are treated as supported streams per the Version Streams table.
- **6 Already fixed:** there are no resolved siblings, so it is not already fixed.
- **7 Concurrent triage:** skipped because the field is not configured.
- **7.5 Release Jira:** the release Epic/Task searches were not run. Proposed for 2.2.x: find or create "RHTPA 2.2.5 Release Tasks" (next patch after latest 2.2.4) and "RHTPA 2.2.5 CVE triage", with individual confirmation. Dedup (7.5.3) is skipped because the field is not configured. Preemptive 2.1.x tasks are **not** linked to release Jira (release orchestration applies only to non-preemptive tasks).
