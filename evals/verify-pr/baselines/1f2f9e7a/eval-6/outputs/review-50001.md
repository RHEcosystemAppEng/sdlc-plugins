# Review comment 50001 (reviewer-b, inline)

- **Location:** `plugins/sdlc-workflow/skills/verify-pr/style-conventions.md`, line 310 (RIGHT). This is the `- **Markdown:** not applicable — skip Markdown files` bullet in Check 6b.
- **Parent review:** 40002 (state: CHANGES_REQUESTED)
- **Prior classification reply:** none found (unclassified, so it goes to Step 4c)

## Comment text
> The Check 6 description says 'Markdown: not applicable — skip Markdown files' but this is a documentation-heavy repository where skills are defined in Markdown. The check should still verify that new Markdown sections have introductory text explaining their purpose, even if traditional doc comments don't apply. Consider adding a Markdown-specific rule that checks whether new `###` headings have at least one paragraph of explanatory text before any sub-sections or code blocks.

## Classification: **code change request**

## Reasoning
- The core of the comment is a directive: "The check **should still verify** that new Markdown sections have introductory text". The reviewer names a specific defect in the PR's code (the blanket Markdown skip) and the behavior they want instead.
- "Consider adding a Markdown-specific rule..." proposes *how* to fix it (`###` headings need a paragraph before sub-sections or code blocks). It does not make the request optional.
- The comment is attached to a review submitted as **CHANGES_REQUESTED**, which confirms the reviewer treats it as blocking.
- It is not a question (asks for no clarification) and not a nit (it affects what the check covers, not formatting).
- The concern is real. CONVENTIONS.md says "Primary format: Markdown documentation" and "Skills are defined in Markdown (`SKILL.md` files)". With the skip in place, Check 6 returns N/A on almost every PR in this repository, including this one.

## Convention evidence (for transparency)
CONVENTIONS.md does not document a rule that new Markdown headings must have introductory text. Because the comment is classified directly as a code change request from the reviewer's language, no convention upgrade (Style/Conventions Check 1) is needed. Check 1 returns N/A because there are no suggestion-classified comments.

## Outcome
- Sub-task 1 is created (`outputs/subtask-1.md`), labels `ai-generated-jira`, `review-feedback`, with a Blocks link to TC-9106.
- Planned reply (not posted, eval mode):
  `[sdlc-workflow/verify-pr] Classified as **code change request** — sub-task [<SUBTASK-1-KEY>](<url>) created to address this feedback.`
