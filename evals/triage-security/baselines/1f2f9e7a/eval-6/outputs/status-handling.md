# triage-security: Status-Aware Handling Decisions

These rules come from SKILL.md, under "Inputs > Discovery mode > Status-aware handling". They apply when the engineer selects an issue from the discovery list:

- **New**: proceed with full triage (the default path).
- **In Progress / Code Review / QA**: warn "This issue is already in `<status>`. It may be actively worked on." Then ask whether to (1) proceed with triage anyway or (2) skip it.
- **Closed / Done / Resolved**: warn "This issue is already closed." Then ask whether to (1) re-triage or (2) skip it.
- If the engineer skips, return to the discovery list or end the session.

No Jira mutation happens during discovery. The first mutation, Step 0.8 (assign to the current user and transition to Assigned), only runs after an issue is selected and its status-aware gate is cleared. That step also needs explicit confirmation, as every Jira mutation does in interactive mode.

## Per-Issue Decisions

| Issue | List | Status | Handling path | Prompt to engineer | Step 0.8 behavior if triage proceeds |
|---|---|---|---|---|---|
| TC-9001 | Untriaged | New | **Full triage** (default) | None. Proceeds directly | Assign to current user, then transition New to Assigned |
| TC-9002 | Untriaged | New | **Full triage** (default) | None. Proceeds directly | Assign, then transition New to Assigned |
| TC-9004 | Untriaged | New | **Full triage** (default) | None. Proceeds directly | Assign, then transition New to Assigned |
| TC-9003 | Untriaged | In Progress | **Warn and ask** | "This issue is already in `In Progress`. It may be actively worked on." Options: 1) Proceed with triage anyway (e.g., to verify version impact or update Affects Versions); 2) Skip this issue | If the engineer proceeds: still assign to the current user, but **skip the transition** because the issue is already past Assigned. If they skip: return to the discovery list |
| TC-9010 | Triaged but still New (flagged) | New | **Full triage / re-triage** (New is the default path). Flagged for follow-up | No status warning, since status is New. Tell the engineer it already has `ai-cve-triaged` and was never actioned, so this is a re-triage or follow-up | Assign, then transition New to Assigned |
| TC-9020 | Ready for QA | Modified | **Not a triage candidate.** All Depend-linked remediation is complete (TC-9021 Done, TC-9022 Closed) | Suggest: "Consider transitioning to ON_QA." If the engineer still selects it for triage, Modified is treated as an active, post-triage status like In Progress/Code Review/QA: warn and offer proceed or skip | If it proceeds: assign only and skip the transition (already past Assigned) |

## Issues From Query 3 Not Listed (excluded)

| Issue | Status | Reason excluded | Handling |
|---|---|---|---|
| TC-9023 | In Progress | Depend-linked TC-9025 is still In Progress | Not shown as Ready for QA. If triaged directly by key, it falls under In Progress: warn and ask (proceed or skip) |
| TC-9026 | Modified | No Depend-linked remediation Tasks | Not shown as Ready for QA. Nothing to verify, so it may need a manual check of why it reached Modified with no remediation tasks. If triaged directly: warn and ask, as for an active status |

## Stream Scope (reference for whichever issue is selected)

All summaries carry a stream suffix that maps to a configured Version Stream, so every issue is **scoped**. None needs the engineer to confirm a stream mismatch:

- `[rhtpa-2.2]` maps to stream **2.2.x**: TC-9001, TC-9003, TC-9004, TC-9010, TC-9020, TC-9026
- `[rhtpa-2.1]` maps to stream **2.1.x**: TC-9002, TC-9023

## Summary

- **Ready for immediate full triage:** TC-9001, TC-9002, TC-9004
- **Needs confirmation (active status):** TC-9003 (In Progress)
- **Needs follow-up (triaged, not actioned):** TC-9010
- **QA transition suggested:** TC-9020 (consider moving it to ON_QA)
- **No Closed/Done/Resolved issues** appear in any list, so the re-triage-closed path does not apply.
