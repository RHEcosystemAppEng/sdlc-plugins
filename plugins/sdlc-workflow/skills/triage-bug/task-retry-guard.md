# Task retry guard

Apply before drafting a new Task and again immediately before creation after any
delay. This is a bounded, non-atomic check, not an idempotency lock. Serialize
same-Bug sessions. Automatic link/description repair is out of scope.

## Collect evidence

1. Using the **same site and credentials as the Task search**, verify a nonempty
   authenticated account ID and `BROWSE_PROJECTS` for the configured project.
   REST fallback uses the existing client's `verify_identity` and
   `verify_project_access <project-key>` through the skill's safe argv transport.
   Switching access method or credentials invalidates earlier verification.
2. Establish Task visibility, including issue-security restrictions, from trusted
   project/security configuration or a project administrator's explicit confirmation
   covering this account. Browse permission and access to the Bug alone do not
   prove visibility of all possible fix Tasks. Missing evidence means incomplete.
3. Refresh Bug links and directly fetch linked fix Tasks using the configured link
   type/direction. Also directly fetch every Task key/ID retained in trusted prior-run
   records, even if unlinked or absent from search. A 404 may mean hidden, not absent.
4. Always search **all project Tasks**, even when a linked or trusted prior-run
   fix Task was verified. Use no status, label, creator, or time filters that could
   hide partial runs. Require every search page to be an object with an `issues`
   array of issue objects and valid, consistent pagination: `nextPageToken` must be
   absent/null or a nonempty string; any supplied `isLast` must be boolean, false
   requires a cursor, and true forbids one. Follow every cursor, even on empty pages.
   Missing/invalid arrays or contradictory pagination leave the check incomplete,
   never a complete empty result. Read every
   page and candidate description's **Bug Context**. Match the exact Bug key or URL:
   `ACME-5650` does not match `ACME-565`. Unreadable/truncated pages or candidates,
   permission failures, or unresolved credentials leave the check incomplete.
5. Establish prior-run freshness from trusted session/operator records: either no
   earlier Task creation was attempted for this Bug, or every attempt is accounted
   for by a definitive non-creation response or a directly fetched created Task.
   On a retry with lost/unknown create outcome or missing Task IDs, **stop** for
   manual reconciliation even if every search page is empty. Repeating a search
   or waiting an arbitrary time is not proof that indexing caught up.

Jira search is permission-filtered and eventually consistent; see the
[enhanced search contract](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-search/#api-rest-api-3-search-jql-post).
Its `reconcileIssues` parameter covers supplied known IDs, not unknown interrupted
creates. Use direct fetches for known IDs; no complete no-match may be inferred from
an empty result alone. If the installed tools cannot obtain evidence, stop rather
than inventing a response, expanding credentials, or silently bypassing the guard.

## Decide

Combine evidence by Task key before counting matches; one Task seen through links,
receipts, and search is one match.

- **Multiple matches:** show keys/URLs for every verified fix Task and every
  additional exact-match candidate, marking content-only candidates **unverified**.
  Request manual reconciliation and stop without Task/link/digest writes or
  automatic repair; do not select a default.
- **One verified existing fix Task:** a matching configured Bug link or a trusted
  prior-run creation receipt corroborates its project, Task type, and exact Bug
  Context reference. Show its key/URL and stop new creation. Read comments to report
  digest status; a missing digest makes the Task incomplete, not ready for
  `/implement-task`.
  Verify the configured Bug link's type and direction, including receipt-backed
  matches. If the correct Bug link is missing, say so and request manual
  reconciliation; create no link or other repair. Recommend implementation only
  when both the verified digest and correct link are present.
- **Unlinked content-only match:** reporter-editable Bug Context, labels, titles,
  and digest comments alone do not establish provenance. Show the candidate as
  **unverified**, not as a genuine fix Task, and ask the user to confirm whether
  it is the fix Task or an unrelated/decoy Task. Await input without selecting a
  default. A confirmed fix follows existing-Task handling. Explicitly rejected
  candidates may be excluded for this run; refresh their content after the decision
  and restart review if changed. All other evidence gates still apply before
  creation. Without a response, report awaiting review, not a confirmed duplicate.
- **Incomplete evidence:** identify the specific identity, permission, visibility,
  pagination, candidate, or prior-run uncertainty. Stop without Task/link/digest
  writes. A user choice to continue is not evidence that repairs these gates.
- **Complete no-match:** only when all evidence gates succeeded and every candidate
  was ruled out may the normal Task creation flow continue. Record the evidence and
  its limits; do not claim atomic concurrency protection.

## Explicit missing-digest completion

This is a user-authorized completion path, never automatic recovery. For one
verified existing fix Task with a missing digest:

1. Load the trusted prior-run record retained by **Step 5c.1**, the only acceptable
   original baseline. Verify its Task key and fetch provenance; a missing, unreadable,
   or incomplete record requires manual reconciliation. Retrieve all Task comments
   and its live persisted description in the record's API representation. Compute
   both tagged hashes with `scripts/sha256-digest.py` per the shared description-digest
   protocol and require equality. A submitted draft, Task's own claims, or fresh
   fetch cannot establish or replace the baseline. On a mismatch, stop for manual
   review; do not bless possibly edited content with a new digest.
2. Show the Task key, verified provenance, matching digest, and the exact proposed
   digest comment. Ask the user explicitly to authorize posting this missing
   comment. Without approval, leave the Task incomplete and stop.
3. Immediately before posting, re-fetch the description and all comments. Require
   the same tagged digest. If a digest has appeared, verify and report it rather
   than adding another; a conflict, changed description, unreadable comments, or
   format mismatch stops completion. Post only the standalone Step 5c digest.
4. Report completion and stop. Create no Task, link, description edit, or other
   repair. If a Bug link is still missing, say so and request manual reconciliation.
   Recommend implementation only when both the verified digest and correct link
   are present. This is not an atomic snapshot/comment transaction; serialize Task
   edits during completion.
