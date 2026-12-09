<!-- SYNTHETIC TEST DATA — mock Bug with h2 heading aliases and no Actual Result -->

# Mock Jira Bug Issue

**Key**: ACME-550
**Summary**: plan-feature drops conventions with trailing heading whitespace
**Issue Type**: Bug (ID: 10020)
**Status**: New
**Component**: sdlc-workflow
**Affects Version/s**: (not set)
**Web URL**: https://mock-jira.example.com/browse/ACME-550

**Available Jira Versions**:

| Jira ID | Name | Released | Release Date |
|---------|------|----------|--------------|
| 62643 | RHTPA 0.9.0 | yes | 2025-06-15 |
| 62644 | RHTPA 1.0.0 | yes | 2025-09-01 |

---

<!-- The description field begins below; the issue metadata above is not part of it. -->

## Description

plan-feature silently omits a convention when its heading has trailing whitespace.

## **Reproduction Steps**

1. Add trailing whitespace to the Migration Patterns heading in CONVENTIONS.md.
2. Run plan-feature for a feature requiring a foreign-key migration.
3. Inspect the generated Implementation Notes for the missing convention.

## expected behavior

The generated task references the Migration Patterns convention.

## Environment

Product version: 0.9.0

## Screenshots

None.
