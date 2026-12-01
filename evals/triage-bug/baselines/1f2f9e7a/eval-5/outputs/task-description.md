# Step 5 – Generated Task (mocked, not created in Jira)

## Task creation parameters (planned)

| Field | Value |
|---|---|
| Project | ACME |
| Issue type | Task |
| Summary | Fix dark mode preference not persisting across browser sessions (ACME-511) |
| Labels | `ai-generated-jira` |
| Link (Step 5b) | Type `Blocks`. Inward = created Task (blocker), outward = ACME-511 (blocked) |
| Digest (Step 5c) | After creation: re-fetch the description, run `python3 scripts/sha256-digest.py`, then post `[sdlc-workflow] Description digest: <tagged-digest>` as a standalone comment with no footnote |

---

## Task description

```
## Repository
acme-backend

## Target Branch
main

## Description
Fixes ACME-511. When a user turns on dark mode in Settings > Appearance and then
closes and reopens the browser, the application loads in light mode and the
toggle is reset to OFF. The preference should persist across browser sessions
and be applied when the app loads. This task makes the dark-mode preference
durable and restored on startup, and adds a reproducer test that fails before
the fix and passes after.

Note: triage could not confirm where the defect is. The registered repository
(acme-backend, a Rust backend) contained no theme or preference code in the
investigated context. If the theme preference is client-side only, this task
belongs in the frontend repository. Confirm the owning repository before
implementing. See Bug Context.

## Files to Modify
- To be determined. Triage found no theme-toggle, theme-initialization or
  user-preference code in the investigated context. The implementer must first
  find (a) the Settings > Appearance dark-mode toggle handler, (b) the app
  bootstrap theme initialization, and (c) any user-preferences endpoint or model
  if preferences are stored server-side.

## Implementation Notes
Fixes ACME-511.

Reproducer first:
- Trigger scenario: turn dark mode ON through the Settings > Appearance toggle
  (or call its handler or state action directly), then simulate a new browser
  session. Clear in-memory and session-scoped state (sessionStorage, session
  cookies, app state) while keeping durable storage (localStorage, persistent
  cookies, or the backend user record). Then re-initialize the app.
- Behavior before the fix (Actual Result): the app starts in light mode and the
  dark-mode toggle reads OFF. The test fails on this.
- Behavior after the fix (Expected Result): the app starts in dark mode and the
  toggle reads ON.

Likely causes to check, in order (from the root cause analysis):
1. The toggle handler stores the preference only in memory, sessionStorage, or a
   cookie with no Expires/Max-Age, all of which are cleared when the browser
   closes. Fix: write it to durable storage (localStorage or a persistent
   cookie), and/or to the backend user-preferences API for authenticated users.
2. The preference is stored but theme initialization never reads it, or reads it
   after a default light theme has been applied and kept. Fix: read the stored
   preference during bootstrap, before the first render, and apply it. Fall back
   to light (or the OS prefers-color-scheme setting) only when nothing is stored.
3. Server-side storage: the preference update request is missing or fails
   silently, or the endpoint or field does not exist. Fix: make sure the update
   call is made and handled, and that the preference is returned on user/session
   load.

Persistence impact: no incorrect values are being persisted. The defect is a
missing write or a missing read, not a wrong stored value. No corrective data
migration is needed. If the fix adds a new server-side preference column, make
it a schema change with a sensible default (light / unset).

Conventions: no CONVENTIONS.md exists at the repository root. Follow the
existing test and module layout of whichever repository owns the theme code.

Investigated code that does NOT apply: plugins/sdlc-workflow/skills/plan-feature/SKILL.md
(CONVENTIONS.md heading parsing) and evals/plan-feature/files/conventions-mock.md
appeared in the investigation context but are unrelated to theme persistence.
Do not change them for this task.

## Acceptance Criteria
- [ ] A reproducer test turns dark mode ON, simulates a new browser session, and
      checks that the app loads in dark mode with the toggle ON. It fails before
      the fix and passes after.
- [ ] Turning dark mode ON or OFF in Settings > Appearance writes the preference
      to storage that survives a full browser restart.
- [ ] On load, the app reads the stored preference and applies it before the
      first render, with no flash of the light theme when dark is stored.
- [ ] With no stored preference, the app falls back to the existing default theme.
- [ ] Turning dark mode back OFF persists too: after a restart the app loads in
      light mode.
- [ ] No regressions in existing tests.

## Test Requirements
- [ ] Reproducer test (first): turn dark mode ON, clear session-scoped and
      in-memory state while keeping durable storage, re-initialize the app, and
      check that (1) the active theme is dark and (2) the Settings > Appearance
      "Dark Mode" toggle is ON. Before the fix, the test sees light mode and the
      toggle OFF.
- [ ] Test that turning dark mode OFF and re-initializing loads light mode with
      the toggle OFF.
- [ ] Test that with no stored preference the app loads the default theme.
- [ ] If server-side storage is used: an API or integration test that the
      preference update is saved and returned on a later user/session fetch.

## Bug Context

- **Bug**: [ACME-511](https://mock-jira.example.com/browse/ACME-511)
- **Steps to Reproduce**: Open the app, go to Settings > Appearance, turn
  "Dark Mode" ON, close the browser completely, reopen it and go back to the app.
- **Expected Result**: The application should load in dark mode, matching the
  user's last preference.
- **Actual Result**: The application loads in light mode. The dark mode toggle
  is reset to OFF.
- **Root Cause**: Preliminary and unconfirmed. The dark-mode preference is either
  not stored durably (in memory, sessionStorage, or a session cookie, all cleared
  on browser close) or not read back and applied during app bootstrap. The exact
  file and symbol were not found: the registered repository (acme-backend)
  context had no theme or preference code. Affects Version is unknown (the
  reporter is on "whatever is deployed on staging"), and a gap comment was posted
  on the Bug.
```
