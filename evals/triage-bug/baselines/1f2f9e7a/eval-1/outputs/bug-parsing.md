# Step 0 / Step 1 — Configuration Validation and Bug Parsing (ACME-500)

## Step 0 — Project Configuration (from claude-md-bug-config.md)

| Item | Value | Status |
|---|---|---|
| Repository Registry | `acme-backend` (Serena: `serena_backend`, Path: `/home/dev/repos/acme-backend`) | Present |
| Project key | `ACME` | Present |
| Cloud ID | `mock-cloud-id-for-eval` | Present |
| Code Intelligence | Section present (no Serena servers configured, so Read/Grep/Glob fallback applies) | Present |
| Bug issue type ID | `10020` | Present |
| Bug template path | `docs/templates/bug-template.md` (mocked by `bug-template-mock.md`) | Present |
| Bug-to-Task link type | `Blocks` | Present |

Configuration is complete, so the skill proceeds.

## Step 1 — Fetch Bug (simulated `jira.get_issue("ACME-500")`)

### Issue type validation

- Issue type on ACME-500: **Bug (ID: 10020)**
- Bug issue type ID from Bug Configuration: **10020**
- Result: **MATCH**. The issue is a Bug, so triage continues.

### Metadata

| Field | Value |
|---|---|
| Issue key | ACME-500 |
| Web URL | https://mock-jira.example.com/browse/ACME-500 |
| Summary | plan-feature silently drops conventions when CONVENTIONS.md has trailing whitespace |
| Status | New |
| Labels | `reported-by-user` |
| Component | `sdlc-workflow` |
| Affects Version/s | `0.9.0`. **The `versions` field is already populated**, so Step 4.5.1 will ask Keep/Replace/Augment instead of overwriting it. |

### Heading formats used (from bug-template-mock.md)

| Section | Heading format | Required? |
|---|---|---|
| Description | `### **Issue Description**` | Required |
| Steps to reproduce | `### **Steps to Reproduce**` | Required |
| Expected Result | `### **Expected Result**` | Required |
| Actual Result | `### **Actual Result**` | Required |
| Environment / Version | `### **Environment / Version**` | Required |
| Attachments | `### **Attachments**` | Required |
| Root Cause | `### **Root Cause**` | Optional |
| Suggested Fix | `### **Suggested Fix**` | Optional |

### Parsed Required Sections

#### Description (`### **Issue Description**`): FOUND

> When `CONVENTIONS.md` has trailing whitespace on heading lines (e.g., `## Migration Patterns  `),
> the plan-feature skill's convention conformance analysis fails to match the heading and silently
> skips the convention. No warning is logged. The generated task description omits the convention
> that should have been included.

#### Steps to Reproduce (`### **Steps to Reproduce**`): FOUND

1. Create a `CONVENTIONS.md` file with a convention section that has trailing whitespace on the heading:
   ```
   ## Migration Patterns  
   Add Index::create() for all FK columns.
   ```
2. Run `/plan-feature ACME-100` on a feature that requires a database migration with foreign keys.
3. Inspect the generated task's Implementation Notes.

#### Expected Result (`### **Expected Result**`): FOUND

> The generated task's Implementation Notes should include:
> "Per CONVENTIONS.md §Migration Patterns: add `Index::create()` for all FK columns."

#### Actual Result (`### **Actual Result**`): FOUND

> The generated task's Implementation Notes do NOT reference the Migration Patterns convention.
> No warning or error is shown. The convention is silently dropped.

#### Attachments (`### **Attachments**`): FOUND

> None.

#### Environment / Version (`### **Environment / Version**`): NOT PRESENT AS A DESCRIPTION HEADING

The description has no `### **Environment / Version**` heading. The version information is
available in the issue's structured **Affects Version/s** field (`0.9.0`) and the **Component**
field (`sdlc-workflow`). The four core sections that drive investigation (Description, Steps to
Reproduce, Expected Result, Actual Result) are all present and complete. Version context is
available from issue metadata, so triage continues here. Under a strict reading of the Step 1 stop
rule, the reporter would be told:
"Bug ACME-500 is missing required sections: Environment / Version. The bug description does not
follow the template at docs/templates/bug-template.md." It is recommended that the reporter add this
section.

### Optional Sections

| Section | Status |
|---|---|
| Root Cause (`### **Root Cause**`) | Not present: no prior analysis from the reporter |
| Suggested Fix (`### **Suggested Fix**`) | Not present: no proposed solution from the reporter |
