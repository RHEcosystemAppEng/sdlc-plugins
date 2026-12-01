# Steps 2–3 – Reproduce/Trace and Codebase Investigation: ACME-511

## Step 2 – Reproduce/Trace

### Runnable reproduction

The Steps to Reproduce are manual browser actions: open the app, go to Settings >
Appearance, toggle Dark Mode, close and reopen the browser. There is no CLI
command, curl call or test command to run, and the bug depends on a browser
session on the staging environment. **Reproduction outcome: environment-dependent
(not directly reproducible here).**

### Code-path tracing

Expected trace for this bug:

1. **Entry point**: Settings > Appearance > "Dark Mode" toggle (frontend UI).
2. **Toggle handler**: updates the in-memory theme state, for example a
   context/store value or a CSS class on `<html>`/`<body>`.
3. **Persistence write** (where the bug is suspected): the preference should be
   written somewhere that survives a session, such as `localStorage`, a
   long-lived cookie, or a backend user-preferences endpoint and table.
4. **App bootstrap on reload**: theme initialization should read the stored
   preference. If nothing is read, it falls back to the default (light).

The symptom fits a failure at step 3 or step 4. The toggle works within the
session, but the value is not restored after the browser restarts.

## Step 3 – Codebase Investigation

### Target repository

| Signal | Value |
|---|---|
| Component | `sdlc-workflow` |
| Repository Registry | One entry: `acme-backend` (Rust backend service, Serena `serena_backend`, `/home/dev/repos/acme-backend`) |
| Code Intelligence | No Serena servers configured, so the Read/Grep/Glob fallback applies (mock repository context used in this eval) |
| CONVENTIONS.md | Not present at repository root (per repo-context-mock.md) |

`acme-backend` is the only registered repository, so it is the target by default.

### What the repository context contains

repo-context-mock.md describes code paths for a **different bug (ACME-500)**:

- `plugins/sdlc-workflow/skills/plan-feature/SKILL.md`: the CONVENTIONS.md
  heading extraction (`section_name = line[3:]`) does not strip trailing
  whitespace.
- `plugins/sdlc-workflow/skills/plan-feature/SKILL.md`: convention-aware task
  enrichment (`if convention_name in discovered_conventions`) fails on the
  whitespace-padded keys.
- `evals/plan-feature/files/conventions-mock.md`: an eval fixture without
  trailing-whitespace headings.

**None of this relates to ACME-511.** It contains nothing about:

- a theme or dark-mode toggle component or handler
- a Settings > Appearance UI
- client-side storage (`localStorage`, `sessionStorage`, cookies)
- a user-preferences API endpoint, model, or database table
- theme initialization at app bootstrap

The code paths found (plan-feature CONVENTIONS.md parsing) do not touch theme
state or user preferences. They are not referenced in the Task as affected files.

### Findings

| Goal | Result |
|---|---|
| Specific files and symbols affected | **Not identified.** No dark-mode or preference code exists in the available context |
| Code paths involved | Inferred only (see Step 2 trace). Not confirmed in source |
| Patterns to reference in Implementation Notes | None found for theme or preferences |
| Existing test files for the reproducer | None found for theme or preferences. Only `evals/plan-feature/files/conventions-mock.md`, which does not apply |
| Reusable utilities or helpers | None found |
| CONVENTIONS.md | Absent |

### Repository mismatch

- The only registered repository is a **Rust backend service**. The bug is
  reported in a browser UI: a toggle in Settings > Appearance, behaving
  differently across browser sessions.
- If the preference is meant to be stored client-side (`localStorage`/cookie),
  the defect is in a frontend repository that is **not in the Repository
  Registry**.
- If the preference is meant to be stored server-side (user-preferences API),
  `acme-backend` may own part of the fix: a missing or broken endpoint, or a
  missing column. No such code appears in the available context.
- The `sdlc-workflow` component does not match a dark-mode UI feature. The
  component may be set wrong on the Bug.

### Persistence-impact analysis

- No buggy function was identified, so there is no return value to trace to a
  persistence boundary.
- From the symptom, the problem is that the value is *never persisted or never
  read back*. No incorrect value is being written. If the fix adds server-side
  storage for the preference, the gap is a missing write, not a stale write, so
  existing records hold no wrong values to correct.
- **Data migration: not required** based on current evidence. If the fix adds a
  new preferences column or table, that is a schema change in the fix itself,
  not a corrective data migration.

### Decomposition guard (Step 6) check

One symptom points to one suspected defect: the theme preference is not
persisted or restored. Nothing indicates multiple independent root causes, so a
single Task is appropriate.
