<!-- Jira metadata: Summary="Add /remediation dashboard page with summary cards and progress chart" | Type=Task | Parent=EPIC-B (TC-9006: trustify-ui) | additional_fields={"labels":["ai-generated-jira"],"priority":{"name":"Major"},"fixVersions":[{"name":"RHTPA 1.5.0"}]} -->

## Repository
trustify-ui

## Target Branch
main

## Description
Add the TC-9006 remediation dashboard page at `/remediation` with summary cards (total Open, In Progress, Resolved) and a progress chart showing the remediation trend over the past 30 days (UC-1 steps 1–3). The page provides the layout slot for the filterable vulnerability table added in Task 7.

## Files to Modify
- `src/routes.tsx` — add lazy-loaded `/remediation` route
- `src/App.tsx` — add a "Remediation" navigation entry if navigation is defined here (verify at implementation time)

## Files to Create
- `src/pages/RemediationDashboardPage/RemediationDashboardPage.tsx` — page component composing cards, chart and table slot
- `src/pages/RemediationDashboardPage/RemediationDashboardPage.test.tsx` — page tests
- `src/pages/RemediationDashboardPage/components/RemediationSummaryCards.tsx` — Open / In Progress / Resolved cards
- `src/pages/RemediationDashboardPage/components/RemediationTrendChart.tsx` — 30-day trend chart

## Implementation Notes
- Data: `useRemediationSummary()` and `useRemediationTrend(30)` from Task 5. Card values come from `summary.by_status.{open,in_progress,resolved}`.
- No Figma mockups are available: use PatternFly 5 `PageSection`, `Gallery`/`Grid` + `Card` for cards, and a PatternFly chart (`ChartArea`/`ChartLine` stacked by status) for the trend. Verify `@patternfly/react-charts` is present in `package.json`; if missing, adding it is in scope and must be called out in the PR.
- Display-label mapping (API value → label): `open` → "Open", `in_progress` → "In Progress", `resolved` → "Resolved". Format chart dates with `src/utils/formatDate.ts`.
- Show `LoadingSpinner` while loading and `EmptyStateCard` when `summary.total === 0`; render an error state when a query fails rather than showing zeros.
- Per CONVENTIONS.md §Page structure: page directory under `src/pages/` with main component, test file and `components/` subdirectory. Applies: task modifies `src/pages/RemediationDashboardPage/RemediationDashboardPage.tsx` matching the convention's `src/pages/**` scope. Example: `src/pages/SbomDetailPage/`.
- Per CONVENTIONS.md §Routing: React Router v6 with lazy-loaded page components. Applies: task modifies `src/routes.tsx` matching the convention's route definition scope.
- Per CONVENTIONS.md §Component library: all UI uses PatternFly 5 equivalents. Applies: task modifies `src/pages/RemediationDashboardPage/components/RemediationSummaryCards.tsx` matching the convention's `.tsx` component scope.
- Per CONVENTIONS.md §Naming: PascalCase components. Applies: task modifies `src/pages/RemediationDashboardPage/components/RemediationTrendChart.tsx` matching the convention's component naming scope.
- Per CONVENTIONS.md §Testing: Vitest + RTL with MSW. Applies: task modifies `src/pages/RemediationDashboardPage/RemediationDashboardPage.test.tsx` matching the convention's unit test scope. Example: `src/pages/SbomListPage/SbomListPage.test.tsx`.
- Constraints (docs/constraints.md): §1.4/§1.5; §2.1–2.3; §3.1–3.3 (`--base main`); §5.1–5.4.

## Reuse Candidates
- `src/components/LoadingSpinner.tsx` — loading state
- `src/components/EmptyStateCard.tsx` — empty state
- `src/utils/formatDate.ts` — date formatting for chart axis
- `src/pages/SbomListPage/SbomListPage.tsx` — page layout pattern

## Acceptance Criteria
- [ ] Navigating to `/remediation` renders the dashboard page (lazy-loaded route)
- [ ] Three summary cards show Open, In Progress and Resolved counts from the summary endpoint
- [ ] Trend chart renders 30 daily points split by status
- [ ] Loading, empty and error states are handled
- [ ] Page is reachable from the application navigation

## Test Requirements
- [ ] Page test: cards render the counts from the MSW summary fixture
- [ ] Page test: chart renders with trend fixture data
- [ ] Page test: empty summary shows the empty state; API error shows an error state

## Verification Commands
- `npm run test -- RemediationDashboardPage` — tests pass
- `npx tsc --noEmit` — no type errors

## Dependencies
- Depends on: Task 5 — Add remediation API client, models, hooks and MSW mocks
