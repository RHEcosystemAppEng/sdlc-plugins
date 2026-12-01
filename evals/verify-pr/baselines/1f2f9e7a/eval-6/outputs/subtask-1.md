**Summary:** Add Markdown section-introduction rule to Check 6 (Documentation Coverage) instead of skipping Markdown files
**Issue Type:** Sub-task
**Parent:** TC-9106
**Labels:** ai-generated-jira, review-feedback
**Link:** Blocks TC-9106

## Repository
sdlc-plugins

## Target Branch
main

## Description
Check 6 (Documentation Coverage) in the verify-pr Style/Conventions sub-agent currently skips Markdown files completely ("Markdown: not applicable — skip Markdown files"). In sdlc-plugins, skills are defined in Markdown (`SKILL.md` and sibling domain files), so with that skip the check returns N/A on almost every PR in the repository. Replace the skip with a Markdown-specific documentation rule: every newly added `###` heading must be followed by at least one paragraph of explanatory text before any sub-heading or fenced code block. A new heading with no such paragraph counts as an undocumented symbol for the Check 6 verdict.

## Files to Modify
- `plugins/sdlc-workflow/skills/verify-pr/style-conventions.md` — In Check 6: update 6a so newly added `###` headings in Markdown files count as new "symbols". In 6b, replace the `Markdown: not applicable — skip Markdown files` bullet with the section-introduction rule. In 6c, make sure the WARN evidence lists undocumented headings by file path and line number.

## Implementation Notes
- Follow the existing Check 6 structure (6a identify, 6b check, 6c verdict). Do not add a separate check. The Markdown rule is another language entry in the 6b convention list, next to Rust/TypeScript/Java/Python/Go.
- A heading is "new" by the same rule 6a already uses for code: it appears with a `+` prefix and has no matching `-` line (a renamed heading is not new).
- "Documented" means: between the new `###` line and the next heading (any level) or opening ```` ``` ```` fence, there is at least one non-blank, non-list, non-table prose line. Keep this definition explicit so the check is deterministic.
- Keep the PASS/WARN/N/A semantics in 6c unchanged. N/A should now mean "no new code symbols and no new `###` headings".
- Use the existing Check 2/3 early-exit wording ("skip to the Verdict and record N/A") for consistency.

## Acceptance Criteria
- [ ] Check 6b no longer skips Markdown files
- [ ] Check 6 treats newly added `###` headings in Markdown files as symbols subject to documentation coverage
- [ ] A new `###` heading followed directly by a sub-heading or code block, with no explanatory paragraph, is reported as undocumented (WARN), with file path and line number
- [ ] A new `###` heading followed by at least one paragraph of explanatory text counts as documented
- [ ] Check 6 still produces N/A when the PR adds neither code symbols nor `###` headings

## Test Requirements
- [ ] Verify Check 6 flags a new `###` heading that is immediately followed by a `####` sub-heading or code block
- [ ] Verify Check 6 does not flag a new `###` heading that has an introductory paragraph
- [ ] Verify Check 6 produces N/A for a PR whose diff adds no symbols and no `###` headings

## Review Context
- **Reviewer:** reviewer-b (review 40002, CHANGES_REQUESTED)
- **Comment ID:** 50001
- **File/line:** `plugins/sdlc-workflow/skills/verify-pr/style-conventions.md`, line 310 (RIGHT side)
- **Original comment:**
  > The Check 6 description says 'Markdown: not applicable — skip Markdown files' but this is a documentation-heavy repository where skills are defined in Markdown. The check should still verify that new Markdown sections have introductory text explaining their purpose, even if traditional doc comments don't apply. Consider adding a Markdown-specific rule that checks whether new `###` headings have at least one paragraph of explanatory text before any sub-sections or code blocks.

## Target PR
https://github.com/mrizzi/sdlc-plugins/pull/747
