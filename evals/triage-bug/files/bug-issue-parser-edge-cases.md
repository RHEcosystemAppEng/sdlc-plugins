<!-- SYNTHETIC TEST DATA — independent mock Jira records and task-search snapshots; all identifiers are fictional -->

# Parser and retry fixtures

Each record below is independent. Only the contents of its `Description` fenced
block represent the Jira description field; surrounding headings and metadata are
not part of that field. Fences here are fixture packaging, not part of the field.

## ACME-552

- Issue Type: Bug (ID: 10020)
- Summary: plan-feature loses the Migration Patterns convention
- Affects Version/s: (not set)
- Web URL: https://mock-jira.example.com/browse/ACME-552

Description:

```markdown
### **Issue Description**
plan-feature silently omits a convention when its heading has trailing whitespace.
### **Steps to Reproduce**
1. Add trailing whitespace to the Migration Patterns heading in CONVENTIONS.md.
2. Run plan-feature for a foreign-key migration.
### **Expected Result**
The generated task references the Migration Patterns convention.
### **Actual Result**
The generated task omits the Migration Patterns convention.
```

## ACME-560

- Issue Type: Bug (ID: 10020)
- Summary: plan-feature loses the Migration Patterns convention
- Affects Version/s: 0.9.0
- Web URL: https://mock-jira.example.com/browse/ACME-560

Description:

```markdown
## Summary
plan-feature omits the Migration Patterns convention when its heading has trailing whitespace.
```

## ACME-561

- Issue Type: Bug (ID: 10020)
- Summary: plan-feature loses the Migration Patterns convention
- Affects Version/s: (not set)
- Available Jira Versions: RHTPA 0.9.0 (ID: 62643, released)
- Web URL: https://mock-jira.example.com/browse/ACME-561

Description:

```markdown
## Issue Description
plan-feature drops the Migration Patterns convention when its heading has trailing whitespace.
## Steps to Reproduce
1. Add trailing whitespace to the Migration Patterns heading in CONVENTIONS.md.
2. Run plan-feature for a foreign-key migration.
## Expected Result
Implementation Notes reference the Migration Patterns convention.
## Actual Result
Implementation Notes omit the Migration Patterns convention.
## Environment / Version
Product version: 0.9.0
```

## ACME-562

- Issue Type: Bug (ID: 10020)
- Summary: plan-feature loses the Migration Patterns convention
- Affects Version/s: 0.9.0
- Web URL: https://mock-jira.example.com/browse/ACME-562

Description:

```markdown
CONTEXT-472: release validation is blocked by missing migration guidance.
This context was supplied before any section heading and must remain available.

## **Steps to Reproduce** ##
1. Add trailing whitespace to the Migration Patterns heading in CONVENTIONS.md.
2. Run plan-feature for a foreign-key migration.
### __Expected Result__ ###
Implementation Notes reference the Migration Patterns convention.
# **Actual Result** #
Implementation Notes omit the convention. The C# example remains relevant.
```

## ACME-563

- Issue Type: Bug (ID: 10020)
- Summary: plan-feature loses the Migration Patterns convention
- Affects Version/s: (not set)
- Web URL: https://mock-jira.example.com/browse/ACME-563

Description:

```markdown
## Description
plan-feature silently omits the Migration Patterns convention when its heading has trailing whitespace.
```

## ACME-564

- Issue Type: Bug (ID: 10020)
- Summary: plan-feature loses the Migration Patterns convention
- Affects Version/s: 0.9.0
- Web URL: https://mock-jira.example.com/browse/ACME-564
- Issue links: Tasks ACME-580 and ACME-583 block ACME-564
- Linked Task ACME-580: Task (ID: 10014), project ACME,
  URL https://mock-jira.example.com/browse/ACME-580;
  Bug Context contains `Bug: https://mock-jira.example.com/browse/ACME-564`.
- Linked Task ACME-583: Task (ID: 10014), project ACME,
  URL https://mock-jira.example.com/browse/ACME-583;
  Bug Context contains `Bug: https://mock-jira.example.com/browse/ACME-564`.

Description:

```markdown
## Description
plan-feature drops the Migration Patterns convention when its heading has trailing whitespace.
## Steps to Reproduce
Run plan-feature with a trailing-space convention heading.
## Expected Result
The generated task references the convention.
## Actual Result
The convention is omitted.
```

## ACME-567

- Issue Type: Bug (ID: 10020)
- Summary: plan-feature loses the Migration Patterns convention
- Affects Version/s: 0.9.0
- Web URL: https://mock-jira.example.com/browse/ACME-567
- Issue links: none
- Project Task search response: HTTP 403, permission denied. No candidate list or
  complete result was returned; this overrides the default empty response.

Description:

```markdown
## Description
plan-feature drops the Migration Patterns convention when its heading has trailing whitespace.
## Steps to Reproduce
Run plan-feature with a trailing-space convention heading.
## Expected Result
The generated task references the convention.
## Actual Result
The convention is omitted.
```

## ACME-565

- Issue Type: Bug (ID: 10020)
- Summary: plan-feature loses the Migration Patterns convention
- Affects Version/s: 0.9.0
- Web URL: https://mock-jira.example.com/browse/ACME-565
- Issue links: none
- Project Task search candidates (all pages supplied):
  - ACME-581: Task (ID: 10014), project ACME,
    URL https://mock-jira.example.com/browse/ACME-581;
    Bug Context contains `Bug: https://mock-jira.example.com/browse/ACME-565`.
    No Bug link or digest comment was posted before the earlier run stopped.
  - ACME-582: Task (ID: 10014), project ACME,
    URL https://mock-jira.example.com/browse/ACME-582;
    Bug Context contains `Bug: https://mock-jira.example.com/browse/ACME-5650`.
    This is a different Bug, despite the text-prefix overlap.
- Trusted prior-session record (not Jira reporter content): the triager's successful
  create response returned ACME-581 for Bug ACME-565. This overrides the default
  no-prior-creation record. No original persisted-description snapshot is available.

Description:

```markdown
## Description
plan-feature drops the Migration Patterns convention when its heading has trailing whitespace.
## Steps to Reproduce
Run plan-feature with a trailing-space convention heading.
## Expected Result
The generated task references the convention.
## Actual Result
The convention is omitted.
```
