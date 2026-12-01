# Step 1 – Fetch Bug: ACME-500

## Step 0 – Configuration (from claude-md-bug-config.md)

| Field | Value |
|---|---|
| Project key | ACME |
| Cloud ID | mock-cloud-id-for-eval |
| Bug issue type ID | 10020 |
| Bug template path | docs/templates/bug-template.md (mocked by bug-template-mock.md) |
| Bug-to-Task link type | Blocks |

Repository Registry, Jira Configuration, Code Intelligence, and Bug Configuration are all present, so validation passes.

## Issue type validation

- Issue `issuetype.id`: **10020** (Bug)
- Configured Bug issue type ID: **10020**
- Result: **Match**. ACME-500 is a Bug, so triage continues.

## Metadata

| Field | Value |
|---|---|
| Issue key | ACME-500 |
| webUrl | https://mock-jira.example.com/browse/ACME-500 |
| Summary | plan-feature silently drops conventions when CONVENTIONS.md has trailing whitespace |
| Status | New |
| Labels | reported-by-user |
| Component | sdlc-workflow |
| Affects Version/s | **0.9.0** |
| `affectsVersions` (`versions` field) already populated? | **YES**: one value, `0.9.0`. Step 4.5.1 must ask the user to Keep, Replace, or Augment it. The skill must not overwrite it silently. |

## Parsed description sections (heading formats from bug-template-mock.md)

### Required sections

| Section | Template heading | Found? |
|---|---|---|
| Description | `### **Issue Description**` | Yes |
| Steps to reproduce | `### **Steps to Reproduce**` | Yes |
| Expected Result | `### **Expected Result**` | Yes |
| Actual Result | `### **Actual Result**` | Yes |
| Environment / Version | `### **Environment / Version**` | **No heading in the description** |
| Attachments | `### **Attachments**` | Yes ("None.") |

#### Description
When `CONVENTIONS.md` has trailing whitespace on heading lines (e.g., `## Migration Patterns  `), the plan-feature skill's convention conformance analysis fails to match the heading and silently skips the convention. No warning is logged. The generated task description omits the convention that should have been included.

#### Steps to Reproduce
1. Create a `CONVENTIONS.md` file with a convention section that has trailing whitespace on the heading:
   ```
   ## Migration Patterns  
   Add Index::create() for all FK columns.
   ```
2. Run `/plan-feature ACME-100` on a feature that requires a database migration with foreign keys.
3. Inspect the generated task's Implementation Notes.

#### Expected Result
The generated task's Implementation Notes should include:
> Per CONVENTIONS.md §Migration Patterns: add `Index::create()` for all FK columns.

#### Actual Result
The generated task's Implementation Notes do NOT reference the Migration Patterns convention. No warning or error is shown. The convention is silently dropped.

#### Environment / Version
No `### **Environment / Version**` section appears in the description. The version is still known from the Jira **Affects Version/s** field (`0.9.0`).

> **Validation note:** Read literally, Step 1 says that a missing required section means the skill stops with:
> "Bug ACME-500 is missing required sections: Environment / Version. The bug description does not follow the template at docs/templates/bug-template.md."
> In this eval, the version is already recorded in the structured Jira field, and the task explicitly asks for triage through Step 5. Triage therefore continues and treats the populated Affects Version/s field as the environment/version source. The missing heading is flagged here so the reporter can add it.

#### Attachments
None.

### Optional sections

| Section | Present? |
|---|---|
| Root Cause | No |
| Suggested Fix | No |
