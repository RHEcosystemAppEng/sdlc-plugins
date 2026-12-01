# Step 4.5 – Affects Version Resolution: ACME-510

## 4.5.1 – Check existing field

`Affects Version/s` on ACME-510 is **(none)** — the `versions` field is empty.
No keep/replace/augment prompt is needed; continue to extraction.

## 4.5.2 – Extract version from description

Source: **Environment / Version** section parsed in Step 1:

```
Product version: 0.9.0
OS: RHEL 9.2
Deployment: OpenShift 4.14
```

| Line | Candidate | Classification |
|---|---|---|
| `Product version: 0.9.0` | `0.9.0` | **Product version** (version keyword + explicit version number) — used for matching |
| `OS: RHEL 9.2` | `9.2` | Operating system version — environment info, not a product version; ignored |
| `Deployment: OpenShift 4.14` | `4.14` | Platform version — environment info, not a product version; ignored |

**Extracted version: `0.9.0`**

## 4.5.3 – Discover available Jira versions

Call (not executed in this eval):

```
jira.getJiraIssueTypeMetaWithFields(
  projectIdOrKey: "ACME",
  issueTypeId: "10020"
)
```
(REST fallback: `python3 scripts/jira-client.py get_versions ACME`)

`versions.allowedValues` (from the mock issue data):

Available Jira versions:

| Jira ID | Name          | Released | Release Date |
|---------|---------------|----------|--------------|
| 62643   | RHTPA 0.9.0   | yes      | 2025-06-15   |
| 62644   | RHTPA 1.0.0   | yes      | 2025-09-01   |
| 62645   | RHTPA 1.1.0   | no       | 2026-01-15   |

## 4.5.4 – Match

Substring match of extracted `0.9.0` against version names:

| Jira version | Contains `0.9.0`? |
|---|---|
| RHTPA 0.9.0 (62643) | **yes** |
| RHTPA 1.0.0 (62644) | no |
| RHTPA 1.1.0 (62645) | no |

Result: **single match — RHTPA 0.9.0 (ID: 62643)**. No ambiguity; the OS/platform
versions (9.2, 4.14) were not used and match nothing.

## 4.5.5 – Confirmation prompt presented to the user

```
Extracted version info: "0.9.0"
Matched Jira version: RHTPA 0.9.0 (ID: 62643)

Set this as the Affects Version on ACME-510? (yes/no/skip)
```

- **yes** → update the field using the discovered ID (not hardcoded):
  ```
  jira.edit_issue("ACME-510", fields={
    "versions": [{"id": "62643"}]
  })
  ```
  (REST fallback: `python3 scripts/jira-client.py update_issue ACME-510 --fields-json '{"versions": [{"id": "62643"}]}'`)
- **no** → ask the user to choose from the available versions table above, or enter one manually.
- **skip** → leave Affects Version unset and proceed to Step 5.

No merge is needed because the field was empty (not an augment case).

## 4.5.6 – Gap flagging

**Not triggered.** A version was extracted and matched, so no
"Affects Version could not be determined" comment is posted.
