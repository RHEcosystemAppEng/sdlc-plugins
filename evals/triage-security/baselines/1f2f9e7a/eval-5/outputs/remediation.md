# Step 8 – Remediation: TC-8005 (CVE-2026-40215, openssl-libs)

## Pre-remediation steps (summary)

- **Step 4, duplicates and siblings:** The real flow runs JQL
  `project = TC AND issuetype = 10024 AND labels = CVE-2026-40215` to find same-stream
  duplicates and a 2.1.x companion such as `[rhtpa-2.1]`. Jira was not queried in this
  run, so no siblings are known. Step 4.3 is skipped because the Upstream Affected
  Component field is not configured.
- **Step 5, lifecycle:** 2.2.0 through 2.2.2 should be checked against
  https://access.example.com/product-life-cycle/rhtpa. No fetch was made, so they are
  assumed to be in support.
- **Step 6, already fixed:** No resolved siblings are known. Note that the 2.2.x stream
  itself already ships the fix from 2.2.3 (`v0.4.11`, openssl-libs 3.0.7-28.el9_4).
- **Step 7, concurrent triage:** Skipped because the Upstream Affected Component field
  is not configured.
- **Step 7.5, release Jira:** The real flow finds or creates the Epic
  "RHTPA 2.2.x Release Tasks" and the Task "RHTPA 2.2.x CVE triage", with the next 2.2.z
  version confirmed by the engineer. Cross-CVE dedup is not possible because the Upstream
  Affected Component field is not configured, so the stream is not dedup'd.

## Decision

- Supported versions affected in scope: **yes** (2.2.0, 2.2.1, 2.2.2).
- Scoped issue (2.2.x), and another stream (2.1.x) is also affected, so the outcome is
  **Case A** (cross-stream comment, plus a preemptive task if 2.1.x has no CVE Jira)
  followed by **Case B** for 2.2.x.
- Ecosystem RPM is a system package, so the remediation is **1 task** in the Konflux
  release repo.
- Origin is **explicit install**: openssl-libs is in rpms.lock.yaml. SBOM verification
  was skipped because cosign was not available.

> **Engineer note:** the latest 2.2.x release (2.2.4, `v0.4.12`) and 2.2.3 already ship
> openssl-libs 3.0.7-28.el9_4. The remediation below therefore mostly needs to confirm
> that the release repo's `main` lock still pins >= 3.0.7-28.el9_4 and that the next
> 2.2.z build carries it. Affected 2.2.0 through 2.2.2 users need to upgrade to
> 2.2.3 or later. Confirm whether to create the task or close it out with a comment
> saying the fix already shipped in 2.2.3.

---

## Remediation Task (Case B, stream 2.2.x)

**Summary:** `Remediate CVE-2026-40215: update openssl-libs to 3.0.7-28.el9_4 (2.2.x)`
**Issue type:** Task
**Project:** TC
**Labels:** `ai-generated-jira`, `Security`, `CVE-2026-40215`
**Security level:** copied from TC-8005's security level, if one is set
**Priority:** prompted from the engineer (the CLAUDE.md default priority is none)
**Links:** TC-8005 → task (`Depend`). Task → release Task "RHTPA 2.2.x CVE triage" (`Blocks`). Release Task → TC-8005 (`Related`).

### Description

```
## Repository

rhtpa-release.0.4.z

## Target Branch

main

## Description

Remediate CVE-2026-40215: update openssl-libs to 3.0.7-28.el9_4.

openssl-libs versions before 3.0.7-28.el9_4 contain a buffer over-read in
X509_verify_cert() (Subject Alternative Name extension length not bounds-checked).
CVSS 7.1 (High).

Affected versions (stream 2.2.x, from rpms.lock.yaml at pinned tags):
- RHTPA 2.2.0 (v0.4.5): openssl-libs 3.0.7-25.el9_3
- RHTPA 2.2.1 (v0.4.8): openssl-libs 3.0.7-27.el9_4
- RHTPA 2.2.2 (v0.4.8, retag of 2.2.1): openssl-libs 3.0.7-27.el9_4
Not affected: RHTPA 2.2.3 (v0.4.11) and 2.2.4 (v0.4.12) ship 3.0.7-28.el9_4.

Advisory: https://access.redhat.com/errata/RHSA-2026:4021
CVE record: https://www.cve.org/CVERecord?id=CVE-2026-40215

## Implementation Notes

- Package origin: explicit install (openssl-libs is listed in rpms.lock.yaml).
  SBOM verification was skipped (cosign not available); classification is based on
  rpms.lock.yaml only.
- Update the package version in Dockerfile (dnf install command or package spec) /
  rpms.in.yaml so openssl-libs resolves to >= 3.0.7-28.el9_4
- If lock file exists: regenerate rpms.lock.yaml
- The latest release tag v0.4.12 already pins 3.0.7-28.el9_4. Verify main still
  resolves to >= 3.0.7-28.el9_4 and that no rollback was introduced; if it does,
  the remaining work is ensuring the next 2.2.z build is released with it.

## Acceptance Criteria

- [ ] openssl-libs is >= 3.0.7-28.el9_4
- [ ] Konflux rebuild triggers new container image

## Test Requirements

- [ ] Container image builds successfully

## Dependencies

- Depends on: TC-8005 (parent tracking issue)
```

No Coordination Guidance subsection is included because the Source Repositories table
has no Deployment Context column. Not a dev dependency, so no `dev-dependency` label.

After creation, post a description digest comment on the new task before adding any
links or other comments:
`[sdlc-workflow] Description digest: <sha256 from scripts/sha256-digest.py>`.

---

## Case A – Cross-stream impact (2.1.x)

Proposed comment on TC-8005, ending with the Comment Footnote:

```
Cross-stream impact: openssl-libs < 3.0.7-28.el9_4 also affects stream(s) 2.1.x
(RHTPA 2.1.0, 2.1.1 — openssl-libs 3.0.7-24.el9 in rpms.lock.yaml at v0.3.8 / v0.3.12)
based on lock file analysis. These streams are tracked by companion issues (see Related
links) or may require separate PSIRT triage.

---
This comment was AI-generated by sdlc-workflow/triage-security v0.14.1.
```

If Step 4 finds no `[rhtpa-2.1]` CVE-2026-40215 Jira, create a preemptive task in
`rhtpa-release.0.3.z`:
- Summary: `Remediate CVE-2026-40215: update openssl-libs to 3.0.7-28.el9_4 (2.1.x)`
- Labels: `ai-generated-jira`, `Security`, `CVE-2026-40215`, `security-preemptive`
- Link: `Related` to TC-8005 (not `Depend`). It is not linked to the 2.2.x release Task.
- The description uses the same explicit-install template as above, with these changes:
  - Prefix: "> **Preemptive remediation**: This task was created proactively from
    cross-stream impact analysis of TC-8005 (stream 2.2.x). No stream-specific CVE Jira
    exists yet for this stream..."
  - Affected versions: 2.1.0 and 2.1.1 (3.0.7-24.el9). Neither 2.1.x release ships the fix.
- Then post a comment on TC-8005 listing the preemptive task.

## Pre-creation checklist

- [x] Task count: 1 per stream (RPM system package)
- [x] Cross-stream coverage: 2.1.x is covered by a preemptive task or an existing sibling
- [x] Link types: Depend (2.2.x task), Related (2.1.x preemptive), Blocks (to release Task)
- [x] Preemptive label on the 2.1.x task only
- [x] Coordination guidance omitted (no Deployment Context column)
- [x] Release Jira linking: only the non-preemptive 2.2.x task links to the release Task
- [x] Dedup: not applicable (no Upstream Affected Component field)

## Post-triage

- Add the label `ai-cve-triaged` to TC-8005.
- Post a summary comment covering the impact table, the Affects Versions correction
  (2.0.0 → 2.2.0, 2.2.1, 2.2.2), the task keys, and the release Epic and Task keys. It
  must @mention the reporter and end with the Comment Footnote.
- Transition TC-8005 to In Progress, unless it is already Assigned or later.
