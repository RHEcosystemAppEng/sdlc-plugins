# Jira API Metadata (jira.create_issue parameters)

```json
{
  "cloudId": "mock-cloud-id-for-eval",
  "projectKey": "ACME",
  "issueTypeName": "Task",
  "summary": "Fix plan-feature dropping CONVENTIONS.md sections whose headings have trailing whitespace",
  "description": "<task description body below, markdown>",
  "additional_fields": {
    "labels": ["ai-generated-jira"]
  }
}
```

Follow-up operations:
- Step 5b: `jira.create_issue_link(link_type="Blocks", inward_issue_key=<created-task-key>, outward_issue_key="ACME-500")`. The Task blocks the Bug.
- Step 5c: re-fetch the created task, compute the digest with `python3 scripts/sha256-digest.py`, and post the standalone comment `[sdlc-workflow] Description digest: <tagged-digest>` (no footnote).

---

## Repository
acme-backend

## Target Branch
main

## Description
Fixes ACME-500. The plan-feature skill silently drops conventions from generated tasks when a
`CONVENTIONS.md` `##` heading has trailing whitespace (e.g., `## Migration Patterns  `). The heading
extraction in the convention conformance analysis keeps the trailing whitespace in the section key.
The exact-match lookup in convention-aware task enrichment then fails, and the convention is left
out of the generated Implementation Notes with no warning. This task normalizes heading text at
extraction time so conventions are matched regardless of trailing whitespace. It also adds a
reproducer eval that proves the fix.

## Files to Modify
- `plugins/sdlc-workflow/skills/plan-feature/SKILL.md`: normalize (strip) `##` heading text during CONVENTIONS.md section extraction in the convention conformance analysis. Optionally add a warning when an expected convention is not found during convention-aware task enrichment.
- `evals/plan-feature/evals.json`: add a reproducer eval case (and assertion) for a CONVENTIONS.md whose heading has trailing whitespace.

## Files to Create
- `evals/plan-feature/files/conventions-trailing-whitespace-mock.md`: a variant of `conventions-mock.md` whose `## Migration Patterns  ` heading has trailing spaces, followed by `Add Index::create() for all FK columns.`

## Implementation Notes
Fixes ACME-500.

**Defect location:** `plugins/sdlc-workflow/skills/plan-feature/SKILL.md`, convention conformance
analysis. The current extraction logic is:
```python
for line in conventions_content.split('\n'):
    if line.startswith('## '):
        section_name = line[3:]  # keeps trailing whitespace
        conventions[section_name] = current_section_content
```
Change the extraction so the section key is normalized, i.e. the equivalent of
`section_name = line[3:].strip()`. Update the skill's instructions so the heading text is trimmed
of leading and trailing whitespace (spaces, tabs, and a trailing `\r` from CRLF line endings)
before it is used as a key.

**Manifestation site:** `plugins/sdlc-workflow/skills/plan-feature/SKILL.md`, convention-aware task
enrichment:
```python
if convention_name in discovered_conventions:
    notes.append(f"Per CONVENTIONS.md §{convention_name}: {action}")
```
Keep this exact-match lookup. Once keys are normalized at extraction it will match. Optionally add
guidance to log a warning when a relevant convention is expected but not found, so a mismatch is
never silent again.

**Reproducer guidance (from the Bug's Steps to Reproduce):**
- *Triggering input:* a CONVENTIONS.md containing
  ```
  ## Migration Patterns  
  Add Index::create() for all FK columns.
  ```
  (two trailing spaces after `Patterns`), used with a feature that requires a DB migration with
  foreign keys (as with `/plan-feature ACME-100`).
- *Behavior before the fix (Actual Result):* the generated task's Implementation Notes do NOT
  contain any reference to the Migration Patterns convention, and no warning is emitted.
- *Behavior after the fix (Expected Result):* the generated task's Implementation Notes contain
  `Per CONVENTIONS.md §Migration Patterns: add Index::create() for all FK columns.`
- Follow the existing eval-fixture pattern in `evals/plan-feature/files/conventions-mock.md` and the
  existing assertion style in `evals/plan-feature/evals.json`. The current fixture has no trailing
  whitespace on headings, which is why this case was not caught.

**Persistence:** the extracted conventions exist only in memory during a plan-feature run and are
not written to any database. No data migration is required.

**Conventions:** the repository has no `CONVENTIONS.md` at its root, so no extra repo conventions
apply.

## Reuse Candidates
- `evals/plan-feature/files/conventions-mock.md`: the existing conventions fixture. Copy its structure for the trailing-whitespace variant.
- `plugins/sdlc-workflow/skills/plan-feature/SKILL.md` (convention-aware task enrichment): the existing `Per CONVENTIONS.md §<name>: <action>` note format. Reuse it unchanged for the expected output assertion.

## Acceptance Criteria
- [ ] Reproducer test: a plan-feature eval using a CONVENTIONS.md with `## Migration Patterns  ` (trailing whitespace) asserts that the generated Implementation Notes include `Per CONVENTIONS.md §Migration Patterns: add Index::create() for all FK columns.`. It fails before the fix and passes after.
- [ ] CONVENTIONS.md heading extraction in plan-feature strips leading and trailing whitespace (spaces, tabs, trailing `\r`) from `##` heading text before using it as a section key
- [ ] Conventions whose headings have trailing whitespace are matched by convention-aware task enrichment and included in generated Implementation Notes
- [ ] No regression: existing plan-feature evals (including the no-whitespace `conventions-mock.md` case) still pass

## Test Requirements
- [ ] Reproducer test (first): add the eval fixture `evals/plan-feature/files/conventions-trailing-whitespace-mock.md` with the heading `## Migration Patterns  ` (two trailing spaces) and body `Add Index::create() for all FK columns.`, and add a plan-feature eval case for a feature requiring a DB migration with foreign keys. Assert that the generated task's Implementation Notes **contain** `Per CONVENTIONS.md §Migration Patterns: add Index::create() for all FK columns.` Before the fix, this assertion fails because the reference is absent (the Actual Result). After the fix, it passes (the Expected Result).
- [ ] Add a variant assertion covering a heading with a trailing tab and/or a CRLF line ending, to confirm that general whitespace normalization works
- [ ] Re-run the existing plan-feature conventions eval (`conventions-mock.md`) to confirm the output is unchanged

## Bug Context

- **Bug**: [ACME-500](https://mock-jira.example.com/browse/ACME-500)
- **Steps to Reproduce**: (1) Create a CONVENTIONS.md with `## Migration Patterns  ` (trailing whitespace) followed by `Add Index::create() for all FK columns.`; (2) run `/plan-feature ACME-100` on a feature requiring a DB migration with foreign keys; (3) inspect the generated task's Implementation Notes.
- **Expected Result**: Implementation Notes include "Per CONVENTIONS.md §Migration Patterns: add `Index::create()` for all FK columns."
- **Actual Result**: Implementation Notes do not reference the Migration Patterns convention, and no warning or error is shown. The convention is silently dropped.
- **Root Cause**: plan-feature's CONVENTIONS.md heading extraction (`section_name = line[3:]`) does not strip trailing whitespace. The section key becomes `"Migration Patterns  "`, and the exact-match lookup in convention-aware task enrichment (`if convention_name in discovered_conventions`) fails silently.
