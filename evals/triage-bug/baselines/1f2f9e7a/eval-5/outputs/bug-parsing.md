# Step 0 / Step 1 – Configuration Validation and Bug Parsing: ACME-511

## Step 0 – Project Configuration (from claude-md-bug-config.md)

| Item | Value | Status |
|---|---|---|
| Repository Registry | `acme-backend` (Rust backend service, Serena `serena_backend`, `/home/dev/repos/acme-backend`) | Present |
| Project key | ACME | Present |
| Cloud ID | mock-cloud-id-for-eval | Present |
| Code Intelligence | Section present; says no Serena MCP servers are configured | Present |
| Bug issue type ID | 10020 | Present |
| Bug template path | docs/templates/bug-template.md (bug-template-mock.md for this eval) | Present |
| Bug-to-Task link type | Blocks | Present |

All required configuration is present, so triage can go ahead.

Note: the Registry lists a Serena instance (`serena_backend`), but the Code
Intelligence section says no Serena servers are configured. The skill's fallback
applies: Read/Grep/Glob against the repository path. For this eval, that means
the mock repository context.

## Step 1 – Fetch Bug (mocked from bug-issue-no-version.md)

### Issue type validation

- Issue type: Bug, ID **10020**
- Configured Bug issue type ID: **10020**
- Result: **Match**. Issue is a Bug, so triage continues.

### Metadata

| Field | Value |
|---|---|
| Issue key | ACME-511 |
| Web URL | https://mock-jira.example.com/browse/ACME-511 |
| Summary | Dark mode toggle does not persist across browser sessions |
| Status | New |
| Labels | reported-by-user |
| Component | sdlc-workflow |
| Affects Version/s | (none). The `versions` field is **not populated**, so Step 4.5.1 (keep/replace/augment) is skipped |

### Parsed sections (matched against template heading formats)

#### Required sections

| Section | Template heading | Found | Content |
|---|---|---|---|
| Description | `### **Issue Description**` | Yes | When a user enables dark mode via the settings panel and then closes and reopens the browser, the application reverts to light mode. The preference is not persisted. |
| Steps to Reproduce | `### **Steps to Reproduce**` | Yes | 1. Open the application in a browser. 2. Navigate to Settings > Appearance. 3. Toggle "Dark Mode" to ON. 4. Close the browser completely. 5. Reopen the browser and navigate back to the application. |
| Expected Result | `### **Expected Result**` | Yes | The application should load in dark mode, matching the user's last preference. |
| Actual Result | `### **Actual Result**` | Yes | The application loads in light mode. The dark mode toggle is reset to OFF. |
| Environment / Version | `### **Environment / Version**` | Yes (no usable version) | "Not sure which version — using whatever is deployed on staging." |
| Attachments | `### **Attachments**` | Yes | None. |

#### Optional sections

| Section | Template heading | Found | Content |
|---|---|---|---|
| Root Cause | `### **Root Cause**` | No | — |
| Suggested Fix | `### **Suggested Fix**` | No | — |

### Completeness check

All required sections are present, so triage continues.

### Environment / Version section

- Raw content: `Not sure which version — using whatever is deployed on staging.`
- The heading is present, so the section is not missing. Its content is vague:
  it gives no version number, no product-prefixed version, and no
  "version X.Y.Z" pattern. "Staging" names an environment, not a version.
- This is carried to Step 4.5, where it leads to the version gap (see
  version-resolution.md).
