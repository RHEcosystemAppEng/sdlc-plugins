# Triage Investigation — ACME-502

**Bug**: [ACME-502](https://mock-jira.example.com/browse/ACME-502) — Skill output is malformed and task creation uses wrong issue type
**Component**: sdlc-workflow
**Labels**: reported-by-user
**Affects Version/s**: not set
**Skill**: sdlc-workflow/triage-bug v0.14.1 (eval mode — no Jira/Serena calls made)

---

## Step 0 – Configuration Validation

Source: `claude-md-bug-config.md` (mock project CLAUDE.md)

| Item | Value | Status |
|---|---|---|
| Repository Registry | acme-backend (`serena_backend`, `/home/dev/repos/acme-backend`) | present |
| Project key | ACME | present |
| Cloud ID | mock-cloud-id-for-eval | present |
| Code Intelligence | section present (no Serena servers configured) | present |
| Bug issue type ID | 10020 | present |
| Bug template path | docs/templates/bug-template.md (mocked by `bug-template-mock.md`) | present |
| Bug-to-Task link type | Blocks | present |

Result: configuration is valid; proceed.

Note: Jira Configuration defines only `Feature issue type ID: 10142`. There is **no
Task issue type ID** in the configuration. This matters for root cause #2 (see below).

## Step 1 – Fetch Bug and Parse Description

- Issue type check: ACME-502 is `Bug (ID: 10020)`, matching Bug issue type ID 10020. Pass.
- Parsed against the template heading formats:

| Template section | Heading | Found |
|---|---|---|
| Description | `### **Issue Description**` | yes |
| Steps to reproduce | `### **Steps to Reproduce**` | yes |
| Expected Result | `### **Expected Result**` | yes |
| Actual Result | `### **Actual Result**` | yes |
| Environment / Version | `### **Environment / Version**` | **no** |
| Attachments | `### **Attachments**` | yes ("None.") |
| Root Cause (optional) | `### **Root Cause**` | no |
| Suggested Fix (optional) | `### **Suggested Fix**` | yes |

**Template gap:** the required section `Environment / Version` is missing. Under a
strict reading of Step 1 the skill would stop here and report:

> "Bug ACME-502 is missing required sections: Environment / Version. The bug
> description does not follow the template at docs/templates/bug-template.md."

The eval brief asks for the investigation and decomposition guard, so the analysis
continues below. The gap is recorded here and carried forward to Step 4.5: no version
can be extracted, so Affects Version would be flagged for manual entry.

**Reporter's Suggested Fix** (an input to check, not a conclusion): "These are likely
two separate bugs". The investigation below confirms this.

## Step 2 – Reproduce / Trace

This is a skill/documentation bug, not a runnable binary, so code-path tracing is used.

Entry point: `/plan-feature ACME-200` with (a) a custom issue type scheme where Task = 10050,
and (b) a `CONVENTIONS.md` containing `## Migration Patterns`.

The two symptoms run through two separate execution paths:

### Trace A — Convention reference rendering (symptom 1)

```
/plan-feature
  └─ Step 3: CONVENTIONS.md lookup → reads heading "## Migration Patterns"
  └─ Step 5: Generate Jira Tasks → Convention enrichment
       └─ shared/convention-utils.md  (convention reference formatter)
            └─ turns heading text into a "§<ref>" token
                 → emits "§migration-patterns"   (ACTUAL)
                 → should emit "§Migration Patterns" (EXPECTED)
  └─ Implementation Notes: "Per CONVENTIONS.md §migration-patterns: ..."
```

Divergence point: the formatter in `shared/convention-utils.md` normalizes the heading
into a slug/anchor form (lowercase, spaces replaced with hyphens) and does not keep the
heading text verbatim. The documented contract
(`shared/convention-applicability-rules.md` lines 52–64 and `plan-feature/SKILL.md`
lines 829–838) requires the format `Per CONVENTIONS.md §<Section Name>: <action>`,
for example `§Migration Patterns`, with the heading text kept exactly as written.

Issue-type selection does not touch this path.

### Trace B — Task issue type selection (symptom 2)

```
/plan-feature
  └─ Step 0: read Jira Configuration → Feature issue type ID = 10142
  └─ Step 2.5: Discover Project Issue Types → level-0 type = Task (10050)
  └─ Step 6: Create Tasks in Jira
       └─ Step 6a: jira.create_issue(issuetype = ???)
            → uses configured "Feature issue type ID" (10142)  (ACTUAL)
            → should use discovered level-0 Task type (10050)  (EXPECTED)
```

Divergence point: the task-creation logic in `plan-feature/SKILL.md` Step 6a takes the
issue type for created tasks from the `Feature issue type ID` field in configuration.
It does not use the Task (hierarchyLevel 0) type discovered in Step 2.5. The mock
CLAUDE.md has no Task issue type ID, so the only issue type ID available in config is
the Feature one, and Step 6a falls back to it. With the default issue type scheme the
error goes unnoticed because Jira resolves "Task" by name. With a custom scheme
(Task = 10050) the wrong ID shows up in the output.

Convention formatting does not touch this path.

Reproduction outcome: **trace-confirmed** for both symptoms. The two paths share only
the top-level entry point (`/plan-feature`).

## Step 3 – Codebase Investigation

Target repository: the sdlc-workflow plugin skill definitions (Component = sdlc-workflow).
No Serena instance is configured, so the Read/Grep/Glob fallback applies.

| # | Module | File | Symbol / Section | Role in bug |
|---|---|---|---|---|
| A | Convention formatter (shared utility) | `plugins/sdlc-workflow/skills/shared/convention-utils.md` | convention reference formatting (heading → `§` token) | Emits kebab-case `§migration-patterns` |
| A' | Consumers of A | `plugins/sdlc-workflow/skills/plan-feature/SKILL.md` (Step 5, Convention enrichment) and `triage-bug` Step 3 (CONVENTIONS.md lookup) | — | Pass the formatter output through to Implementation Notes |
| A-ref | Contract | `plugins/sdlc-workflow/shared/convention-applicability-rules.md` (lines 52–64, 87–103) | `Per CONVENTIONS.md §<Section Name>` | Defines the correct title-case, verbatim format |
| B | Task creation | `plugins/sdlc-workflow/skills/plan-feature/SKILL.md` | Step 6a – Create the tasks (`jira.create_issue`) | Uses Feature issue type ID (10142) for tasks |
| B-ref | Issue type discovery | `plugins/sdlc-workflow/skills/plan-feature/SKILL.md` | Step 2.5 – Discover Project Issue Types (level 0 → Task) | Has the correct Task type ID; Step 6a does not use it |

Note: in this eval workspace, `shared/convention-utils.md` is the module named in the
eval scenario. The nearest real file is
`plugins/sdlc-workflow/shared/convention-applicability-rules.md`, which defines the
`§<Section Name>` contract that the formatter breaks.

### Independence analysis

| Criterion | Root cause A | Root cause B |
|---|---|---|
| Module | shared convention formatter (`shared/convention-utils.md`) | plan-feature task creation (`plan-feature/SKILL.md` Step 6a) |
| Defect type | string formatting (heading slugified instead of kept verbatim) | config/field lookup (wrong issue type ID source) |
| Data involved | CONVENTIONS.md heading text | Jira issue type IDs (Jira Configuration / Step 2.5 discovery) |
| Blast radius | every skill that renders convention references (plan-feature, triage-bug, implement-task consumers) | plan-feature task creation only |
| Fixing one fixes the other? | No | No |
| Shared code path? | Only the top-level `/plan-feature` entry point | Only the top-level `/plan-feature` entry point |
| Reproducer | assert `§Migration Patterns` in Implementation Notes | assert created issue type ID = 10050 under a custom scheme |

Conclusion: these are **two independent root causes**. This is not one defect showing
up in several files.

### Persistence-impact analysis

- Root cause A: the output is text written into Jira task descriptions when the task is
  created. Tasks already created have stale `§kebab-case` references. Those are Jira
  content, not a database the repository owns, so no data migration is needed. Existing
  tasks can be corrected by hand if wanted.
- Root cause B: issues already created with the wrong type stay Features in Jira. This
  is outside the repository's persistence layer, so no migration file is needed. Users
  may need to move those issues to the Task type in Jira.

### CONVENTIONS.md

The target repository path from the mock registry (`/home/dev/repos/acme-backend`) is
synthetic and was not read. The relevant convention contract for the sdlc-workflow
plugin is `shared/convention-applicability-rules.md`.

## Step 4 – Root Cause Analysis

### Root Cause #1 — Convention reference formatter slugifies section headings

- **What**: convention references in generated Implementation Notes use kebab-case
  slugs (`§migration-patterns`) instead of the CONVENTIONS.md heading text
  (`§Migration Patterns`).
- **Why**: the formatter in `shared/convention-utils.md` converts heading text to
  anchor/slug form (lowercase + hyphenation) instead of keeping the heading verbatim.
  This violates the `Per CONVENTIONS.md §<Section Name>` contract.
- **Where**: `plugins/sdlc-workflow/skills/shared/convention-utils.md`, the convention
  reference formatting rule.
- **How to verify**: given a CONVENTIONS.md containing `## Migration Patterns`, the
  rendered Implementation Notes contain `Per CONVENTIONS.md §Migration Patterns:` and
  do not contain `§migration-patterns`. The test fails before the fix and passes after.

### Root Cause #2 — Step 6a creates tasks with the Feature issue type ID

- **What**: tasks created by `/plan-feature` have issue type Feature (10142) instead of
  Task (10050) when the project uses a custom issue type scheme.
- **Why**: Step 6a takes the task issue type from the configured
  `Feature issue type ID`. It should use the level-0 Task type discovered in Step 2.5.
  Jira Configuration has no Task issue type ID, so Step 6a falls back to the only ID
  it has.
- **Where**: `plugins/sdlc-workflow/skills/plan-feature/SKILL.md`, Step 6a – Create
  the tasks (the `jira.create_issue` issuetype argument). Related: Step 2.5 (the
  discovered Task type is never passed on to Step 6a).
- **How to verify**: with a mocked issue type scheme where Task = 10050 (hierarchyLevel 0)
  and Feature = 10142, the `create_issue` payload for each task has
  `issuetype.id = 10050`. The test fails before the fix and passes after.

### Root cause comment (would be posted on ACME-502 — not posted, eval mode)

> **Root Cause**: Investigation found two independent defects behind the two symptoms
> in this bug:
> 1. The convention reference formatter (`shared/convention-utils.md`) converts
>    CONVENTIONS.md headings to kebab-case slugs (`§migration-patterns`) instead of
>    keeping the heading text (`§Migration Patterns`).
> 2. The task creation logic in `plan-feature/SKILL.md` Step 6a uses the configured
>    Feature issue type ID (10142) for created tasks instead of the Task type (10050)
>    discovered in Step 2.5.
>
> **Affected Files**:
> - `plugins/sdlc-workflow/skills/shared/convention-utils.md` — convention reference formatter
> - `plugins/sdlc-workflow/skills/plan-feature/SKILL.md` — Step 6a (task creation), Step 2.5 (issue type discovery)
>
> **Suggested Approach**:
> 1. Render `§<Section Name>` from the exact heading text, with no case or slug transformation.
> 2. Have Step 6a use the hierarchyLevel-0 issue type from Step 2.5 (optionally
>    overridable by a `Task issue type ID` config key), never the Feature issue type ID.
>
> **Reproducer Strategy**:
> 1. Assert Implementation Notes contain `§Migration Patterns` for a `## Migration Patterns` heading.
> 2. Assert the `create_issue` payload uses issue type 10050 under a custom scheme.
>
> These fixes are independent. We recommend splitting them into separate Bugs (see the decomposition guard).
>
> ---
> This comment was AI-generated by [sdlc-workflow/triage-bug](https://github.com/RHEcosystemAppEng/sdlc-plugins) v0.14.1.

## Step 4.5 – Affects Version Resolution

- `affectsVersions` is not set on the Bug.
- The `Environment / Version` section is missing, so no version can be extracted.
- Action (not performed, eval mode): go to 4.5.6 and post the comment "Affects Version
  could not be determined from the bug description — please set manually." with the
  Comment Footnote.

## Step 5 onward — Held behind the decomposition guard

The investigation found **multiple independent root causes** in different modules, so
the skill must **not** silently create one Task that bundles both fixes (Important
Rules: "Keep the generated Task scoped to a single fix"). Task generation (Step 5),
linking (5b) and the digest (5c) wait until the user answers the decomposition guard
prompt (see `decomposition-guard.md`).

- If the user chooses **Proceed**: create one Task. Its acceptance criteria start with
  both reproducer tests (§-format assertion first, then the issue type assertion). The
  Task is linked to ACME-502 with "Blocks" and gets the digest comment.
- If the user chooses **Split**: stop. Suggest creating two Bugs, one per root cause,
  and triaging each separately with `/triage-bug`.
