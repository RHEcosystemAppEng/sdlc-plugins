# Review Comment 30004 — Classification

- **Author:** reviewer-a
- **Review:** 20001 (CHANGES_REQUESTED)
- **File/Line:** `modules/fundamental/src/sbom/endpoints/get.rs`, line 1 (RIGHT)
- **Thread:** top-level, no prior classification reply, so it is unclassified

## Comment

> Have you considered what happens when someone queries `/api/v2/sbom/{id}` for a soft-deleted SBOM without `include_deleted=true`? Looking at `get.rs`, it doesn't filter by `deleted_at` — so direct GET still returns deleted SBOMs. Is that intentional?

## Classification: **Question**

## Reasoning

- The comment is phrased as questions ("Have you considered ...?", "Is that intentional?"). It asks the author to clarify intended behavior and does not request a specific change.
- No fix is prescribed. The reviewer wants to know whether the current direct-GET behavior is deliberate.

## Related verification finding (independent of the classification)

The question points at a real gap that the verification checks catch on their own:

- The task lists `modules/fundamental/src/sbom/endpoints/get.rs` under **Files to Modify** ("add `include_deleted` parameter support"), and the Description says a deleted SBOM "remains accessible via direct GET with a `?include_deleted=true` parameter".
- The PR diff does not touch `get.rs`. Scope Containment reports this file as **unimplemented**, so that check is **FAIL** (see `report.md`).
- None of the 8 Acceptance Criteria covers direct-GET behavior, so it does not cause an Acceptance Criteria failure.

Following the skill, questions do not create sub-tasks. The missing `get.rs` change is reported as a Scope Containment failure in the verification report.

## Outcome

- No sub-task is created.
- Planned PR reply (written here, not posted):
  `[sdlc-workflow/verify-pr] Classified as **question** — asks for clarification of intended direct-GET behavior for soft-deleted SBOMs; no code change was requested. (Note: verification separately flags get.rs as a task-listed file missing from the PR.) No sub-task created.`
