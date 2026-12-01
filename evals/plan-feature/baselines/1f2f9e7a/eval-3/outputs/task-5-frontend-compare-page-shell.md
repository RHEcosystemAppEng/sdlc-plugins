# Task 5 — Add /sbom/compare page with SBOM selectors, URL state, empty and loading states

**Summary:** TC-9003: Add SBOM comparison page shell, toolbar selectors and URL-shareable state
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
Create the new comparison page at `/sbom/compare` (TC-9003) per the Figma "SBOMCompare → Comparison View" design: a header toolbar with left/right SBOM selectors and a Compare button, a URL that encodes both SBOM IDs so comparisons are bookmarkable/shareable (UC-2), an empty state when no comparison has been requested, and a loading state while the diff loads. The diff section content is rendered by Task 6; this task provides the page, toolbar, routing, and state wiring and renders a placeholder slot for the sections.

## Files to Modify
- `src/routes.tsx` — add lazy-loaded route `/sbom/compare` → `SbomComparePage`

## Files to Create
- `src/pages/SbomComparePage/SbomComparePage.tsx` — page component: reads `left`/`right` from `useSearchParams`, calls `useSbomComparison`, renders toolbar + empty/loading/error/result states
- `src/pages/SbomComparePage/components/CompareToolbar.tsx` — two PatternFly `Select` (single, typeahead) SBOM selectors, "Compare" primary button, slot for the Export dropdown (Task 8)
- `src/pages/SbomComparePage/SbomComparePage.test.tsx` — page tests

## Implementation Notes
**Figma layout (header toolbar):**
- Left / right SBOM selector: PatternFly `Select` (single, typeahead), option label "`<sbom name>` v`<version>`" (e.g., "my-product-sbom v2.3.1"); options come from the existing `useSboms` hook. Pre-populate from URL query params `left` / `right`.
- "Compare" button: `variant="primary"`, disabled until both selectors have values. Clicking it writes `?left=<id>&right=<id>` to the URL via `setSearchParams` — the URL is the single source of truth; the query is driven by the URL params so a pasted URL loads the comparison directly without clicking Compare (UC-2).
- The whole toolbar is disabled while the comparison request is in flight.
- Leave a slot for the "Export" dropdown (implemented in Task 8).

**Empty state** (no `left`/`right` in URL): PatternFly `EmptyState` with icon `CodeBranchIcon` (Figma's `ComparisonIcon` has no PF equivalent — use the documented fallback), title "Select two SBOMs to compare", body "Choose an SBOM for each side and click Compare to see what changed." Reuse/extend `src/components/EmptyStateCard.tsx` if it accepts icon/title/body props.

**Loading state:** each of the six diff section placeholders renders a PatternFly `Skeleton` while `isLoading`.

**Error state (fail-closed):** if the hook returns an error (400/404/500), render an error alert (e.g., "One or both SBOMs could not be found") — never fall through to an empty-diff rendering.

**Same-product guidance:** the feature notes both SBOMs should be from the same product. No backend product relationship was identified, so do not block; this is recorded as an open question in the impact map.

**Backend API contracts** (consumed via Task 4's hook; listed for verification):
- `GET /api/v2/sbom/compare?left={id1}&right={id2}` → `SbomComparison` (`added_packages`, `removed_packages`, `version_changes`, `new_vulnerabilities`, `resolved_vulnerabilities`, `license_changes`); 400 missing param, 404 unknown ID — trustify-backend `modules/fundamental/src/sbom/endpoints/compare.rs` (Task 3).
- `GET /api/v2/sbom` → `{ items: SbomSummary[], total: number }` — trustify-backend `modules/fundamental/src/sbom/endpoints/list.rs`, via existing `useSboms`. The selector needs name + version from `SbomSummary`; if the list is paginated, request a page size large enough for the typeahead or pass the typeahead text as a filter.

Verify these contracts against the backend repo during implementation using the implement-task cross-repo API verification step.

Per CONVENTIONS.md §Page structure: create `src/pages/SbomComparePage/` with the main component, a test file, and a `components/` subdirectory for page-specific components (follow the existing `SbomDetailPage/` layout; the existing page directories use PascalCase, so match them rather than the kebab-case directory rule).
Applies: task creates `src/pages/SbomComparePage/SbomComparePage.tsx` matching the convention's `src/pages/<Page>/` page directory scope.

Per CONVENTIONS.md §Routing: register the page as a lazy-loaded route in `src/routes.tsx` using React Router v6, like the existing page routes.
Applies: task modifies `src/routes.tsx` matching the convention's route-definition scope.

Per CONVENTIONS.md §Component library: use PF5 `Select`, `Button`, `EmptyState`, `Skeleton`, `Toolbar` — no custom replacements.
Applies: task creates `src/pages/SbomComparePage/components/CompareToolbar.tsx` matching the convention's `.tsx` UI component scope.

Per CONVENTIONS.md §Naming: PascalCase component files (`SbomComparePage.tsx`, `CompareToolbar.tsx`).
Applies: task creates `src/pages/SbomComparePage/components/CompareToolbar.tsx` matching the convention's component naming scope.

Per CONVENTIONS.md §Testing: Vitest + React Testing Library, API mocked with MSW.
Applies: task creates `src/pages/SbomComparePage/SbomComparePage.test.tsx` matching the convention's Vitest test scope.

**Project constraints (docs/constraints.md):** §1 (1.4, 1.5), §2 (2.1–2.3), §3 (`--base TC-9003`, 3.2, 3.3), §5 (5.1–5.8).

## Reuse Candidates
- `src/hooks/useSboms.ts` — SBOM list for selector options (Figma explicitly calls for this hook)
- `src/hooks/useSbomComparison.ts` — created in Task 4
- `src/components/EmptyStateCard.tsx` — existing empty-state placeholder
- `src/components/LoadingSpinner.tsx` — loading indicator if a page-level indicator is needed in addition to section skeletons
- `src/pages/SbomDetailPage/SbomDetailPage.tsx` — page + `components/` structure to mirror
- `src/pages/SbomListPage/SbomListPage.test.tsx` — page test setup with MSW

## Acceptance Criteria
- [ ] `/sbom/compare` route renders `SbomComparePage` (lazy-loaded)
- [ ] Without query params, the empty state with the Figma title/body and `CodeBranchIcon` is shown
- [ ] Both selectors list SBOMs as "name vVersion" from `useSboms`, with typeahead
- [ ] Compare button is disabled until both selectors have values
- [ ] Clicking Compare updates the URL to `?left=<id>&right=<id>`
- [ ] Opening `/sbom/compare?left=<id1>&right=<id2>` directly pre-populates both selectors and loads the comparison without further interaction
- [ ] While loading, section skeletons are shown and the toolbar is disabled
- [ ] A failed comparison (404/400/500) shows an error, not an empty diff

## Test Requirements
- [ ] Test: renders empty state when no params
- [ ] Test: Compare disabled with one selection, enabled with two
- [ ] Test: clicking Compare sets `left`/`right` search params
- [ ] Test: rendering with `?left=a&right=b` triggers the compare request and pre-fills selectors
- [ ] Test: loading state shows skeletons and disables toolbar
- [ ] Test: MSW 404 → error alert rendered, no diff sections with zero counts (fail-closed)

## Verification Commands
- `npx vitest run src/pages/SbomComparePage` — tests pass

## Dependencies
- Depends on: Task 1 — Create feature branch TC-9003 from main
- Depends on: Task 4 — Add SBOM comparison API types, compareSboms() and useSbomComparison hook
