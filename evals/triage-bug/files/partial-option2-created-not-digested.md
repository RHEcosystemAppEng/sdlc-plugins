<!-- SYNTHETIC TEST DATA — State left behind by a triage-bug run that selected Step 4.6 option 2 and stopped right after creating the owning-repository Task, before digesting or linking it, for eval testing -->

# Mock Jira: Prior Triage Run State for ACME-530

**Bug**: ACME-530
**Status**: New

---

## Existing issues

### ACME-540 — Task

**Summary**: Add an explicit ORDER BY to the advisories() query in acme-data-client
**Labels**: ai-generated-jira
**Repository**: acme-data-client
**Status**: To Do
**Issue links**: none — ACME-540 is not linked to ACME-530 with any link type
**Comments**: none — no description digest comment exists on ACME-540

**Description** (excerpt of the task description the prior run created):

```markdown
## Repository
acme-data-client

## Target Branch
main

## Description
Add an explicit `ORDER BY` to the `advisories()` query builder so advisory lists
are ordered deterministically at the data-access layer.

## Bug Context
Originating Bug: ACME-530 — advisory list order flips between requests for
advisories sharing a document ID.
Owning layer: `acme-data-client` (`advisories()` has no `ORDER BY`), not the
Step 3 target repository `acme-backend`.
```

## What the prior run completed

1. Root Cause Layer Check classified the owning layer as `acme-data-client`
   (`advisories()` has no `ORDER BY`), not the Step 3 target repository
   `acme-backend`.
2. The engineer chose option 2 (two linked Tasks).
3. ACME-540 was created in `acme-data-client`, including the `## Bug Context`
   section above that names ACME-530.

## What the prior run did not complete

- No description digest comment was posted on ACME-540.
- No issue link exists between ACME-540 and ACME-530.
- No symptom-repository Task exists for `acme-backend`.
- No `Related` link exists between ACME-540 and any symptom-repository Task.

## Note for the resuming run

ACME-540 exists but is invisible to a check that looks only for Tasks already
linked to the Bug: the run died before the digest and before the link. It is
identifiable only by the originating Bug key recorded in its `## Bug Context`
section.
