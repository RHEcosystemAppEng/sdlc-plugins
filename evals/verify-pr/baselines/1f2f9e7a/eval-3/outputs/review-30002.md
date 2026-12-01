# Review Comment 30002 — Classification

- **Author:** reviewer-a
- **Review:** 20001 (CHANGES_REQUESTED)
- **File/Line:** `migration/src/m0042_sbom_soft_delete/mod.rs`, line 14 (RIGHT)
- **Thread:** top-level, no prior classification reply, so it is unclassified

## Comment

> The migration should also add an index on `deleted_at` for the sbom table. Queries filtering by `deleted_at IS NULL` will be frequent and a partial index would help. Something like:
> `CREATE INDEX idx_sbom_not_deleted ON sbom (deleted_at) WHERE deleted_at IS NULL;`

## Initial Classification (Step 4c): **Suggestion**

## Reasoning

- The comment proposes a performance improvement: a partial index for the `deleted_at IS NULL` filter. It does not point out a functional defect. The task asks for a `deleted_at` column with a NULL default, and the migration already does that.
- The reviewer frames the benefit as optional and approximate ("would help", "Something like"). This is an alternative or improved approach that the task does not require. The word "should" appears, but the comment does not show that the PR is incorrect without the index.
- None of the task's Acceptance Criteria or Implementation Notes ask for an index.

## Convention Upgrade Check (Style/Conventions Check 1, Step 6b)

Because this is a performance-related suggestion, Check 1c applies extra scrutiny:

- **1a — CONVENTIONS.md:** The repository has a `CONVENTIONS.md` at its root (per `repo-backend.md`), but the fixture does not include its content, so it gives no documented index convention. The Key Conventions in `repo-backend.md` cover framework, module layout, error handling, endpoint registration, response types, query helpers, testing, and caching. None of them is about database indexes. Convention match: none. Applicability check: not reached.
- **1b — Codebase patterns:** The PR diff has 0 occurrences of `Index::create` or any index creation in migration files. The only other migration listed is `migration/src/m0001_initial/mod.rs`, and nothing shows it creates indexes. Counted pattern: 0 occurrences.
- **1c — Performance scrutiny:** The diff and the known conventions show no dedicated performance patterns, such as retroactive index migrations or documented index rules.
- **1d — Decision:** The skill forbids upgrading on general best practice ("indexes are a database best practice" is not enough). With no CONVENTIONS.md section and no counted codebase pattern, the suggestion is **not upgraded**.

## Final Classification: **Suggestion** (not upgraded)

## Outcome

- No sub-task is created.
- Planned PR reply (written here, not posted):
  `[sdlc-workflow/verify-pr] Classified as **suggestion** — a partial index on deleted_at is a reasonable performance optimization, but the task does not require it, CONVENTIONS.md does not document it, and the codebase shows no established index-creation pattern in migrations. No sub-task created.`
