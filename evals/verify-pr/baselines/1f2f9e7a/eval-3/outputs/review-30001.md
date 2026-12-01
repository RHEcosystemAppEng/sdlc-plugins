# Review Comment 30001 — Classification

- **Author:** reviewer-a
- **Review:** 20001 (CHANGES_REQUESTED)
- **File/Line:** `modules/fundamental/src/sbom/service/sbom.rs`, line 60 (RIGHT)
- **Thread:** top-level (`in_reply_to_id: null`), no prior `[sdlc-workflow/verify-pr] Classified as` reply, so it is unclassified and gets classified on this run

## Comment

> The `soft_delete` method should run all three UPDATE statements inside a single database transaction. If the sbom_advisory update fails after sbom_package succeeds, you'll have inconsistent state. Wrap the three operations in `self.db.transaction(|txn| { ... })` and use `txn` instead of `self.db` for each exec call.

## Classification: **Code change request**

## Reasoning

- The reviewer uses directive language ("should run", "Wrap the three operations ... and use `txn`"). They are asking for a specific code change, not floating an optional alternative.
- The concern is about correctness, not style. In the diff, `SbomService::soft_delete` runs three separate `update_many().exec(&self.db)` calls (on `sbom`, `sbom_package`, `sbom_advisory`) with no transaction. If a later statement fails, the earlier ones stay committed. The SBOM could then be marked deleted while some join rows are not, which breaks the cascade guarantee in the acceptance criteria ("Related `sbom_package` and `sbom_advisory` rows are cascade-updated").
- The review is in CHANGES_REQUESTED state, which supports reading it as required.
- No convention upgrade is involved. This was a code change request from the start.

## Outcome

- A sub-task is created: **subtask-1**, "Wrap SBOM soft-delete cascade updates in a single database transaction" (see `subtask-1.md`).
- Labels: `ai-generated-jira`, `review-feedback`. Link: subtask-1 **Blocks** TC-9103.
- Planned PR reply (written here, not posted):
  `[sdlc-workflow/verify-pr] Classified as **code change request** — sub-task [<SUBTASK-1-KEY>](<subtask-1-url>) created to address this feedback.`
