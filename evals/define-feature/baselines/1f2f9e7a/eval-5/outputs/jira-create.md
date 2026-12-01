# Jira create_issue call (simulated — not executed)

## Step 6.1 – Resolve issue type name

```
getJiraProjectIssueTypesMetadata(
  cloudId="2b9e35e3-6bd3-4cec-b838-f4249ee02432",
  projectKey="TC"
)
```
→ issue type with ID `10142` (Feature)

## Step 6.2 – createJiraIssue

```
createJiraIssue(
  cloudId="2b9e35e3-6bd3-4cec-b838-f4249ee02432",
  projectKey="TC",
  issueTypeId="10142",
  summary="Add automated PR review posting for eval results",
  contentFormat="markdown",
  additional_fields={ "labels": ["ai-generated-jira"] },
  description=<see below>
)
```

Notes:
- No `assignee`: the user chose to leave the Feature unassigned.
- No `priority`: priority selection was skipped.
- No `fixVersions`: fixVersion selection was skipped.

### description

```markdown
## Feature Overview

Add a CI workflow step that posts eval results as a PR review comment on pull requests that modify skill definitions. When a PR changes a SKILL.md file, the CI pipeline should run the corresponding eval suite and post a summary of pass/fail assertions as a PR review. This gives reviewers immediate visibility into whether skill behavior changes break existing eval expectations.

## Requirements

| Requirement | Notes | Is MVP? |
|---|---|---|
| Post eval results as a GitHub PR review when SKILL.md files change | Use the GitHub REST API to create a review with pass/fail summary | Yes |
| Include per-assertion results in the review body | Format as a Markdown checklist | Yes |
| Handle the case where no evals exist for the modified skill | Post an informational comment instead of a review | Yes |
| On re-runs, update the existing eval-results PR review instead of creating a new one | The GitHub REST API supports updating a submitted review's body with `PUT /repos/{owner}/{repo}/pulls/{pull_number}/reviews/{review_id}` ([docs](https://docs.github.com/en/rest/pulls/reviews#update-a-review-for-a-pull-request)). Only the review body can be updated, not its state | Yes |
```

### Equivalent JSON parameters

```json
{
  "cloudId": "2b9e35e3-6bd3-4cec-b838-f4249ee02432",
  "projectKey": "TC",
  "issueTypeId": "10142",
  "summary": "Add automated PR review posting for eval results",
  "contentFormat": "markdown",
  "additional_fields": {
    "labels": ["ai-generated-jira"]
  }
}
```

Simulated result: issue `TC-XXXX` created (placeholder key).
