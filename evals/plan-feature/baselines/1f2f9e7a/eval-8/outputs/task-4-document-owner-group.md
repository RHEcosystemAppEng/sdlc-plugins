**Summary:** TC-9007: Document the ownerGroup field on Service Catalog records
**Epic:** TC-9007: Owner group display and documentation
**Labels:** ai-generated-jira
**Priority:** Major (inherited from TC-9007)
**fixVersions:** (omitted, because TC-9007 has none)

## Repository
catalog-service

## Target Branch
main

## Description
Update the operator and API consumer documentation for TC-9007 ("Add an owner group to Service Catalog records").

- **Doc impact type:** Updates to existing content
- **What changed:** Service Catalog records gain an `ownerGroup` field. It is collected during initial registration (onboarding), kept on updates unless a new value is supplied, and shown in the catalog summary API and the downloadable report.
- **Documentation Considerations from TC-9007:** document that catalog records may be populated through registration, scheduled synchronization, fallback import or on-demand refresh. Operators and API consumers need to understand that all of these paths use the same catalog contract.
- **Caveat (scope conflict):** the TC-9007 impact map records an unresolved scope decision on whether the non-registration population paths populate or preserve `ownerGroup`. The documentation must state accurately which paths are guaranteed to set `ownerGroup` once that decision is made. Until then, it must not claim that `ownerGroup` is guaranteed for records populated outside registration.

## Acceptance Criteria
- [ ] Documentation describes the `ownerGroup` field, its meaning, and that it is collected at registration
- [ ] Documentation describes that `ownerGroup` appears in the summary API response and the downloadable report, and how a missing value is represented
- [ ] Documentation lists the catalog population paths (registration, scheduled synchronization, fallback import, on-demand refresh) and that they share one catalog contract
- [ ] Documentation's statements about `ownerGroup` on non-registration paths match the resolved scope decision recorded on TC-9007

## Test Requirements
- [ ] Review the documentation against the behavior implemented in Tasks 1–3 (field name, update-preservation semantics, null/empty rendering) and confirm it is accurate
- [ ] Confirm no documentation statement claims `ownerGroup` coverage that the implemented tasks do not provide

## Dependencies
- Depends on: Task 1 — Add optional ownerGroup field and preserve-on-update semantics to the Service Catalog store
- Depends on: Task 2 — Collect ownerGroup during service registration
- Depends on: Task 3 — Show ownerGroup in the catalog summary API and downloadable report
