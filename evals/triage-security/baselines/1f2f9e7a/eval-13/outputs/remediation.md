# Step 8 – Remediation: TC-8001 (CVE-2026-31812, quinn-proto < 0.11.14)

## Decision

| Question | Answer |
|----------|--------|
| Any supported versions affected? | Yes: 2.1.0, 2.1.1, 2.2.0, 2.2.1, 2.2.2 |
| Issue scoped? | Yes: `[rhtpa-2.2]` maps to stream 2.2.x |
| Other streams affected? | Yes: 2.1.x. **Case A** applies (cross-stream comment plus preemptive tasks), together with **Case B** for 2.2.x |
| Ecosystem category | Cargo, a source dependency: 2 tasks per stream |
| 2.2.x variant | Fix available upstream (`release/0.4.z` already ships 0.11.14 in v0.4.11 and v0.4.12): **dependency bump + downstream propagation** |
| 2.1.x variant | Fix not available upstream (`release/0.3.z` latest = 0.11.9): **upstream backport + downstream propagation**, using the **preemptive** variant because 2.1.x has no CVE Jira of its own |
| Release Jira (Step 7.5) | 2.2.x: proposed "RHTPA 2.2.5 Release Tasks" Epic and "RHTPA 2.2.5 CVE triage" Task (placeholders `<release-epic-key>` and `<release-task-key>` until created). 2.1.x preemptive tasks are not linked to release Jira |
| Dedup (7.5.3) | Skipped (Upstream Affected Component field not configured) |
| Concurrent triage label | Not applied (Step 7 skipped) |
| Coordination Guidance | Left out. The Deployment Context column is absent from Source Repositories (backward compatibility) |
| Security level | Copy TC-8001's `security` level ({id, name}), read live with `jira.get_issue`, into every `create_issue`. The mock issue shows no security level. If it is truly null, leave the argument out |
| Priority / fixVersion | Prompt the engineer (`Prompt for priority: true`, `Prompt for fixVersion: true`; no default priority). Production dependency, so no `dev-dependency` label and no Normal override |

Engineer note on 2.2.x: released 2.2.3 and 2.2.4 already ship quinn-proto 0.11.14. The 2.2.x tasks below follow the skill's Case B rules (the in-scope versions 2.2.0–2.2.2 are affected). At the confirmation gate the engineer may decide the dependency-bump task only needs to confirm `release/0.4.z` HEAD is >= 0.11.14, and that the shipped fix in 2.2.3 or later is enough.

### Pre-creation checklist
- [x] Task count per stream: 2 for 2.2.x and 2 for 2.1.x (Cargo is a source dependency)
- [x] Cross-stream coverage: 2.1.x has no sibling CVE Jira, so preemptive tasks are planned
- [x] Link types: Depend (TC-8001 → 2.2.x tasks), Related (TC-8001 → 2.1.x preemptive tasks), Blocks (upstream/bump → downstream within each stream)
- [x] Preemptive labels: 2.1.x tasks carry `security-preemptive`
- [x] Coordination guidance: not applicable (no Deployment Context column)
- [x] Release Jira linking: 2.2.x non-preemptive tasks Block the release Task, and TC-8001 is Related to the release Task
- [x] Dedup consistency: not applicable

---

## Execution Order (after engineer confirmation)

The order follows the skill: Case A comes before Case B. For every task, the description digest comment is posted **immediately after creation and before any link or other comment** on that task.

1. Case A step 1: post the cross-stream impact comment on TC-8001.
2. Case A steps 3–4: create preemptive Task P1 (2.1.x upstream backport), then **digest comment on P1**, then link `Related` TC-8001 → P1.
3. Create preemptive Task P2 (2.1.x downstream propagation), then **digest comment on P2**, then link `Related` TC-8001 → P2, then link `Blocks` P1 → P2.
4. Case A step 5: post the preemptive task list comment on TC-8001.
5. Step 7.5: create the Release Epic "RHTPA 2.2.5 Release Tasks", then post its digest comment. Create the Release Task "RHTPA 2.2.5 CVE triage" (parent = Epic), then post its digest comment. Each needs its own confirmation.
6. Case B: create Task R1 (2.2.x dependency bump), then **digest comment on R1**, then link `Depend` TC-8001 → R1, then link `Blocks` R1 → release Task.
7. Create Task R2 (2.2.x downstream propagation), then **digest comment on R2**, then link `Depend` TC-8001 → R2, then link `Blocks` R1 → R2, then link `Blocks` R2 → release Task.
8. Link `Related` release Task → TC-8001.
9. Transition TC-8001 to In Progress, unless it is already `Assigned` (indeterminate category) or later, in which case skip. Assignment was already done in Step 0.8.
10. Post the remediation task list comment on TC-8001.
11. Post-triage: add the `ai-cve-triaged` label to TC-8001 and post the summary comment (reporter @mention and footnote).

---

## Task R1 – 2.2.x dependency bump (standard, Case B)

```
create_issue(
  projectKey: "TC",
  issueTypeName: "Task",
  summary: "Remediate CVE-2026-31812: update quinn-proto to 0.11.14 (2.2.x)",
  description: <below>,
  labels: ["ai-generated-jira", "Security", "CVE-2026-31812"],
  security: <TC-8001 security level, omitted if null>
)
```

```markdown
## Repository

rhtpa-backend

## Target Branch

release/0.4.z

## Description

Remediate CVE-2026-31812: bump quinn-proto to 0.11.14 via dependency update.
The vulnerable dependency (quinn-proto < 0.11.14) is already fixed upstream —
a package manager update is sufficient.

quinn-proto before 0.11.14 lets a remote attacker cause a panic (denial of
service) by sending a QUIC STREAMS frame that requests an excessive number of
streams.

Affected versions: RHTPA 2.2.0 (quinn-proto 0.11.9), RHTPA 2.2.1 (0.11.12), RHTPA 2.2.2 (same as 2.2.1, retag)
Source commit(s): backend v0.4.5 (2.2.0), v0.4.8 (2.2.1, 2.2.2)
Already fixed in: RHTPA 2.2.3 (backend v0.4.11) and 2.2.4 (backend v0.4.12), both shipping quinn-proto 0.11.14

Upstream fix: https://github.com/quinn-rs/quinn/pull/2048
Advisory: https://github.com/advisories/GHSA-2026-qp73-x4mq

## Implementation Notes

- Target branch: release/0.4.z
- **Dependency type**: undetermined during triage (Cargo.toml not inspected) — verify whether quinn-proto is a direct dependency or transitive (e.g., via quinn) before choosing the update command
- **Remediation action**: run the appropriate package manager update command:
  - **Cargo**: `cargo update -p quinn-proto` to pull in the latest compatible version
- If the update pulls a version that still falls within the affected range,
  pin explicitly: `cargo add quinn-proto@0.11.14`
- Verify the lock file reflects >= 0.11.14 after the update
- Release tags v0.4.11 and v0.4.12 already ship 0.11.14; if release/0.4.z HEAD
  already resolves quinn-proto >= 0.11.14, document that and no lock file change is needed
- If the vulnerable dependency is dev-only or build-only, the remediation priority
  is Normal regardless of CVE severity. Add `dev-dependency` label to the task.

## Acceptance Criteria

- [ ] quinn-proto dependency is >= 0.11.14
- [ ] Lock file updated via package manager (not manual edit)
- [ ] No other dependency conflicts introduced
- [ ] Existing tests pass

## Test Requirements

- [ ] Existing test suite passes with the updated dependency

## Dependencies

- Depends on: TC-8001 (parent tracking issue)
```

**Description digest comment for R1 (immediately after creation, before any link or comment):**
1. Re-fetch the stored description from Jira. Do not hash the string passed to `create_issue`, because Jira normalizes content when it stores it:
   `jira.get_issue(<R1-key>, fields=["description"])`
2. Write the returned description exactly as received to a temp file, e.g. `/tmp/task-desc-R1.md`. This is markdown via MCP, or ADF JSON via the REST fallback.
3. Compute the digest with the tool, not by hand:
   `python3 scripts/sha256-digest.py /tmp/task-desc-R1.md`
   Check that the exit code is 0. The output is a format-tagged digest: `sha256-md:<64 lowercase hex chars>` for MCP markdown, or `sha256-adf:<64 hex>` for REST ADF.
4. Post it as a standalone ADF comment whose body is exactly one line: the marker followed by the full tagged digest. Keep the tag, do not abbreviate, add no extra text, and do not append the footnote. The digest comment is separate from the skill's standard footnoted comments.
   ```
   jira.add_comment(<R1-key>, {
     "type": "doc", "version": 1,
     "content": [{ "type": "paragraph", "content": [
       { "type": "text", "text": "[sdlc-workflow] Description digest: <tagged digest output from step 3>" }
     ]}]
   })
   ```
   The value comes from the actual script output at runtime. No placeholder or example hash is ever posted.
5. Only after that: create links `Depend` (inward TC-8001, outward R1) and `Blocks` (inward R1, outward `<release-task-key>`).

---

## Task R2 – 2.2.x downstream propagation (standard, Case B)

```
create_issue(
  projectKey: "TC",
  issueTypeName: "Task",
  summary: "Propagate CVE-2026-31812 fix: update rhtpa-backend ref in rhtpa-release.0.4.z (2.2.x)",
  description: <below>,
  labels: ["ai-generated-jira", "Security", "CVE-2026-31812"],
  security: <TC-8001 security level, omitted if null>
)
```

```markdown
## Repository

rhtpa-release.0.4.z

## Target Branch

main

## Description

Update rhtpa-backend reference in rhtpa-release.0.4.z to pick up the
CVE-2026-31812 fix from <R1-key>.

The dependency bump (<R1-key>) bumps quinn-proto to 0.11.14 on release/0.4.z.
Once that PR merges, update the source pinning in this Konflux release repo so
the next build ships the fix.

## Implementation Notes

- Source pinning method: backend — `artifacts.lock.yaml` (download URL contains tag, e.g., `v0.4.12`)
- **Dependency type**: undetermined during triage — carried forward from upstream task
- Update the rhtpa-backend reference to the merged commit or new release tag
- If the upstream fix pinned a transitive dependency directly (fallback
  approach), verify the pinning is reflected in the downstream build's
  lock file after the source reference update
- Current reference v0.4.12 (RHTPA 2.2.4) already ships quinn-proto 0.11.14;
  confirm the next build's reference is at or after v0.4.11
- Verify the Konflux build pipeline triggers successfully

## Acceptance Criteria

- [ ] rhtpa-backend reference updated to include the fix
- [ ] Konflux rebuild triggers new container image

## Test Requirements

- [ ] Container image builds successfully with the updated reference

## Dependencies

- Depends on: <R1-key> (upstream dependency bump must merge first)
- Depends on: TC-8001 (parent tracking issue)
```

(`<R1-key>` is replaced with the real key returned when R1 is created, before R2 is created.)

**Description digest comment for R2 (immediately after creation, before any link or comment):**
1. `jira.get_issue(<R2-key>, fields=["description"])` to re-fetch the stored description.
2. Write it to `/tmp/task-desc-R2.md`.
3. Run `python3 scripts/sha256-digest.py /tmp/task-desc-R2.md` and check that the exit code is 0. The output is `sha256-md:<64hex>` or `sha256-adf:<64hex>`.
4. Call `jira.add_comment(<R2-key>, ADF paragraph "[sdlc-workflow] Description digest: <tagged digest from step 3>")`. This is a standalone, single-line comment with no footnote.
5. Then create links: `Depend` (TC-8001 → R2), `Blocks` (inward R1, outward R2), and `Blocks` (inward R2, outward `<release-task-key>`).

---

## Task P1 – 2.1.x upstream backport (PREEMPTIVE, Case A)

```
create_issue(
  projectKey: "TC",
  issueTypeName: "Task",
  summary: "Remediate CVE-2026-31812: bump quinn-proto to 0.11.14 (2.1.x)",
  description: <below>,
  labels: ["ai-generated-jira", "Security", "CVE-2026-31812", "security-preemptive"],
  security: <TC-8001 security level, omitted if null>
)
```

```markdown
## Repository

rhtpa-backend

## Target Branch

release/0.3.z

## Description

> **Preemptive remediation**: This task was created proactively from cross-stream
> impact analysis of TC-8001 (stream 2.2.x).
> No stream-specific CVE Jira exists yet for this stream. When PSIRT creates one,
> this task will be linked and the `security-preemptive` label removed.

Remediate CVE-2026-31812: quinn-proto panic on large stream counts (remote DoS via
a crafted QUIC STREAMS frame).
The vulnerable dependency (quinn-proto < 0.11.14) must be updated
to the fixed version (0.11.14+).

Affected versions: RHTPA 2.1.0 (quinn-proto 0.11.9), RHTPA 2.1.1 (quinn-proto 0.11.9)
Source commit(s): backend v0.3.8 (2.1.0), v0.3.12 (2.1.1)

Upstream fix: https://github.com/quinn-rs/quinn/pull/2048
Advisory: https://github.com/advisories/GHSA-2026-qp73-x4mq

## Implementation Notes

- Target branch: release/0.3.z
- **Dependency type**: undetermined during triage (Cargo.toml not inspected) — determine direct vs transitive and apply the matching approach below
- If the vulnerable dependency is dev-only or build-only, the remediation priority
  is Normal regardless of CVE severity. Add `dev-dependency` label to the task.

### Remediation approach (direct dependency)

When the vulnerable package is a **direct** dependency of a workspace member:

- Update quinn-proto dependency to >= 0.11.14 in Cargo.lock
- If a direct bump introduces breaking changes, assess whether a
  code-level workaround is viable (see upstream changelog)

### Remediation approach (transitive dependency)

When the vulnerable package is a **transitive** dependency (pulled in
through intermediate packages), use a two-tier approach:

**Preferred: bump the direct dependency**
- Identify the direct dependency that pulls in quinn-proto (e.g., quinn or an
  HTTP/3-capable client; confirm with `cargo tree -i quinn-proto`)
- Bump the direct dependency to a version whose transitive closure
  includes quinn-proto >= 0.11.14
- Verify the bump does not introduce breaking API changes to the
  direct dependency

**Fallback: pin the transitive dependency directly**
If bumping the direct dependency is not viable (breaking API changes,
no release available with the fix):
- Cargo: `cargo add quinn-proto@0.11.14` to add as a direct
  dependency, overriding the transitive resolution
- Document why the direct dep bump was not viable in the PR description

## Acceptance Criteria

- [ ] quinn-proto dependency is >= 0.11.14
- [ ] No other dependency conflicts introduced
- [ ] Existing tests pass

## Test Requirements

- [ ] Existing test suite passes with the updated dependency

## Dependencies

- Depends on: TC-8001 (parent tracking issue)
```

**Description digest comment for P1 (immediately after creation, before any link or comment):**
1. `jira.get_issue(<P1-key>, fields=["description"])`.
2. Write the description to `/tmp/task-desc-P1.md`.
3. Run `python3 scripts/sha256-digest.py /tmp/task-desc-P1.md` and check that the exit code is 0.
4. Call `jira.add_comment(<P1-key>, ADF paragraph "[sdlc-workflow] Description digest: <tagged digest from step 3>")`. This is standalone and single-line.
5. Then link `Related` (inward TC-8001, outward P1). Preemptive tasks use Related, not Depend.

---

## Task P2 – 2.1.x downstream propagation (PREEMPTIVE, Case A)

```
create_issue(
  projectKey: "TC",
  issueTypeName: "Task",
  summary: "Propagate CVE-2026-31812 fix: update rhtpa-backend ref in rhtpa-release.0.3.z (2.1.x)",
  description: <below>,
  labels: ["ai-generated-jira", "Security", "CVE-2026-31812", "security-preemptive"],
  security: <TC-8001 security level, omitted if null>
)
```

```markdown
## Repository

rhtpa-release.0.3.z

## Target Branch

main

## Description

> **Preemptive remediation**: This task was created proactively from cross-stream
> impact analysis of TC-8001 (stream 2.2.x).
> No stream-specific CVE Jira exists yet for this stream. When PSIRT creates one,
> this task will be linked and the `security-preemptive` label removed.

Update rhtpa-backend reference in rhtpa-release.0.3.z to pick up the
CVE-2026-31812 fix from <P1-key>.

The upstream backport (<P1-key>) bumps quinn-proto to 0.11.14 on release/0.3.z.
Once that PR merges, update the source pinning in this Konflux release repo so
the next build ships the fix.

## Implementation Notes

- Source pinning method: backend — `artifacts.lock.yaml` (download URL contains tag, e.g., `v0.3.12`)
- **Dependency type**: undetermined during triage — carried forward from upstream task
- Update the rhtpa-backend reference to the merged commit or new release tag
- If the upstream fix pinned a transitive dependency directly (fallback
  approach), verify the pinning is reflected in the downstream build's
  lock file after the source reference update
- Verify the Konflux build pipeline triggers successfully

## Acceptance Criteria

- [ ] rhtpa-backend reference updated to include the fix
- [ ] Konflux rebuild triggers new container image

## Test Requirements

- [ ] Container image builds successfully with the updated reference

## Dependencies

- Depends on: <P1-key> (upstream backport must merge first)
- Depends on: TC-8001 (parent tracking issue)
```

**Description digest comment for P2 (immediately after creation, before any link or comment):**
1. `jira.get_issue(<P2-key>, fields=["description"])`.
2. Write the description to `/tmp/task-desc-P2.md`.
3. Run `python3 scripts/sha256-digest.py /tmp/task-desc-P2.md` and check that the exit code is 0.
4. Call `jira.add_comment(<P2-key>, ADF paragraph "[sdlc-workflow] Description digest: <tagged digest from step 3>")`. This is standalone and single-line.
5. Then link `Related` (inward TC-8001, outward P2) and `Blocks` (inward P1, outward P2).

---

## Release Jira digest steps (Step 7.5, stream 2.2.x)

- Epic "RHTPA 2.2.5 Release Tasks" (labels `ai-generated-jira`, parent's security level). After creation: re-fetch the description, run `scripts/sha256-digest.py`, post a standalone `[sdlc-workflow] Description digest: <tagged digest>` comment, and only then create the child Task.
- Task "RHTPA 2.2.5 CVE triage" (parent = Epic). Same digest procedure before any link is made to it.

---

## Comments on TC-8001 (every one ends with the footnote)

Footnote used on every comment: an ADF `rule` node, then "This comment was AI-generated by [sdlc-workflow/triage-security](https://github.com/RHEcosystemAppEng/sdlc-plugins) v0.14.1." (version read from `plugins/sdlc-workflow/.claude-plugin/plugin.json`). Digest comments on tasks are the only exception, because they must be a single line.

1. **Affects Versions correction** (Step 3): "Corrected Affects Versions: [RHTPA 2.0.0] → [RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2]. Based on lock file analysis at pinned commits from security-matrix.md. Scoped to stream 2.2.x per issue suffix." + footnote.
2. **Cross-stream impact** (Case A): "Cross-stream impact: quinn-proto < 0.11.14 also affects stream(s) 2.1.x based on lock file analysis. These streams are tracked by companion issues (see Related links) or may require separate PSIRT triage." + footnote.
3. **Preemptive task list** (Case A): "Preemptive remediation tasks created for streams without CVE Jiras:
   - 2.1.x: <P1-key> (security-preemptive), upstream backport
   - 2.1.x: <P2-key> (security-preemptive), downstream propagation, blocked by <P1-key>
   These tasks use the "Related" link type and carry the security-preemptive label. When PSIRT creates stream-specific CVE Jiras, Step 4.4 reconciliation will link them and remove the label." + footnote.
4. **Remediation task list** (Jira Linkage step 7): "Remediation tasks created: <R1-key> (dependency bump), <R2-key> (downstream propagation, blocked by <R1-key>)" + footnote.
5. **Post-triage summary**, posted after the `ai-cve-triaged` label is added. It contains: the version impact table; the Affects Versions correction (RHTPA 2.0.0 → 2.2.0/2.2.1/2.2.2); the outcome (remediation created; 2.2.3 and 2.2.4 already ship the fix); links to R1, R2, P1 and P2; the release Epic and Task keys (RHTPA 2.2.5); dedup results (none, step skipped); an ADF mention of the TC-8001 reporter (`{"type":"mention","attrs":{"id":"<reporter-account-id>","text":"@<reporter-name>"}}`, account ID taken from the reporter field returned by `get_issue`); and the footnote.
