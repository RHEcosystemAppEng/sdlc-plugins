## Repository
trustify-backend

## Target Branch
main

## Description
Document the license compliance report feature delivered by TC-9004 (Add license compliance report endpoint).

What changed: a new endpoint `GET /api/v2/sbom/{id}/license-report` returns all packages of an SBOM (including transitive dependencies) grouped by license, with a `compliant` flag per group computed from a configurable JSON license policy (`license-policy.json`).

Doc impact type: **New Content** — document the endpoint and the license policy configuration.

Details from Documentation Considerations:
- User purpose: compliance officers need to understand how to configure policies and interpret reports.
- Reference material: SPDX license list, existing package data model documentation.
- Customer considerations: license policy configuration must be documented; organizations may have different compliance policies.

Content should cover: endpoint request/response format, how to edit and point the server at a custom policy file, allow/deny semantics (including that unknown or missing licenses are reported as non-compliant), and an example CI gate (UC-2) that fails a build when any group has `compliant: false`.

Feature reference: TC-9004.

## Acceptance Criteria
- [ ] Documentation describes `GET /api/v2/sbom/{id}/license-report`, its response shape, and error responses (404 for unknown SBOM)
- [ ] Documentation explains the license policy file format, its default location, how to configure a custom path, and allow/deny/unknown-license semantics using SPDX identifiers
- [ ] Documentation includes guidance on interpreting reports and an example CI/CD compliance gate
- [ ] Documentation matches the implemented behavior

## Test Requirements
- [ ] Verify every documented field and status code against the implemented endpoint
- [ ] Verify the documented policy example loads successfully and produces the described compliant/non-compliant results
- [ ] Verify the CI gate example works against a running instance

## Dependencies
- Depends on: Task 1 — Add configurable license compliance policy
- Depends on: Task 2 — Implement license report aggregation service
- Depends on: Task 3 — Add license report REST endpoint
