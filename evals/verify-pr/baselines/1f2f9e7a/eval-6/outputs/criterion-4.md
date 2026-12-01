# Criterion 4: Check 6 produces WARN when any new symbol lacks documentation

**Verdict: PASS**

## Evidence
`#### 6c — Produce Verdict`:

> - **WARN** — at least one new symbol lacks a documentation comment
>
> Evidence: list of undocumented symbols with file path and line number.

## Reasoning
"At least one" matches "any". The check also requires evidence (file path and line number of each undocumented symbol), which follows the evidence pattern of Checks 1-5 and makes a WARN actionable. WARN rather than FAIL matches the Implementation Notes.
