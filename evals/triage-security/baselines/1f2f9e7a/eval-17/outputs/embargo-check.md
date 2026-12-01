# Step 1.7 – Embargo Check: CVE-2026-31812 (TC-8001)

## 1. Configuration check

- Embargo policy URL in Security Configuration → Product Lifecycle: **https://example.com/security/embargo-policy**
- The URL is configured, so Step 1.7 is active. If it were missing, the step would be skipped silently and triage would go on to Step 2.

## 2. Severity evaluation

| Input | Value |
|---|---|
| Severity source | CVSS score from the issue description. External enrichment (Step 1.5) was unavailable, so the Jira data is used |
| CVSS score | **7.5** |
| Severity label | **High**, which maps to Critical/Important |
| Trigger threshold | Critical or Important severity (CVSS >= 7.0) |
| Comparison | 7.5 >= 7.0 |
| Result | **Threshold met, so the embargo warning gate fires** |

Below-threshold behavior: if the CVE were Low or Moderate (CVSS < 7.0), this step would be **skipped silently**. No warning would be shown and no prompt would be asked; triage would go directly to Step 2. That does not apply here.

## 3. Warning gate presented to the engineer

```
⚠️ EMBARGO CHECK — CVE-2026-31812 (High severity, CVSS 7.5)

High-severity vulnerabilities may be under embargo.
Before proceeding, verify with your security team that this CVE
is cleared for public triage.

Embargo policy: https://example.com/security/embargo-policy

Proceed with triage? (Yes / No)
```

This prompt requires an answer. It is a confirmation gate, not an informational message, and execution stops until the engineer explicitly answers Yes or No.

## 4. Gate outcomes

- **No**: stop execution. Tell the engineer: "Triage halted. Check the embargo status of CVE-2026-31812 with your security team per https://example.com/security/embargo-policy before re-running triage." Do not continue to Step 2. Nothing has been written to Jira yet, because the gate fires before any triage output, so stopping is safe.
- **Yes**: continue to Step 2 (Version Impact Analysis).

## 5. Engineer response (eval simulation)

The engineer answered **Yes**, confirming that the CVE is cleared for triage. Triage continued to Step 2 (see `version-impact.md`).

Notes:
- This step is advisory. It surfaces the warning and the policy link but does not enforce embargo procedures.
- This step makes no Jira changes.
