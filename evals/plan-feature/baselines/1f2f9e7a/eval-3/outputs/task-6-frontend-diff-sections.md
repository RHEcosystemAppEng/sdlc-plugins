# Task 6 — Render the six collapsible diff sections with critical-vulnerability highlighting

**Summary:** TC-9003: Render SBOM diff sections (tables, count badges, critical highlight, virtualization)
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
Render the comparison result on `/sbom/compare` (TC-9003) as six vertically stacked, collapsible sections in the Figma order — Added Packages, Removed Packages, Version Changes, New Vulnerabilities, Resolved Vulnerabilities, License Changes — each with a coloured count badge and a sortable data table. Rows in "New Vulnerabilities" with Critical severity are visually highlighted (MVP requirement "Highlight packages with new critical vulnerabilities"). Tables with more than 100 rows must be virtualized so large diffs do not freeze the browser (NFR).

## Files to Modify
- `src/pages/SbomComparePage/SbomComparePage.tsx` — render `DiffSection` components into the result slot created in Task 5
- `package.json` — add a virtualization dependency only if one is not already present (check for `@patternfly/react-virtualized-extension` or `react-window` first)

## Files to Create
- `src/pages/SbomComparePage/components/DiffSection.tsx` — generic `ExpandableSection` wrapper: title, coloured count badge, default-expanded when count > 0, skeleton while loading
- `src/pages/SbomComparePage/components/DiffTable.tsx` — generic composable PF `Table` with sortable columns and virtualization above 100 rows
- `src/pages/SbomComparePage/components/diffColumns.tsx` — column definitions for the six sections
- `src/pages/SbomComparePage/components/DiffSection.test.tsx` — component tests

## Implementation Notes
**Section specs (from Figma):**

| # | Section | Data key | Columns | Badge colour |
|---|---|---|---|---|
| 1 | Added Packages | `added_packages` | Package Name, Version, License, Advisories (count = `advisory_count`) | green |
| 2 | Removed Packages | `removed_packages` | Package Name, Version, License, Advisories (count) | red |
| 3 | Version Changes | `version_changes` | Package Name, Left Version, Right Version, Direction | blue |
| 4 | New Vulnerabilities | `new_vulnerabilities` | Advisory ID, Severity (`SeverityBadge`), Title, Affected Package | red |
| 5 | Resolved Vulnerabilities | `resolved_vulnerabilities` | Advisory ID, Severity, Title, Previously Affected Package | green |
| 6 | License Changes | `license_changes` | Package Name, Left License, Right License | yellow |

- `ExpandableSection` is expanded by default when the section has > 0 items, collapsed otherwise.
- Tables: composable PF `Table`, sortable columns, **no pagination**; virtualize when rows > 100.

**Custom sub-component specifications:**
- Count badge: PF `Badge` showing the item count; PF5 `Badge` has no colour variants, so render the coloured badges with PF `Label` (`isCompact`, `color="green" | "red" | "blue" | "gold"`) or a `Badge` with a PF colour token override — green = `--pf-v5-global--success-color--100`, red = `--pf-v5-global--danger-color--100`, blue = `--pf-v5-global--info-color--100`, yellow = `--pf-v5-global--warning-color--100` (map to nearest token; Figma "yellow" ≈ PF `gold`).
- Critical row highlight: rows in New Vulnerabilities whose severity is critical get a highlighted background — use the PF danger-tinted background token (`--pf-v5-global--palette--red-50`, nearest token to the Figma highlight) applied via a row className, plus keep the `SeverityBadge` for non-colour cue (accessibility).

**Data component rendering scope:**
- Each table inside its `ExpandableSection` → **per-context** — render only `comparison[<data key>]` for that section (e.g., the New Vulnerabilities table renders `comparison.new_vulnerabilities` only); do not merge or `flatMap` categories together.
- Count badge for each section → **per-context** — `comparison[<data key>].length`.
- There is no aggregated/summary table in the design.

**Display text vs API value mismatches:**
- `new_vulnerabilities[].severity` / `resolved_vulnerabilities[].severity`: Figma shows "Critical" (title case) but the API returns lowercase `"critical"` — **frontend mapping needed**; pass the value through `SeverityBadge` / `src/utils/severityUtils.ts`, which already map severity levels (Critical/High/Medium/Low) — verify they accept lowercase input and normalise if not: `{ critical: "Critical", high: "High", medium: "Medium", low: "Low" }`. Use the same normalised value for the critical-row check (compare case-insensitively).
- `version_changes[].direction`: API returns `"upgrade"` / `"downgrade"`; Figma column header "Direction (upgrade/downgrade)" — **frontend mapping needed** for display: `{ upgrade: "Upgrade", downgrade: "Downgrade" }` (optionally with an arrow-up / arrow-down icon).
- Package names, versions, licenses, advisory IDs and titles are displayed verbatim — **no mismatch**.
- Advisories column header "Advisories (count)" renders `advisory_count` (number) — no mapping.

**Sorting:** sort severity using the ordering in `src/utils/severityUtils.ts`, not alphabetically.

Per CONVENTIONS.md §Component library: use PF5 `ExpandableSection`, `Badge`/`Label`, composable `Table`, `Skeleton`.
Applies: task creates `src/pages/SbomComparePage/components/DiffSection.tsx` matching the convention's `.tsx` UI component scope.

Per CONVENTIONS.md §Page structure: page-specific components go in `src/pages/SbomComparePage/components/`.
Applies: task creates `src/pages/SbomComparePage/components/DiffTable.tsx` matching the convention's page `components/` subdirectory scope.

Per CONVENTIONS.md §Shared components: reuse `SeverityBadge` from `src/components/` rather than creating a new severity indicator.
Applies: task creates `src/pages/SbomComparePage/components/diffColumns.tsx` matching the convention's `.tsx` component scope.

Per CONVENTIONS.md §Naming: PascalCase component files; camelCase for non-component modules (`diffColumns.tsx`).
Applies: task creates `src/pages/SbomComparePage/components/DiffSection.tsx` matching the convention's component naming scope.

Per CONVENTIONS.md §Testing: Vitest + React Testing Library with the MSW fixture from Task 4.
Applies: task creates `src/pages/SbomComparePage/components/DiffSection.test.tsx` matching the convention's Vitest test scope.

**Project constraints (docs/constraints.md):** §1 (1.4, 1.5), §2 (2.1–2.3), §3 (`--base TC-9003`, 3.2, 3.3), §5 (5.1–5.8).

## Reuse Candidates
- `src/components/SeverityBadge.tsx` — severity badge (Figma explicitly reuses it)
- `src/utils/severityUtils.ts` — severity ordering and colour mapping; use for sort order and critical detection
- `src/pages/SbomDetailPage/components/PackageTable.tsx` — existing package table (columns name/version/license) — reuse its column rendering for Added/Removed
- `src/pages/SbomDetailPage/components/AdvisoryList.tsx` — existing advisory rendering for an SBOM — reuse for New/Resolved Vulnerabilities rows
- `tests/mocks/fixtures/sbom-compare.json` — fixture from Task 4 (includes >100 rows and a critical advisory)

## Acceptance Criteria
- [ ] Six sections render in Figma order with correct titles, columns, and badge colours
- [ ] Each section's count equals the length of its own data array (per-context)
- [ ] Sections with > 0 items are expanded by default; empty ones are collapsed
- [ ] New Vulnerabilities rows with severity `critical` have the highlighted background; others do not
- [ ] Severity renders as "Critical/High/Medium/Low" via `SeverityBadge`, direction renders as "Upgrade/Downgrade"
- [ ] Columns are sortable; severity sorts by severity order
- [ ] Tables with > 100 rows are virtualized (only visible rows are in the DOM); no pagination controls
- [ ] Skeletons appear in each section while loading

## Test Requirements
- [ ] Test: each section shows the correct count and rows from the fixture
- [ ] Test: critical new-vulnerability row has the highlight class; a high-severity row does not
- [ ] Test: lowercase API severity is displayed in title case
- [ ] Test: section with zero items is collapsed, section with items is expanded
- [ ] Test: with 150 added packages, fewer than 150 rows are rendered in the DOM (virtualization)
- [ ] Test: clicking a sortable header reorders rows

## Verification Commands
- `npx vitest run src/pages/SbomComparePage` — tests pass

## Dependencies
- Depends on: Task 1 — Create feature branch TC-9003 from main
- Depends on: Task 5 — Add SBOM comparison page shell, toolbar selectors and URL-shareable state
