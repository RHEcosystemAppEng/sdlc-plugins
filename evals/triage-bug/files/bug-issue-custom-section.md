<!-- SYNTHETIC TEST DATA — mock Bug with a project-specific Failure Signature section using its configured heading -->

# Mock Jira Bug Issue

**Key**: ACME-551
**Summary**: plan-feature drops conventions with trailing heading whitespace
**Issue Type**: Bug (ID: 10020)
**Status**: New
**Component**: sdlc-workflow
**Affects Version/s**: (not set)
**Web URL**: https://mock-jira.example.com/browse/ACME-551

---

<!-- The description field begins below; the issue metadata above is not part of it. -->

### **Issue Description**

plan-feature silently omits a convention when its heading has trailing whitespace.

### **Steps to Reproduce**

1. Add trailing whitespace to the Migration Patterns heading in CONVENTIONS.md.
2. Run plan-feature for a feature requiring a foreign-key migration.

### **Expected Result**

The generated task references the Migration Patterns convention.

### **Actual Result**

The generated task omits the Migration Patterns convention.

# __failure fingerprint__

TRACE-CONVENTION-017: raw heading retains trailing spaces before lookup.

## Reporter Notes

This text is outside the Failure Signature section.
