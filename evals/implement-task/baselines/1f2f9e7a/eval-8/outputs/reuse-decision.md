# Reuse Decision — TC-9206

## Decision

**Make `describing_packages()` and `suppliers()` public in
`modules/ingestor/src/graph/sbom/mod.rs` and import them from the `migration` crate.
Do NOT duplicate them.**

## Applicable rule

implement-task Step 6 **Reuse**, case 2 — *"Exists but is not exported"*:

> When its package is already a dependency (check `Cargo.toml`, ...), make it public
> (`pub`, `export`) and import it. When that would add a new cross-package dependency
> for one utility, inline a local copy instead.

## Reasoning

1. **The logic already exists.** The ingestor has
   `fn describing_packages(sbom: &Sbom) -> Vec<PackageRef>` and
   `fn suppliers(sbom: &Sbom) -> Vec<SupplierInfo>`, which do exactly the extraction the
   migration needs (Implementation Notes: "implement the exact logic needed for the
   migration").
2. **They are private but the dependency already exists.** `migration/Cargo.toml` already
   has `trustify-module-ingestor = { path = "../modules/ingestor" }`. I would confirm this
   in Step 4 by reading `migration/Cargo.toml` (and `cargo metadata`) before editing.
   Making the functions public adds **no new cross-crate dependency**, so the
   "inline a local copy" exception does not apply.
3. **Duplicating would create two copies to maintain.** If the ingestor's extraction
   logic changed (bug fix, new SBOM format, new supplier field), the migration copy would
   silently drift and the `sbom_supplier` table would no longer match what ingestion
   produces. Self-verification check 5 (Duplication) would flag a copied implementation.
4. **The task requires it.** "Files to Modify" lists
   `modules/ingestor/src/graph/sbom/mod.rs — make describing_packages() and suppliers() public`,
   the Implementation Notes say "make the functions public and import them rather than
   duplicating the code", and an Acceptance Criterion says "The extraction reuses the
   existing ingestor logic rather than duplicating it". Duplicating would fail that
   criterion.

## How the change is made

- Change `fn describing_packages(...)` to `pub fn describing_packages(...)` and
  `fn suppliers(...)` to `pub fn suppliers(...)`. Signatures and bodies stay the same, so
  existing callers inside the ingestor still work (I would confirm this with
  `find_referencing_symbols`).
- Add a `///` doc comment to each function, since both are now part of the public API.
- **Check that the module path is reachable.** `pub fn` only helps if the path to it is
  public too. Using `mcp__serena_backend__get_symbols_overview` on
  `modules/ingestor/src/lib.rs` and `modules/ingestor/src/graph/mod.rs`, check that
  `graph` and `graph::sbom` are declared `pub mod`. If either is private, the smallest fix
  is a re-export, e.g. `pub use graph::sbom::{describing_packages, suppliers};` in
  `lib.rs`. That would touch a file outside the listed scope, so I would flag it for user
  approval in Step 9 check 1 (Scope containment) instead of changing it silently.
- **Check that the types are reachable.** `Sbom`, `PackageRef`, and `SupplierInfo` must
  be public and reachable from `migration`. Otherwise the public functions trigger the
  `private_interfaces` lint, or can't be named by the caller. If they aren't, raise it
  as a scope flag in the same way.
- Use `pub`, not `pub(crate)`. `pub(crate)` would not make the functions visible to the
  `migration` crate.
- In the migration:
  `use trustify_module_ingestor::graph::sbom::{describing_packages, suppliers};`
  (or the re-exported path, if one is needed).

## Trade-off considered

A migration that depends on live application code has a known risk: if the ingestor
functions change later, re-running this old migration on a fresh database could give
different results. The task accepts this: the crate dependency already exists and the
task asks for reuse. So I follow the task and the skill's Reuse rule, and I mention the
risk in the PR description so reviewers see it. Duplicating the code would fix that
risk by freezing a copy, but it would break the Acceptance Criterion and the Reuse rule.

## Recording the choice

As Reuse rule 4 requires, the commit body and PR description will say:

> Made `describing_packages()` and `suppliers()` in `trustify-module-ingestor`
> (`graph/sbom/mod.rs`) public and imported them in the m0002 supplier migration instead
> of duplicating the logic. `migration` already depends on `trustify-module-ingestor`,
> so no new cross-crate dependency is introduced.
