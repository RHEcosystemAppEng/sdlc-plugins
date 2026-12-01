# Task 7 — Add "Compare selected" action to the SBOM list page

**Summary:** TC-9003: Add two-SBOM selection and "Compare selected" action to SbomListPage
**Issue type:** Task
**Labels:** ai-generated-jira
**Priority:** Critical (inherited from TC-9003)
**Fix Versions:** RHTPA 1.5.0 (inherited from TC-9003)
**Parent:** none (no Epic-level type discovered)

---

## Repository
trustify-ui

## Target Branch
TC-9003

## Description
Implement the entry point of UC-1 for TC-9003: on the SBOM list page users select two SBOMs using row checkboxes and click "Compare selected", which navigates to `/sbom/compare?left={id1}&right={id2}`.

## Files to Modify
- `src/pages/SbomListPage/SbomListPage.tsx` — add row selection checkboxes and a "Compare selected" toolbar button
- `src/pages/SbomListPage/SbomListPage.test.tsx` — tests for selection and navigation
- `tests/e2e/sbom-list.spec.ts` — E2E scenario: select two SBOMs → Compare → comparison page loads

## Implementation Notes
- Use PF composable `Table` row selection (`select={{ rowIndex, onSelect, isSelected }}`) on the existing SBOM table.
- "Compare selected" button: enabled only when exactly two SBOMs are selected; place it in the existing toolbar (`src/components/FilterToolbar.tsx` if it exposes an actions slot, otherwise a `ToolbarItem` next to it).
- Ordering: `left` = the first-selected SBOM, `right` = the second-selected (record selection order). Document the choice in a code comment; users can swap sides on the compare page.
- Navigate with React Router `useNavigate()` to `/sbom/compare?left=<id1>&right=<id2>` — never `window.location` assignments.
- Selection is local UI state (`useState`); no server state involved.

**Backend API contracts:**
- `GET /api/v2/sbom` → `{ items: SbomSummary[], total: number }` (trustify-backend `modules/fundamental/src/sbom/endpoints/list.rs`) — existing, unchanged; row IDs come from `SbomSummary.id`.
- The navigation target calls `GET /api/v2/sbom/compare?left={id1}&right={id2}` (trustify-backend `modules/fundamental/src/sbom/endpoints/compare.rs`, Task 3) — the query param names must be exactly `left` and `right`.

Verify these contracts against the backend repo during implementation using the implement-task cross-repo API verification step.

Per CONVENTIONS.md §Component library: use PF5 table row selection and `Button`/`ToolbarItem`.
Applies: task modifies `src/pages/SbomListPage/SbomListPage.tsx` matching the convention's `.tsx` UI component scope.

Per CONVENTIONS.md §Routing: navigate with React Router v6 (`useNavigate`).
Applies: task modifies `src/pages/SbomListPage/SbomListPage.tsx` matching the convention's React Router page scope.

Per CONVENTIONS.md §Testing: unit tests with Vitest + React Testing Library; E2E with Playwright.
Applies: task modifies `tests/e2e/sbom-list.spec.ts` matching the convention's Playwright E2E test scope.

**Project constraints (docs/constraints.md):** §1 (1.4, 1.5), §2 (2.1–2.3), §3 (`--base TC-9003`, 3.2, 3.3), §5 (5.1–5.8).

## Reuse Candidates
- `src/components/FilterToolbar.tsx` — existing PF toolbar on the list page; add the action there
- `src/hooks/useSboms.ts` — existing list data (no change)
- `tests/e2e/sbom-list.spec.ts` — existing Playwright SBOM list scenario to extend

## Acceptance Criteria
- [ ] SBOM list rows have selection checkboxes
- [ ] "Compare selected" is disabled with 0, 1, or 3+ selections and enabled with exactly 2
- [ ] Clicking it navigates to `/sbom/compare?left=<first>&right=<second>`
- [ ] Existing list filtering, sorting, and deletion behaviour is unchanged

## Test Requirements
- [ ] Unit test: button disabled/enabled by selection count
- [ ] Unit test: click navigates to the compare URL with correct `left`/`right`
- [ ] E2E test: select two SBOMs, click Compare selected, comparison page renders sections

## Verification Commands
- `npx vitest run src/pages/SbomListPage` — tests pass
- `npx playwright test tests/e2e/sbom-list.spec.ts` — E2E passes

## Dependencies
- Depends on: Task 1 — Create feature branch TC-9003 from main
- Depends on: Task 5 — Add SBOM comparison page shell, toolbar selectors and URL-shareable state
