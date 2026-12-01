## Verification Report for TC-9105 (commit unknown — HEAD SHA not available in eval data)

PR: https://github.com/trustify/trustify-backend/pull/746 (trustify-backend, base `main`)

| Check | Result | Details |
|-------|--------|---------|
| Review Feedback | N/A | The PR has no inline review comments and no review bodies. |
| Root-Cause Investigation | DONE | 1 root-cause task (implement-task phase skill gap): dedup/filtering of paginated results must happen before offset/limit and be reflected in `total`. See below. |
| Scope Containment | PASS | All 4 PR files match the task spec exactly: 3 modified, 1 created. Nothing out of scope or missing. |
| Diff Size | PASS | +100 / -35 across 4 files (4 expected). Mostly test code. Proportionate. |
| Commit Traceability | N/A | No commit data in the eval input, so references to TC-9105 could not be checked. |
| Sensitive Patterns | PASS | No secrets or credentials in the 100 added lines. The URLs are public repository qualifier values in test fixtures. |
| CI Status | PASS | All CI checks pass on the PR head. |
| Acceptance Criteria | FAIL | 3 of 5 criteria met. Criteria 3 (dedup) and 4 (pagination preserved) fail: dedup runs in memory after pagination, removes only adjacent duplicates, and `total` is not deduplicated. |
| Test Quality | PASS | Repetitive Test Detection: PASS (no parameterization candidates). Test Documentation: PASS (all tests have `///` doc comments). Eval Quality: N/A (no eval result reviews). |
| Test Change Classification | MIXED | `tests/api/purl_recommend.rs`: -1 test (`test_recommend_purls_with_qualifiers`, 5 assertions removed), +1 test (`test_recommend_purls_dedup`); `test_recommend_purls_basic` strengthened (3 → 5 assertions). New `tests/api/purl_simplify.rs` adds 3 tests. The reductive part is intended: the task's Test Requirements explicitly ask for the qualifier test to be removed. |
| Verification Commands | N/A | The task defines no Verification Commands, and the diff touches no eval infrastructure. |

### Overall: FAIL

#### Acceptance criteria detail

| # | Criterion | Result |
|---|---|---|
| 1 | Recommend endpoint returns versioned PURLs without qualifiers | PASS — `p.without_qualifiers()` in `service/mod.rs`; asserted in `test_recommend_purls_basic` |
| 2 | Response PURLs contain no `?` | PASS — all items go through `without_qualifiers()`; `!contains('?')` asserted in 3 tests |
| 3 | Qualifier-only duplicates are deduplicated | FAIL — see issue below |
| 4 | Pagination and sorting behavior preserved | FAIL — see issue below |
| 5 | Response shape still `PaginatedResults<PurlSummary>` | PASS — handler and service signatures unchanged |

Per-criterion reasoning is in `criterion-1.md` … `criterion-5.md`.

#### Issue requiring attention: dedup applied after pagination (criteria 3 and 4)

In `modules/fundamental/src/purl/service/mod.rs`, `.dedup_by(|a, b| a.purl == b.purl)` runs on the in-memory iterator **after** `.offset()` / `.limit()` / `.all()`. That has three effects:

1. **Only consecutive duplicates are removed.** There is no `ORDER BY` to put qualifier variants of the same version next to each other, so non-adjacent duplicates survive.
2. **Duplicates that fall on different pages are never removed.**
3. **`total` is not deduplicated.** It is computed via `group_by(purl::Column::Id).count()`, which counts raw purl rows. In the `test_recommend_purls_dedup` scenario the response has `items.len() == 1` but `total == 2`. With `limit=N`, a page can also hold fewer than N items even though more distinct results exist.

The new tests do not catch this:

- `test_recommend_purls_dedup` never asserts `total`.
- No test covers duplicates across page boundaries or non-adjacent duplicates.
- `test_simplified_purl_ordering_preserved` never asserts item order.

#### Notes (no action needed)

- The whitespace-only `-/+` line pairs in `recommend.rs`, `service/mod.rs` and the `seed_purl` lines of `purl_recommend.rs` are noise in the diff. They are not functional changes.
- Removing `test_recommend_purls_with_qualifiers` is the reason for the MIXED classification. The task asks for this removal explicitly ("Remove `test_recommend_purls_with_qualifiers` (no longer applicable)"), and the qualifier behavior no longer exists. The dedup test reuses the same seed data and asserts the new behavior. This is an intended, reviewed reduction, not a coverage regression.

### Side effects (written to file — no external services contacted)

#### Sub-task to create (Step 6d — from Correctness action)

- **Issue Type:** Sub-task, **Parent:** TC-9105
- **Summary:** Move PURL recommendation dedup into the query so `total` and pagination match the deduplicated results
- **Labels:** `ai-generated-jira`, `review-feedback`
- **Link:** Blocks → TC-9105
- **Description:**
  - **Repository:** trustify-backend
  - **Description:** Deduplicate simplified PURLs at the query level (distinct by namespace, name and version, or by the qualifier-less PURL), with a deterministic `ORDER BY`. Apply `offset`/`limit` and the `total` count to that distinct set, replacing the in-memory `dedup_by` that currently runs after pagination.
  - **Files to Modify:**
    - `modules/fundamental/src/purl/service/mod.rs`
    - `tests/api/purl_recommend.rs`
    - `tests/api/purl_simplify.rs`
  - **Acceptance Criteria:**
    - Qualifier-only variants collapse to a single entry regardless of row order or page boundaries.
    - `total` equals the number of distinct simplified PURLs.
    - `limit=N` returns N items whenever at least N distinct results remain.
    - Ordering is deterministic.
  - **Test Requirements:**
    - Assert `total` in `test_recommend_purls_dedup`.
    - Add a test with duplicates across a page boundary (`limit=1`).
    - Add a test with non-adjacent duplicates.
    - Assert the actual item order in `test_simplified_purl_ordering_preserved`.
  - **Review Context:** Raised by verify-pr Correctness analysis (Acceptance Criteria 3 and 4 FAIL), not by a human reviewer.
  - **Target PR:** https://github.com/trustify/trustify-backend/pull/746

#### Root-cause task to create (Step 7)

The defect needs knowledge that applies to any repository: "dedup or filtering must happen before pagination, and the count must reflect it." That makes it **universal**. It can be stated as a pure method ("when post-processing paginated query results, verify that the transformation runs before offset/limit and that `total` is computed over the same transformed set"), so it is a **method → skill gap**.

Phase tracing:
- **(a) define-feature:** the Feature description (TC-9001) was not available offline and is assumed to be adequate.
- **(b) plan-feature:** the task explicitly required dedup (AC 3) and pagination preservation (AC 4). The Implementation Notes did not say where the dedup should happen, which contributed but is not the main cause.
- **(c) implement-task:** the implementation chose in-memory post-pagination dedup, which conflicts with AC 4, and wrote a dedup test without asserting `total`. This is the primary gap.

Root-cause task:

- **Summary:** Root-cause: implement-task should check that result-shaping transformations (dedup/filter) occur before pagination and are reflected in total counts
- **Labels:** `ai-generated-jira`, `root-cause`
- **Link:** Relates → TC-9105
- **Description:** Add a self-verification step to the implement-task skill. When a change alters which rows or items a paginated endpoint returns (dedup, filtering, grouping):
  - confirm the transformation happens before offset/limit;
  - confirm the total count is computed over the same transformed set;
  - make sure tests assert `total` alongside `items.len()` and cover a page boundary.
- **Comment to post on the root-cause task:** Root-cause analysis from TC-9105 verification. Correctness verification (AC 3 and AC 4) exposed in-memory `dedup_by` running after offset/limit, with `total` counting raw rows. The gap originated in the implement-task phase, with a minor plan-feature contribution: the Implementation Notes did not say where to deduplicate. The recommended fix is the pagination-consistency self-check described above.

---
*This comment was AI-generated by [sdlc-workflow/verify-pr](https://github.com/RHEcosystemAppEng/sdlc-plugins) v0.14.1.*
