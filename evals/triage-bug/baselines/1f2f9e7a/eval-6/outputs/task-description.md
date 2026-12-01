# Step 5 – Generated Task for ACME-500

## Jira API metadata (jira.create_issue parameters)

```
jira.create_issue(
  cloudId: "mock-cloud-id-for-eval",
  projectKey: "ACME",
  issueTypeName: "Task",
  summary: "Fix plan-feature dropping CONVENTIONS.md sections with trailing whitespace in headings",
  description: <body below>,
  additional_fields: { "labels": ["ai-generated-jira"] }
)
```

Follow-up operations:
- **Step 5b:** `jira.create_issue_link(link_type="Blocks", inward_issue_key=<created-task-key>, outward_issue_key="ACME-500")`. The Task blocks the Bug.
- **Step 5c:** re-fetch `<created-task-key>`, write its description to `/tmp/desc-<task-key>.txt`, run `python3 scripts/sha256-digest.py /tmp/desc-<task-key>.txt`, then post the standalone comment `[sdlc-workflow] Description digest: <tagged-digest>`. This comment has no footnote.

---

## Repository
acme-backend

## Target Branch
main

## Description
Fixes ACME-500. plan-feature's convention conformance analysis silently drops any `CONVENTIONS.md` section whose `## ` heading line has trailing whitespace (e.g., `## Migration Patterns  `). The heading extraction (`section_name = line[3:]`) keeps the trailing spaces, so the later exact-match lookup by convention name fails. The convention is omitted from generated task Implementation Notes and no warning appears. This task normalizes extracted section names so whitespace-padded headings match, adds a warning when an expected convention cannot be matched, and adds a reproducer eval for the edge case.

## Files to Modify
- `plugins/sdlc-workflow/skills/plan-feature/SKILL.md`: normalize CONVENTIONS.md heading names during convention conformance analysis (strip trailing and leading whitespace, including tabs and `\r`). In convention-aware task enrichment, compare normalized names and warn instead of skipping silently.
- `evals/plan-feature/evals.json`: add a reproducer eval case asserting that whitespace-padded convention headings are honored.

## Files to Create
- `evals/plan-feature/files/conventions-trailing-whitespace-mock.md`: CONVENTIONS.md fixture whose `## Migration Patterns  ` heading has trailing whitespace, followed by `Add Index::create() for all FK columns.`

## Implementation Notes
- **Defect location:** `plugins/sdlc-workflow/skills/plan-feature/SKILL.md`, convention conformance analysis. The loop that reads CONVENTIONS.md does:
  `if line.startswith('## '): section_name = line[3:]`
  so `## Migration Patterns  ` produces the key `"Migration Patterns  "`. Change the extraction instruction so the heading text is trimmed (equivalent to `line[3:].strip()`). This must also cover tab characters and a trailing `\r` from CRLF line endings.
- **Lookup location:** the same file, convention-aware task enrichment: `if convention_name in discovered_conventions: notes.append(f"Per CONVENTIONS.md §{convention_name}: {action}")`. Normalize both sides of the comparison. When an expected/relevant convention section is not found, emit a visible warning (e.g., "Convention section '<name>' not found in CONVENTIONS.md") instead of dropping it silently.
- **Reproducer guidance (from Steps to Reproduce):**
  - Trigger: a CONVENTIONS.md containing
    ```
    ## Migration Patterns  
    Add Index::create() for all FK columns.
    ```
    (two trailing spaces after the heading), with plan-feature run on a feature that needs a DB migration with foreign keys (mirror `/plan-feature ACME-100`).
  - Before the fix (Actual Result): the generated Implementation Notes contain no reference to Migration Patterns, and no warning appears.
  - After the fix (Expected Result): the Implementation Notes include `Per CONVENTIONS.md §Migration Patterns: add Index::create() for all FK columns.`
- **Existing patterns:** model the new fixture on `evals/plan-feature/files/conventions-mock.md`, which currently has no trailing-whitespace headings, and the new eval case on the existing plan-feature cases in `evals/plan-feature/evals.json` (prompt + `files` + `assertions`).
- The section name in the emitted note must be the trimmed name (`§Migration Patterns`, not `§Migration Patterns  `).
- The target repository has no CONVENTIONS.md, so no repo-specific conventions apply.
- No persistence impact: the output is generated task text, not database data, so no data migration is needed.
- Fixes ACME-500.

## Reuse Candidates
- `evals/plan-feature/files/conventions-mock.md`: existing CONVENTIONS.md fixture. Copy its structure and add trailing whitespace to a heading.
- `plugins/sdlc-workflow/skills/plan-feature/SKILL.md` convention-aware task enrichment: the existing `Per CONVENTIONS.md §{convention_name}: {action}` note format must be preserved.

## Acceptance Criteria
- [ ] A reproducer eval runs plan-feature with a CONVENTIONS.md whose `## Migration Patterns  ` heading has trailing whitespace and asserts that the generated Implementation Notes include `Per CONVENTIONS.md §Migration Patterns: add Index::create() for all FK columns`. It fails before the fix and passes after.
- [ ] CONVENTIONS.md heading names are trimmed of leading/trailing whitespace (spaces, tabs, `\r`) when extracted in plan-feature's convention conformance analysis.
- [ ] Convention-aware task enrichment matches on normalized names and emits a visible warning when an expected convention section cannot be matched, instead of dropping it silently.
- [ ] Convention notes use the trimmed section name (no trailing spaces after `§Migration Patterns`).
- [ ] No regression: all existing plan-feature evals (including those using `evals/plan-feature/files/conventions-mock.md`) still pass.

## Test Requirements
- [ ] Reproducer eval (first): fixture `conventions-trailing-whitespace-mock.md` with heading `## Migration Patterns  ` and body `Add Index::create() for all FK columns.`, run on a feature that requires a DB migration with foreign keys. Assert that the generated task's Implementation Notes contain `Per CONVENTIONS.md §Migration Patterns: add Index::create() for all FK columns`. Before the fix the assertion fails because the note is absent (Actual Result). After the fix it passes (Expected Result).
- [ ] Assert that the emitted convention reference contains no trailing whitespace inside the section name.
- [ ] Optional additional case: a heading with a trailing tab or CRLF line ending (`## Migration Patterns\r`) is also matched.
- [ ] Re-run existing plan-feature evals to confirm no regression for headings without trailing whitespace.

## Verification Commands
- Run the plan-feature evals (e.g., via `/sdlc-workflow:run-evals plan-feature`). The new trailing-whitespace case and all existing cases should pass.

## Bug Context

- **Bug**: [ACME-500](https://mock-jira.example.com/browse/ACME-500)
- **Steps to Reproduce**: Create a CONVENTIONS.md with heading `## Migration Patterns  ` (trailing whitespace) and body `Add Index::create() for all FK columns.`, run `/plan-feature ACME-100` on a feature needing an FK migration, then inspect the generated task's Implementation Notes.
- **Expected Result**: Implementation Notes include "Per CONVENTIONS.md §Migration Patterns: add `Index::create()` for all FK columns."
- **Actual Result**: Implementation Notes do not reference the Migration Patterns convention, and no warning or error appears. The convention is silently dropped.
- **Root Cause**: plan-feature's CONVENTIONS.md heading extraction (`section_name = line[3:]` in `plugins/sdlc-workflow/skills/plan-feature/SKILL.md`) does not strip trailing whitespace. The stored key `"Migration Patterns  "` then fails the exact-match lookup in convention-aware task enrichment, and the miss is not reported.
