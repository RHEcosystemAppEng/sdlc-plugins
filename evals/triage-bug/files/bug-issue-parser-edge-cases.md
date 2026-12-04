<!-- SYNTHETIC TEST DATA — independent mock Jira records for description parsing; all identifiers are fictional -->

# Parser fixtures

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
