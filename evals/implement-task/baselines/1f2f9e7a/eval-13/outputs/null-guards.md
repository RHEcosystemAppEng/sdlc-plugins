# Defensive Property Access Analysis — TC-9211

## Why guards are needed

`AdvisoryIngestResult` is created in a different crate (`modules/ingestor`, by `IngestorService::ingest_advisory()`) and read in `modules/fundamental`. That makes it a module-boundary input, and the implement-task skill requires guards on this kind of data ("Defensive property access on external data"):
- The producer's schema explicitly allows absence (`Option<T>`).
- The producer can return partial results. For example, an advisory may have no CVE references, no package-level detail, or no severity metadata.
- The producer can change independently of this module.

The task also requires that the extractor "must handle all nullable fields gracefully without panicking." In Rust, the panic risks on `Option` are `.unwrap()`, `.expect()`, indexing (`v[0]`), and pattern matches that assume `Some`. A truncating `as u32` cast does not panic, but it silently corrupts counts. None of these are used in this design.

## Field-by-field analysis

| Field (upstream type) | Accessed how | Risk without guard | Guard pattern | Default when `None` |
|---|---|---|---|---|
| `cves: Option<Vec<String>>` | Copied into `cve_list`, length into `cve_count` | `result.cves.unwrap()` panics on advisories without CVEs; `.len()` is not callable on `Option` | `result.cves.clone().unwrap_or_default()` | `Vec::new()`, so `cve_count = 0` |
| `affected_packages: Option<Vec<AffectedPackage>>` | Only the length is used | `unwrap()` panics; cloning the whole vec just to count it is wasteful | `result.affected_packages.as_ref().map_or(0, Vec::len)` (borrow, no clone) | `0` |
| `severity_counts: Option<HashMap<String, u32>>` | Copied into `severity_breakdown` | `unwrap()` panics; `map["critical"]` indexing panics on a missing key | `result.severity_counts.clone().unwrap_or_default()` | `HashMap::new()` |
| Lengths (`usize` → `u32`) | `cve_count`, `affected_package_count` | `len as u32` silently truncates above `u32::MAX` | `u32::try_from(len).unwrap_or(u32::MAX)` (saturating) | n/a |

### Nested properties

- **`AffectedPackage` inner fields:** not accessed. Only the outer vector's length is used, so no nested guards are needed. If a future change reads `pkg.name` or `pkg.version` (which may themselves be `Option`), those reads must use `.as_deref().unwrap_or_default()` or `if let Some(..)`.
- **`severity_counts` keys:** the code never looks up a specific key such as `"critical"`; the map is passed through whole. Any later per-level lookup must use `.get("critical").copied().unwrap_or(0)`, not `map["critical"]`.
- **`cves` elements:** passed through as-is; no element is indexed (`cves[0]`). If the digest later needs the "first CVE", use `.first()`, which returns an `Option`.

## Chosen guard patterns and rationale

1. **`.unwrap_or_default()`** for `cves` and `severity_counts`.
   - This is the idiomatic Rust guard that the skill suggests.
   - `Vec` and `HashMap` both implement `Default`, so it gives exactly the defaults the Implementation Notes ask for: "use an empty `Vec`" and "use an empty `HashMap`".
   - It takes no branch and cannot panic.
   - `.clone()` comes first because the method borrows `&AdvisoryIngestResult`. The output owns its data, so a clone is needed anyway.
2. **`.as_ref().map_or(0, Vec::len)`** for `affected_packages`.
   - Only the count is needed, so borrowing avoids cloning a vec of structs.
   - It maps `None` straight to `0`, as the notes require ("set `affected_package_count` to 0").
3. **Count derived from the guarded list.** `cve_count = len(cve_list)` is computed *after* the guard, never from `result.cves` separately.
   - This means `cve_count == cve_list.len()` always holds, whether the input is `None`, `Some(vec![])` or `Some(...)`. That is acceptance criterion 4.
4. **Saturating `u32` conversion.** The output uses `u32` while `len()` returns `usize`. `u32::try_from(...).unwrap_or(u32::MAX)` avoids silent wraparound with no panic path.
   - Strictly, `cve_count == cve_list.len()` would break only above 4 billion CVEs. That is not realistic, but it is still the one case where the invariant fails, so the behaviour is stated here.
5. **Each field is defaulted on its own.** Each guard is a separate expression. One `None` never short-circuits the others, so there is no `?` chaining across fields and no "if any is None, return default" shortcut. This is what the "mixed Some/None" test requirement checks.
6. **Non-optional output struct.**
   - `VulnerabilitySummary` has no `Option` fields, so downstream email rendering never needs its own null checks. Missing data is turned into defaults once, at the boundary.
   - `#[derive(Default)]` makes the all-`None` result exactly `VulnerabilitySummary::default()`.

## Anti-patterns explicitly avoided

```rust
// AVOID — panics when the advisory has no CVE references
let cve_list = result.cves.clone().unwrap();
// AVOID — panics on a missing key
let critical = result.severity_counts.as_ref().unwrap()["critical"];
// AVOID — count can drift from the list if computed separately
let cve_count = result.cves.as_ref().map_or(0, |c| c.len()) as u32;
// AVOID — '?' on Option inside a Result fn would require ok_or and turn missing data into an error
let cves = result.cves.as_ref().ok_or(AppError::...)?;
```

Treating `None` as an error (the last example) would break the "sensible defaults" requirement. Missing aggregate data is a valid state, not a failure.

## Test coverage for the guards

- **All `None`:** the result equals `VulnerabilitySummary::default()`, with no panic.
- **Each field `Some` with the others `None` (3 cases):** each field defaults independently.
- **`Some(vec![])` / `Some(HashMap::new())`:** gives the same zeroed output as `None`.
- **`cve_count` invariant:** checked for 0, 1 and N CVEs, with value-based checks on `cve_list`.
