# Decomposition Guard — ACME-502 (Step 6)

Trigger: the investigation (Steps 2–4) found two distinct root causes in two different
modules. Each needs its own fix, and fixing one does not fix the other. This is not one
root cause appearing in several files, so the guard applies. No Task has been created yet.

---

## Prompt presented to the user

> "This bug appears to involve multiple independent issues:
> 1. **Malformed convention references**: the convention reference formatter
>    converts CONVENTIONS.md section headings to kebab-case slugs
>    (`§migration-patterns`) instead of keeping the heading text
>    (`§Migration Patterns`). (in `plugins/sdlc-workflow/skills/shared/convention-utils.md`,
>    the convention formatter)
> 2. **Wrong issue type on created tasks**: task creation uses the configured
>    Feature issue type ID (10142) instead of the Task issue type (10050) discovered
>    from the project's custom issue type scheme. (in
>    `plugins/sdlc-workflow/skills/plan-feature/SKILL.md`, Step 6a – Create the tasks)
>
> These share only the `/plan-feature` entry point. They involve different modules,
> different defect types (string formatting vs. config/ID lookup), different blast
> radii (the formatter is shared across skills; Step 6a is plan-feature only) and
> different reproducer tests.
>
> Options:
> 1. **Proceed** — create a single Task covering all fixes
> 2. **Split** — I recommend creating separate Bugs for each independent issue,
>    then triaging each one individually
>
> Choose (1/2):"

---

## Recommendation

**Option 2 (Split)** is recommended. Each fix gets its own reproducer test, review and
PR. The formatter fix affects several skills and may need wider regression checks.

### If the user chooses "2. Split"

Stop execution. Do not create a Task or a link. Suggest:

> "Please create two separate Bug issues and run `/triage-bug` on each:
> - **Bug A**: 'Convention references in Implementation Notes use kebab-case instead of section heading text'
>   (scope: `shared/convention-utils.md`)
> - **Bug B**: 'plan-feature Step 6a creates tasks with Feature issue type instead of Task under custom issue type schemes'
>   (scope: `plan-feature/SKILL.md` Step 6a)
>
> When filing them, please also include the required `### **Environment / Version**`
> section. ACME-502 does not have it, so Affects Version could not be determined.
> ACME-502 can then be closed as a duplicate of, or linked to, the two new Bugs."

### If the user chooses "1. Proceed"

Continue to Step 5 and create one Task (label `ai-generated-jira`, Target Branch `main`).
The fixes would be ordered as follows:
1. Acceptance criterion 1: reproducer tests for both root causes (`§Migration Patterns`
   rendering, and `issuetype.id = 10050` under a custom scheme). Both fail before the
   fix and pass after.
2. Fix the convention formatter so it keeps heading text verbatim.
3. Fix Step 6a to use the hierarchyLevel-0 Task type discovered in Step 2.5.
4. No regression in existing tests.

Then link the Task to ACME-502 (Blocks: Task is inward, Bug is outward), post the
digest comment (Step 5c), and report the result (Step 7).
