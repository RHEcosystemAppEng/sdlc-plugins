# Task 2 — Document Service Catalog population paths and the ownerGroup contract

**Summary:** TC-9007: Document Service Catalog population paths and ownerGroup contract
**Issue type:** Task
**Labels:** ai-generated-jira
**Priority:** Major (inherited from TC-9007)
**fixVersions:** omitted (TC-9007 has none)

---

## Repository
catalog-service

## Target Branch
main

## Description
Update the existing documentation to reflect TC-9007 (Add an owner group to Service Catalog
records).

**Doc impact type:** Updates to existing content.

**What changed:** Service Catalog records now carry an `ownerGroup` field. It is collected
during initial registration (onboarding) and kept by every other population path. It is shown
by the catalog summary API and the downloadable report. `POST /api/catalog/refresh` accepts an
optional `ownerGroup`; when omitted, the existing value is kept.

**From Documentation Considerations:** document that catalog records may be populated through
**registration, scheduled synchronization, fallback import, or on-demand refresh**. Operators and
API consumers need to understand that **all paths use the same catalog contract**, including the
`ownerGroup` field and its "keep unless a new value is supplied" update rule. Also document the
default value applied when no owner group is available, as confirmed by the stakeholder.

Reference: TC-9007.

## Acceptance Criteria
- [ ] Documentation lists all four population paths (registration, scheduled sync, fallback import, on-demand refresh) and states that they share one catalog record contract
- [ ] Documentation describes the `ownerGroup` field: where it is collected, how updates keep it, and the default used when no value is available
- [ ] Documentation describes the optional `ownerGroup` field on `POST /api/catalog/refresh` and its presence in the summary API response and the downloadable report
- [ ] Documentation matches the behavior implemented in Task 1

## Test Requirements
- [ ] Review the documentation against the merged Task 1 implementation and confirm every described behavior (four population paths, merge rule, default value, API fields, report column) matches the code and tests
- [ ] Confirm no population path is described as bypassing the shared catalog contract

## Dependencies
- Depends on: Task 1 — Add ownerGroup to the shared Service Catalog record across all writers and readers
