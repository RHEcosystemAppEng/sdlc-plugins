# Step 1.5 – Verify Description Integrity (TC-9201)

Protocol reference: `plugins/sdlc-workflow/shared/description-digest-protocol.md`

## 1. Retrieve issue comments

```
jira.get_issue_comments("TC-9201")
```

(REST fallback, only if MCP fails and the user picks option 1: `python3 scripts/jira-client.py get_comments TC-9201`.)

Result: one comment.

## 2. Locate the digest comment

I look for comments whose body starts with the exact marker `[sdlc-workflow] Description digest:`.

- Matching comments: **1**. The body is:
  `[sdlc-workflow] Description digest: sha256-md:a1b2c3d4e5f67890a1b2c3d4e5f67890a1b2c3d4e5f67890a1b2c3d4e5f67890`
- Only one comment matches, so I don't need the "pick the most recent by `created`" rule. That comment is the one I use.

A digest comment was found, so the backward-compatibility branch ("No description digest found — skipping integrity check") does **not** apply.

## 3. Check whether the comment was edited (step 4a)

- The comment has both `created` and `updated` timestamps, and they are **identical**.
- `updated` is not later than `created`, so the comment has not been edited since it was posted.
- I do **not** emit the "Digest comment was edited after initial posting — integrity cannot be fully guaranteed." warning.

## 4. Extract the stored digest (step 4b)

- Tagged value: `sha256-md:a1b2c3d4e5f67890a1b2c3d4e5f67890a1b2c3d4e5f67890a1b2c3d4e5f67890`
- Format tag: `sha256-md`, which means the producer hashed markdown (the MCP access path).
- Hex digest: `a1b2c3d4e5f67890a1b2c3d4e5f67890a1b2c3d4e5f67890a1b2c3d4e5f67890` (64 lowercase hex characters, so it is valid and not abbreviated).
- The digest is tagged rather than legacy `sha256:<hex>`, so the legacy-format skip does **not** apply.

## 5. Compute the current digest (step 4c)

I take the `description` field from the `jira.get_issue("TC-9201")` response fetched in Step 1, write it to a temp file, and run the script. I do not hash it by hand:

```bash
python3 scripts/sha256-digest.py /tmp/desc-TC-9201.txt
```

- Exit code: 0. The script did not fail, so there is no "skip integrity check" warning.
- Output: `sha256-md:a1b2c3d4e5f67890a1b2c3d4e5f67890a1b2c3d4e5f67890a1b2c3d4e5f67890`. Per the eval premise, this is the same format tag and the same hash as the stored value. The script auto-detected markdown input because the description came through MCP.

## 6. Compare format tags (step 4d)

- Stored tag: `sha256-md`. Computed tag: `sha256-md`.
- The tags **match**, so I don't log the "Digest format mismatch — skipping integrity check" warning. I go on to compare the hex digests.

## 7. Compare hex digests (step 4e)

- Stored hex equals computed hex, so it is a **MATCH**.
- What I do: **proceed silently.** The description has not changed since plan-feature created it, and the digest comment has not been edited.
  - No prompt to the user (no "Proceed / Stop" question). That prompt is only for a mismatch.
  - No warning. No added latency or confirmation step.
  - Execution does not stop.
- The only trace is an internal note that the integrity check passed. The skill moves straight on to **Step 2 – Verify Dependencies**. TC-9201 lists "Depends on: None", so Step 2 is a no-op and the flow continues to Step 3.

## Summary

| Check | Result | Action |
|---|---|---|
| Digest comment present | Yes (1 match) | Use it |
| Comment edited (`updated` > `created`) | No (timestamps identical) | No warning |
| Legacy untagged format | No (`sha256-md`) | Continue |
| Script exit status | 0 | Continue |
| Format tag comparison | `sha256-md` == `sha256-md` | Compare hex |
| Hex digest comparison | Match | Proceed silently to Step 2 |
