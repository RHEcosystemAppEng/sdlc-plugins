# Dead Parameter Cleanup — TC-9207

## Why `version_filter` becomes dead

In `SbomService::list`, the only place `version_filter: &str` was used was the
`VersionMatches` filter block. The task removes that block, which leaves the parameter with
zero references in the body. Self-verification check #4 (Dead parameters) fires because
the removed lines referenced a function parameter.

## Decision: remove it, do not rename or silence it

| Option | Verdict |
|---|---|
| Rename to `_version_filter` | Rejected. It hides the dead parameter, and the check says "the correct fix is removal, not renaming" |
| `#[allow(unused_variables)]` | Rejected. Same reason |
| Keep it "for backward compatibility" | Rejected. `list` is an internal Rust API. The only external contract is the HTTP query param, and the task removes that too |
| **Remove from signature and update every caller** | **Chosen.** The Implementation Notes and AC 3 require it |

`SbomService::list` is an inherent method, not a trait method, so the trait caveat
("remove only when no implementation references the parameter") does not apply. If Step 4
turns up a trait (for example a `SbomListing` trait) that declares `list`, I would check
every impl. The parameter would be removed from the trait only if no impl uses it.

## Procedure

1. **Remove the logic** in `modules/fundamental/src/sbom/service/sbom.rs`. Delete the
   `VersionMatches` filter block and leave the search/sort/paginate pipeline untouched.
2. **Detect dead params from the diff.** Check `git diff` for parameters whose only
   reference was in the removed lines, and run `cargo clippy` / `cargo check`. With the
   logic gone, rustc warns `unused variable: version_filter`. Expected result: only
   `version_filter`.
3. **Remove the parameter**:
   ```rust
   // before
   pub async fn list(&self, search: Query, paginated: Paginated, version_filter: &str, tx: &Transactional<'_>)
   // after
   pub async fn list(&self, search: Query, paginated: Paginated, tx: &Transactional<'_>)
   ```
   Remove the `VersionMatches` import if it is now unused.
4. **Find all call sites** with `mcp__serena_backend__find_referencing_symbols` on
   `SbomService/list`, falling back to Grep for `\.list\(` in sbom-service contexts. Compare
   the result against the 3 sites in the Implementation Notes. Any extra caller is updated
   the same way and flagged.
5. **Update each call site**:

   | # | File | Before | After | Scope |
   |---|---|---|---|---|
   | 1 | `modules/fundamental/src/sbom/endpoints/list.rs` | `service.list(search, paginated, &params.version, &tx)` | `service.list(search, paginated, &tx)` | In scope |
   | 2 | `modules/search/src/service/mod.rs` | `sbom_service.list(query, paginated, "", &tx)` | `sbom_service.list(query, paginated, &tx)` | **Out of scope, flag for user approval** |
   | 3 | `tests/api/sbom.rs` | `service.list(q, p, "1.0", &tx)` and similar | `service.list(q, p, &tx)` | In scope |

6. **Cascade (second-order dead code).** Removing the argument can leave dead code in the
   callers. Check each caller:
   - **Endpoint handler:** the `version` field in the query-params struct (for example
     `ListParams { version: Option<String> }`) is no longer read. Remove the field, its
     `IntoParams`/utoipa doc, and the struct plus its `Query<...>` extractor argument if the
     struct becomes empty. This also covers AC 2: "no longer extracted or accepted".
   - **Search service:** the `""` was a literal, so nothing else becomes dead there. If a
     local such as `let version = String::new();` existed only for this call, remove it.
   - **Tests:** delete `test_list_sboms_version_filtered`. Remove any helper or fixture
     (for example `seed_versioned_sboms`) that only that test used.
   - **`VersionMatches` type:** if it now has zero users in the workspace, it is dead too.
     Its definition is outside Files to Modify, so I report it to the user as a follow-up
     and do not delete it on my own.
7. **Scope handling.** The `modules/search/src/service/mod.rs` edit is required for the
   workspace to compile (AC 3), and the Implementation Notes name it as call site #2. It is
   still not in Files to Modify, so per Step 9 check #1 it is listed with its reason and
   committed only after the user explicitly approves it. If the user declines, the change
   cannot compile, and I would stop and say so.
8. **Re-run the checks.** Run `cargo fmt --check` and
   `cargo clippy --workspace --all-targets -- -D warnings` (this catches leftover unused
   params and imports). Then run `cargo test -p <crate>` for every crate resolved through
   `cargo metadata` (fundamental, search, and the tests crate). Any failure is a hard stop
   and is reported to the user.

## Verification summary (expected)

- `rg "version_filter"` across the workspace returns 0 results.
- `rg "VersionMatches"` returns only its definition, or nothing. If only the definition
  remains, report it as a follow-up.
- No `_version`-style underscore params and no `#[allow(unused...)]` are introduced.
- All 3 callers use the 3-argument `list(search, paginated, tx)` form, which matches the
  sibling `AdvisoryService::list` and `PackageService::list` signatures.
