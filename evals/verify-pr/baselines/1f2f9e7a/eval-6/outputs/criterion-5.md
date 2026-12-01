# Criterion 5: Check 6 produces N/A when no new symbols are introduced in the PR

**Verdict: PASS**

## Evidence
- `#### 6a`: "If no new symbols are found, skip to the Verdict and record N/A."
- `#### 6c`: "**N/A** — no new symbols introduced in the PR"

## Reasoning
N/A is defined in two places: an early exit in 6a and the verdict list in 6c. This follows the early-exit pattern used by Checks 2 and 3 ("If no test files are found, skip to the Verdict and record N/A"). A side effect: since Markdown files are skipped, a PR that changes only Markdown (like this PR) always gets N/A. That behavior is the subject of review comment 50001.
