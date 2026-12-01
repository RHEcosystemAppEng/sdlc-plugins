# implement-task TC-9201 — Step 1.5 Description Integrity Verification

## Steps 0 – 1 (prerequisites, summarized)

- **Step 0 – Project Configuration:** The mock CLAUDE.md has `## Repository Registry` (trustify-backend, Serena instance `serena_backend`, path `./`), `## Jira Configuration` (Project key TC, Cloud ID, Feature issue type ID 10142), and `## Code Intelligence` (naming convention `mcp__<serena-instance>__<tool>`). The check passes.
- **Step 0.5 – Jira access:** I would try MCP first. If MCP failed, I would offer the REST fallback prompt. (Not run in this eval.)
- **Step 1 – Fetch and parse:** `jira.get_issue(TC-9201)`. Every required section is present: Repository (trustify-backend), Target Branch (`main`), Description, Files to Modify, Files to Create, API Changes, Implementation Notes, Acceptance Criteria, Test Requirements, Dependencies (None). There is no Target PR and no Bookend Type, so the mode is **default**. I would capture `webUrl` and read the GitHub Issue field `customfield_10747`. If that field is empty, I would skip it silently.

## Step 1.5 – Verify Description Integrity

### 1. Retrieve issue comments

```
jira.get_issue_comments(TC-9201)
```

The issue has one comment:

```
[sdlc-workflow] Description digest: sha256-md:0000000000000000000000000000000000000000000000000000000000000000
```

### 2. Locate the digest comment

The comment body starts with the fixed marker `[sdlc-workflow] Description digest:`, so it is the digest comment. Only one comment matches, so I do not need to pick the most recent one by `created` timestamp.

### 3. No-digest fallback

This does not apply, because a digest comment exists.

### 4a. Comment edit detection

The comment's `created` and `updated` timestamps are present and **identical**. That means the comment was not edited after it was posted, so I raise **no** "Digest comment was edited after initial posting" warning. I go on to the digest comparison.

### 4b. Extract the stored digest

- Tagged value: `sha256-md:0000000000000000000000000000000000000000000000000000000000000000`
- Format tag: `sha256-md`
- Hex digest: `0000000000000000000000000000000000000000000000000000000000000000` (64 characters)
- The value has a format tag. It is not the legacy untagged `sha256:<hex>` format, so the legacy skip does not apply.

### 4c. Compute the current digest

I would write the description field from the `get_issue` response to a temp file and run the script:

```bash
python3 scripts/sha256-digest.py /tmp/desc-TC-9201.txt
```

I would check the exit code. A non-zero exit would mean "warn and skip the check". In this scenario the script succeeds and prints `sha256-md:<computed-hex>`. MCP returns markdown, so the script strips leading and trailing whitespace before hashing. The computed hex is **different** from the stored all-zero value.

### 4d. Compare format tags

Stored tag `sha256-md` and computed tag `sha256-md` are the **same**. The format-mismatch skip does not apply, so the hex comparison is authoritative.

### 4e. Compare hex digests: MISMATCH

The hex digests differ. This means the task description was modified after plan-feature created it. I would **not** continue silently. I would show the user this alert:

> **Description integrity check failed for TC-9201**
>
> The task description was modified after plan-feature created it.
>
> - **Expected digest** (from the plan-feature digest comment): `sha256-md:0000000000000000000000000000000000000000000000000000000000000000`
> - **Actual digest** (computed now from the current description): `sha256-md:<computed-hex-from-scripts/sha256-digest.py>`
>
> Digest comment edit check: the comment was not edited (`created` == `updated`).
>
> How would you like to proceed?
> 1. **Proceed** — implement TC-9201 using the current description as-is
> 2. **Stop** — halt so you can review the change and re-run plan-feature to regenerate the tasks

**Execution stops here until the user responds.** Until then I would not run any later step:
- Step 2: no dependency checks
- Step 3: no Jira assignment and no transition to In Progress
- Step 4: no Serena or code inspection
- Step 5: no branch creation
- Steps 6–11: no code changes, tests, commits, PR, or Jira updates

### What happens after the user responds

- **User picks 1 (Proceed):** I continue with Step 2 using the current description as the specification. Dependencies are "None", so Step 2 passes. Then I run Step 3 and the rest in **default** mode: branch `TC-9201` from `main`, then a PR to `main`. In the Step 11 Jira comment I would note that the user chose to proceed despite the digest mismatch, as a deviation. That comment ends with the standard implement-task footnote.
- **User picks 2 (Stop):** I end execution and make no changes to Jira, git, or the repository. I would suggest re-running `/sdlc-workflow:plan-feature` for the parent feature (TC-9001) to regenerate tasks and post a fresh digest.

## Summary of decisions

| Check | Result | Action |
|---|---|---|
| Digest comment present | Yes (1 comment) | Use it |
| Comment edited (`updated` > `created`) | No (timestamps identical) | No edit warning |
| Legacy untagged format | No (`sha256-md` tag present) | Continue |
| Script exit code | 0 (assumed) | Continue |
| Format tags match | Yes (`sha256-md` = `sha256-md`) | Compare hex |
| Hex digests match | **No** | Alert the user, show expected and actual digests, offer Proceed or Stop, **stop and wait** |
