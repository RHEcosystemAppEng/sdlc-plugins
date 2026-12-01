# Steps 2–3 – Reproduce/Trace and Codebase Investigation: ACME-500

## Step 2 – Reproduce/Trace

The Steps to Reproduce invoke a skill (`/plan-feature ACME-100`) rather than a runnable CLI/test command, so direct reproduction is not possible. **Code-path tracing** was used instead.

Trace:
1. **Entry point:** `/plan-feature` → convention conformance analysis in `plugins/sdlc-workflow/skills/plan-feature/SKILL.md`.
2. **Heading extraction:** the skill splits `CONVENTIONS.md` into lines. For each line that starts with `## `, it takes `section_name = line[3:]` and stores `conventions[section_name] = current_section_content`.
   - For input `## Migration Patterns  `, the key becomes `"Migration Patterns  "` (two trailing spaces).
3. **Task enrichment:** the convention-aware enrichment step checks `if convention_name in discovered_conventions:` and only then appends `Per CONVENTIONS.md §{convention_name}: {action}`.
   - The lookup uses `"Migration Patterns"`, but the stored key is `"Migration Patterns  "`. The exact-match lookup returns false.
4. **Divergence:** nothing handles the miss (no else branch, no warning), so the convention is silently dropped from Implementation Notes. This matches the Actual Result.

Reproduction outcome: **confirmed by trace** (deterministic and not environment-dependent).

## Step 3 – Codebase Investigation

### Target repository
- Component `sdlc-workflow` and the code paths in the bug point to the plan-feature skill.
- Repository Registry entry: `acme-backend`, Serena instance `serena_backend`, path `/home/dev/repos/acme-backend`.
- The Code Intelligence section says no Serena servers are configured. As required, the fallback is Read/Grep/Glob, simulated here with repo-context-mock.md.

### Affected files and symbols

| File | Location | Role in the bug |
|---|---|---|
| `plugins/sdlc-workflow/skills/plan-feature/SKILL.md` | Convention conformance analysis (CONVENTIONS.md heading lookup loop) | **Defect site.** `section_name = line[3:]` keeps trailing whitespace. |
| `plugins/sdlc-workflow/skills/plan-feature/SKILL.md` | Convention-aware task enrichment (`if convention_name in discovered_conventions`) | **Manifestation site.** The exact-match lookup fails, and the miss is not reported. |

### Impact analysis
- Every convention whose `CONVENTIONS.md` heading has trailing whitespace (spaces or tabs, including a stray `\r` from CRLF line endings) is dropped. This affects any repository whose CONVENTIONS.md was edited with an editor that keeps trailing spaces.
- The failure is silent, so users cannot tell that a convention was ignored.

### Tests and fixtures
- Existing fixture: `evals/plan-feature/files/conventions-mock.md`. Its headings have **no** trailing whitespace, so current evals do not cover this edge case.
- Reproducer approach: add a plan-feature eval fixture whose CONVENTIONS.md heading has trailing whitespace (`## Migration Patterns  `), plus an eval assertion that the generated Implementation Notes contain `Per CONVENTIONS.md §Migration Patterns`.

### Reuse candidates / patterns
- The existing `evals/plan-feature/files/conventions-mock.md` fixture and the plan-feature `evals.json` assertion style can be used for the new reproducer case.

### CONVENTIONS.md lookup
- The target repository has no `CONVENTIONS.md` at its root. No repo-specific conventions apply.

### Persistence-impact analysis
- The buggy output is generated task description text, created when `/plan-feature` runs. No database write is involved, so there is **no persistence boundary**.
- Tasks already generated without the convention will not self-correct. That is a re-planning concern, not a data migration. **No data migration is needed.**

### Decomposition guard (Step 6) check
- There is one root cause: heading extraction does not normalize whitespace. It shows up in two places in the same file (extraction and lookup). This does **not** trigger decomposition, so a single Task is appropriate.
