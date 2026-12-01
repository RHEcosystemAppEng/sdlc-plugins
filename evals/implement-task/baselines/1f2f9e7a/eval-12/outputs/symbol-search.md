# Symbol Deduplication Analysis — TC-9210

Performed per implement-task Step 4 (search for existing utilities/constants) and
Step 6 **Reuse** rules, re-confirmed in Step 9 check 5 (Duplication).

## 1. What I searched for

Target symbol: the severity ordering constant needed to sort remediations
Critical > High > Medium > Low > None.

Naming variants searched (Step 6 Reuse requires checking variants):

| Variant | Purpose |
|---|---|
| `SEVERITY_ORDER` | Rust `const`/`static` convention (name given in task) |
| `severity_order` | snake_case fn/variable form (e.g. `fn severity_order(..)`) |
| `SeverityOrder` | type / enum form |
| `SEVERITY_RANK`, `SEVERITY_WEIGHT`, `severity_rank` | synonyms for numeric sort weights |
| `enum Severity` / `impl Ord for Severity` | an existing ordered type that would make a string constant unnecessary |
| `"critical", "high", "medium", "low"` | string-literal pattern to catch inline, unnamed copies |

Tools (as they would be invoked against `serena_backend`, per the Repository Registry):

```
mcp__serena_backend__find_symbol(name_path_pattern="SEVERITY_ORDER", include_body=true)
mcp__serena_backend__find_symbol(name_path_pattern="severity_order")
mcp__serena_backend__find_symbol(name_path_pattern="SeverityOrder")
mcp__serena_backend__find_symbol(name_path_pattern="Severity")
mcp__serena_backend__search_for_pattern(substring_pattern="(?i)severity_?(order|rank|weight)")
mcp__serena_backend__search_for_pattern(substring_pattern="\"critical\",\\s*\"high\",\\s*\"medium\"")
mcp__serena_backend__find_referencing_symbols(name_path="SEVERITY_ORDER",
    relative_path="modules/fundamental/src/advisory/service/advisory.rs")
```

Search scope: whole repo, with priority on `modules/fundamental/src/` (the crate that
owns both `sbom` and `advisory`), `common/src/` (shared helpers), and `entity/src/`.

## 2. Where it was found

- **Definition**: `modules/fundamental/src/advisory/service/advisory.rs`
  ```rust
  SEVERITY_ORDER: &[&str] = &["critical", "high", "medium", "low", "none"]
  ```
  (source: task Description + Implementation Notes; the file is listed in the repo
  structure as `AdvisoryService: fetch, list, search`.)
- **Semantics**: position in the slice is the priority (index 0 = most severe).
  Lower-case strings, so comparisons must be case-insensitive against
  `AdvisorySummary.severity`.
- **No other definitions** expected in `sbom/`, `common/`, `package/`, or `search/`;
  if the string-literal search finds an inline copy anywhere else, it is reported
  as pre-existing duplication (not fixed — out of scope) in the PR description.
- **Crate relationship**: `sbom` and `advisory` are both modules of the same crate
  (`modules/fundamental`, one `Cargo.toml`). Using the constant from `sbom` adds
  **no new cross-package dependency**.

## 3. Visibility check

The task snippet omits the visibility qualifier, so I would read the exact
declaration with `find_symbol(..., include_body=true)` and also check that the
module path is reachable: `advisory/mod.rs` must declare `pub mod service;` (or
`pub(crate)`) and `advisory/service/mod.rs` must declare `pub mod advisory;`
(or re-export the constant).

## 4. Decision: REUSE (do not redeclare)

Applying Step 6 Reuse rules:

| Case | Action |
|---|---|
| Rule 1 — constant is `pub`/`pub(crate)` and path is reachable | `use crate::advisory::service::advisory::SEVERITY_ORDER;` in `sbom/service/sbom.rs`. No change to advisory.rs. |
| Rule 2 — constant exists but is private (`const SEVERITY_ORDER`) | Same crate, so no new dependency: change it to `pub(crate) const SEVERITY_ORDER` (minimum visibility needed) and import it. Do **not** inline a copy — the inline exception only applies when exporting would add a new cross-package dependency, which is not the case here. |
| Rule 3 — does not exist | N/A (it exists). |

**Redeclaring `SEVERITY_ORDER` in `sbom.rs` is rejected** because:
- Acceptance Criterion explicitly requires "uses the existing `SEVERITY_ORDER` constant
  from the advisory module — no duplicate definition".
- Implementation Notes say "reuse this constant for sorting instead of redefining it".
- Two copies would drift (e.g. adding `"unknown"` in one place only), producing
  inconsistent ordering between advisory listings and the SBOM remediation list.

## 5. Scope implication and recording

If Rule 2 applies, `modules/fundamental/src/advisory/service/advisory.rs` (and possibly
`advisory/service/mod.rs` for module visibility) becomes an **out-of-scope edit** — it is
not in Files to Modify. Per Step 9 check 1 (Scope containment) it would be listed with the
reason ("visibility-only change, `const` -> `pub(crate) const`, required to reuse the
constant per AC #3") and approved by the user before committing. Per Step 6 Reuse rule 4,
the choice to export rather than import-as-is is recorded in the commit body and PR
description.

## 6. Post-implementation duplication check (Step 9 check 5)

After implementing, re-run:

```
mcp__serena_backend__search_for_pattern(substring_pattern="SEVERITY_ORDER")
mcp__serena_backend__search_for_pattern(substring_pattern="\"critical\",\\s*\"high\"")
```

Expected result: exactly one definition (advisory.rs) and one new reference
(`sbom/service/sbom.rs`). Test file must also not redefine the ordering — test
expectations are written as explicit expected sequences of advisory IDs, not as a
second ordering table.
