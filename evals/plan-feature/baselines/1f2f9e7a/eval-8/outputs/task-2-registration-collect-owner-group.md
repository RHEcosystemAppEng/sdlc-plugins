**Summary:** TC-9007: Collect ownerGroup during service registration
**Epic:** TC-9007: Owner group capture and persistence
**Labels:** ai-generated-jira
**Priority:** Major (inherited from TC-9007)
**fixVersions:** (omitted, because TC-9007 has none)

## Repository
catalog-service

## Target Branch
main

## Description
Collect the `ownerGroup` value during initial service onboarding and persist it on the Service Catalog record that registration creates. This covers TC-9007 Requirement 1 ("A registered service record includes its `ownerGroup`") for the registration path.

Scope note: TC-9007 AC1 ("every record has an `ownerGroup` after creation or update") also applies to records written by other population paths. Those paths are an unresolved scope conflict in the TC-9007 impact map. This task covers the registration path only.

## Files to Modify
- `src/workflows/registration.py` — accept `ownerGroup` as onboarding input and pass it to the store create helper
- `tests/workflows/test_registration.py` — add registration tests for `ownerGroup`

## Implementation Notes
- `src/workflows/registration.py` adds a service to the catalog during initial registration. Thread `ownerGroup` from the registration input through to the existing store create call. Use the `ownerGroup` parameter added to `src/catalog/store.py` in Task 1; do not write to persistence directly.
- Registration is the onboarding flow where owner group is collected. Validate there that a non-empty `ownerGroup` is supplied, using the input validation pattern the module already uses for other required registration fields. Fail registration with the existing error style rather than creating a record with no owner group.
- Keep the rest of registration behavior unchanged (ID assignment, other fields).
- Constraints (docs/constraints.md): §5.1, §5.2, §5.3, §5.4; §2.1–2.3 commit rules; §3.1–3.3 PR rules.

## Reuse Candidates
- `src/catalog/store.py` create helper (extended in Task 1) — the only persistence entry point registration should use
- Existing required-field validation in `src/workflows/registration.py` — reuse it for `ownerGroup`

## Acceptance Criteria
- [ ] Registering a service with an `ownerGroup` creates a catalog record whose stored `ownerGroup` equals the supplied value
- [ ] Registration without an `ownerGroup` (missing or empty) is rejected with the module's existing validation error, and no record is created
- [ ] Record ID assignment and all other registration behavior are unchanged

## Test Requirements
- [ ] `tests/workflows/test_registration.py`: register with `ownerGroup`, then assert the persisted record has that `ownerGroup`
- [ ] `tests/workflows/test_registration.py`: register without `ownerGroup` (and with an empty string), then assert a validation error and that no record is persisted
- [ ] `tests/workflows/test_registration.py`: existing registration tests still pass, with fixtures updated to include `ownerGroup` where required

## Dependencies
- Depends on: Task 1 — Add optional ownerGroup field and preserve-on-update semantics to the Service Catalog store
