# Criterion 7: Step 6a verdict mapping includes Documentation Coverage

**Verdict: FAIL**

## Evidence
SKILL.md hunk:

```diff
 | Style/Conventions | Eval Quality              | Test Quality *(combined)* |
+| Style/Conventions | Documentation Coverage    | Style Quality *(new)*     |
```

The task's Files to Modify entry for SKILL.md says: "update Step 6a verdict mapping to include Documentation Coverage **in the combined Style/Conventions verdict**".

## Reasoning
- A row naming Documentation Coverage was added to the mapping table, so the criterion is met on a literal reading.
- But the row maps the verdict to a report row called `Style Quality *(new)*`, and nothing in the PR defines that row:
  - The Step 8 report table template has no `Style Quality` row. Its rows are Review Feedback, Root-Cause Investigation, Scope Containment, Diff Size, Commit Traceability, Sensitive Patterns, CI Status, Acceptance Criteria, Test Quality, Test Change Classification, and Verification Commands.
  - The Step 8 "Verdict source mapping" table is not updated.
  - No combination rule is given (unlike the explicit rule for Test Quality), and nothing says whether the row is informational or counts toward Overall.
- So the orchestrator has nowhere to put the Documentation Coverage verdict. It is mapped to a row that is never rendered, and in practice the verdict is dropped from the report. This contradicts the task, which asked for it to be folded into the existing combined Style/Conventions verdict (the Test Quality row, which already combines the Style/Conventions checks), not sent to a new undefined row.
- The mapping is present in form but does not work, so the intent of the criterion (the Documentation Coverage verdict feeds into the Style/Conventions output in the report) is not met.

## Fix needed
Either map Documentation Coverage to `Test Quality *(combined)*` and extend the Test Quality combination rule (any WARN means WARN, all-N/A means N/A), or define a `Style Quality` row in the Step 8 report table, the Verdict source mapping, and the combination and informational rules.
