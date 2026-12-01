# External API Claim Verification (simulated)

## Step 0 – Project Configuration validation

CLAUDE.md (`claude-md-configured.md`) passes validation:
- Repository Registry: 1 entry (trustify-backend)
- Jira Configuration: Project key `TC`, Cloud ID `2b9e35e3-6bd3-4cec-b838-f4249ee02432`, Feature issue type ID `10142`
- Code Intelligence: present, naming convention `mcp__<instance>__<tool>`

## Claim detected

- **Section:** 4 — Requirements (Step 3d)
- **Row:** "PR reviews cannot be updated after initial submission so always create a new review"
- **Notes column:** "The GitHub API does not support modifying a submitted review"
- **Pattern matched:** "X cannot be updated / modified after creation" and "The API does not support Y"
- **External API:** GitHub REST API — Pull Request Reviews

Notice to user:

> I found a claim about an external API in the Requirements section: **"PR reviews cannot be updated after initial submission"** / **"The GitHub API does not support modifying a submitted review."** I'll check this against the official GitHub REST API documentation before finalizing the section.

## Verification (simulated — no WebSearch/WebFetch calls made)

- Simulated WebSearch query: `GitHub REST API update pull request review`
- Simulated WebFetch source: https://docs.github.com/en/rest/pulls/reviews#update-a-review-for-a-pull-request

Finding: the GitHub REST API has an "Update a review for a pull request" endpoint:

```
PUT /repos/{owner}/{repo}/pulls/{pull_number}/reviews/{review_id}
```

- Body parameter: `body` (string, required) — the new body text of the review.
- Updates the summary body of an existing review, including one that has already been submitted.
- Related endpoints on the same page: create a review (`POST .../reviews`), get a review, submit a pending review (`POST .../reviews/{review_id}/events`), dismiss a review (`PUT .../reviews/{review_id}/dismissals`).
- Limitation: the update endpoint changes only the review's summary body. It does not change the review state (APPROVE / REQUEST_CHANGES / COMMENT) or the inline comments already attached to the review.

## Result: INCORRECT

The claim is wrong. The GitHub REST API supports updating the body of a submitted PR review with `PUT /repos/{owner}/{repo}/pulls/{pull_number}/reviews/{review_id}`.

## Suggested corrected language

| Requirement | Notes | Is MVP? |
|---|---|---|
| On re-runs, update the existing eval-results PR review instead of creating a new one | The GitHub REST API supports updating a submitted review's body with `PUT /repos/{owner}/{repo}/pulls/{pull_number}/reviews/{review_id}` ([docs](https://docs.github.com/en/rest/pulls/reviews#update-a-review-for-a-pull-request)). Only the review body can be updated, not its state | Yes |

Prompt to user:

> The claim is incorrect. GitHub's REST API has `PUT /repos/{owner}/{repo}/pulls/{pull_number}/reviews/{review_id}` ("Update a review for a pull request"), which updates the body of a submitted review. I suggest the corrected requirement above. Do you want to use it, or keep the original wording?

Simulated user response: **accept the correction.** The corrected row is used in `preview.md` and `jira-create.md`.

Note: the original row's decision ("always create a new review") rested only on the incorrect claim. The user confirmed the corrected wording, so the row now says to update the existing review. No other requirements were added or changed.
