# Steps 2–3 — Reproduce/Trace and Codebase Investigation (ACME-500)

## Step 2 — Reproduce/Trace

### Runnable reproduction: not applicable

The Steps to Reproduce call a Claude Code skill (`/plan-feature ACME-100`) that talks to Jira.
It is not a CLI or test command that can be run read-only, so **code-path tracing** was used instead.

### Code-path trace

1. **Entry point**: `/plan-feature ACME-100` is a skill invocation, defined in
   `plugins/sdlc-workflow/skills/plan-feature/SKILL.md`.
2. **CONVENTIONS.md load**: during convention conformance analysis, plan-feature reads the target
   repo's `CONVENTIONS.md` and splits it into sections keyed by `##` heading text:
   ```python
   for line in conventions_content.split('\n'):
       if line.startswith('## '):
           section_name = line[3:]  # Extracts heading text after "## "
           conventions[section_name] = current_section_content
   ```
   For input `## Migration Patterns  `, `line[3:]` gives `"Migration Patterns  "`, which keeps
   the two trailing spaces. **The behavior goes wrong at this point.**
3. **Convention-aware task enrichment**: later, the enrichment step looks up conventions by
   canonical name:
   ```python
   if convention_name in discovered_conventions:
       notes.append(f"Per CONVENTIONS.md §{convention_name}: {action}")
   ```
   The lookup for `"Migration Patterns"` fails because the stored key is `"Migration Patterns  "`.
   The `if` simply evaluates false. There is no `else` branch, so nothing is logged and no warning
   is shown.
4. **Outcome**: the generated task's Implementation Notes leave out
   "Per CONVENTIONS.md §Migration Patterns: ...". This matches the **Actual Result** exactly.

**Reproduction outcome**: confirmed by trace. The silent drop is deterministic whenever a
`##` heading in CONVENTIONS.md has trailing whitespace.

## Step 3 — Codebase Investigation

### Target repository

- Component `sdlc-workflow` and the file paths in the bug both point to the plan-feature skill.
- Repository Registry entry: `acme-backend`, Serena instance `serena_backend`, Path
  `/home/dev/repos/acme-backend`.
- Code Intelligence says no Serena servers are configured, so the **Read/Grep/Glob fallback**
  applies. The findings below come from the provided repository context (`repo-context-mock.md`).

### Affected files and symbols

| File | Location / Symbol | Role in bug |
|---|---|---|
| `plugins/sdlc-workflow/skills/plan-feature/SKILL.md` | Convention conformance analysis: heading extraction `section_name = line[3:]` | **Defect site**: heading text is not normalized (no `.strip()` / `.rstrip()`) |
| `plugins/sdlc-workflow/skills/plan-feature/SKILL.md` | Convention-aware task enrichment: `if convention_name in discovered_conventions:` | **Manifestation site**: exact-match lookup fails silently and has no warning path |

### Impact analysis

- Any `##` heading with trailing whitespace (spaces or tabs, and possibly a `\r` from CRLF line
  endings, which `split('\n')` leaves in place) produces an un-matchable key. This applies to every
  convention section, not only Migration Patterns.
- The only consumer of the extracted keys is the task-enrichment lookup. The fix belongs at
  extraction time so every downstream consumer gets canonical keys.
- Single root cause, single file. **The Decomposition Guard (Step 6) is not triggered.**

### Existing tests and patterns

- `evals/plan-feature/files/conventions-mock.md` is the existing eval fixture for plan-feature
  conventions. Its headings have **no** trailing whitespace, so this edge case is **not covered**.
- The reproducer should follow the existing eval-fixture pattern: add a fixture variant whose
  `## Migration Patterns  ` heading has trailing whitespace, plus a plan-feature eval assertion
  that the generated Implementation Notes contain the Migration Patterns convention reference.

### Reusable utilities

- No shared heading-normalization helper was identified in the provided context. The fix is a
  local normalization (strip whitespace) at the extraction site.

### CONVENTIONS.md lookup

- The repository has **no** `CONVENTIONS.md` at its root, so there are no repo-specific conventions
  to apply to Implementation Notes.

### Persistence-impact analysis

- The buggy output (an in-memory `conventions` dictionary) feeds the generated Jira task description
  text during a single plan-feature run. It is **not written to any database**.
- **No persistence boundary was found**, so no data migration is needed. Tasks already generated
  with the missing convention are not auto-corrected. Those can be re-planned manually if needed,
  but that is outside the code fix.
