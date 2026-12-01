# Feature-Gated Dependency – VEX Justification Prompt (TC-8051)

Shown to the engineer after Step 2.3.5 and before any remediation tasks are created. This follows the feature-gated optional dependency branch of the dependency scope decision tree in `version-impact-analysis.md`.

---

> The vulnerable dependency `rustls` is gated behind the `tls-rustls` feature, which is not enabled by default. Recommended VEX justification:
> **Vulnerable Code not in Execute Path**.
>
> Options:
> 1. Skip remediation — apply VEX justification and close as not affected
> 2. Proceed with remediation — create tasks despite the feature gate
>
> Choose (1/2):

---

## Supporting evidence shown with the prompt

| Item | Detail |
|------|--------|
| CVE | CVE-2026-99002 (rustls < 0.23.5, certificate validation bypass, CVSS 8.1) |
| Issue scope | 2.2.x stream (`[rhtpa-2.2]`) |
| Versions with rustls in Cargo.lock | 2.2.0, 2.2.1, 2.2.2 (retag of 2.2.1), 2.2.3, 2.2.4: all rustls 0.23.4 |
| Declaration | `rustls = { version = "0.23.4", optional = true }` in `backend/Cargo.toml` |
| Feature gate | `tls-rustls = ["dep:rustls"]`, which is **not** in `default = ["tls-native"]` |
| Default build | Uses `tls-native` (native-tls). rustls code is not compiled into or run by the default shipped product |
| Other streams | 2.1.x does not contain rustls, so there is no cross-stream impact |

## What each option leads to

- **Option 1: Skip remediation (recommended)**
  - All in-scope 2.2.x versions are treated as not affected, so the issue goes to Step 8 Case C.
  - Proposed Jira actions, each needing separate confirmation:
    1. Comment on TC-8051 with the version impact table and this rationale: "rustls 0.23.4 appears in Cargo.lock for 2.2.0–2.2.4 only as an optional dependency behind the non-default `tls-rustls` feature; the product ships with `tls-native` by default, so the vulnerable code is not in the execute path." The comment includes the triage-security comment footnote.
    2. Set VEX Justification (`customfield_12345`) to **Vulnerable Code not in Execute Path**.
    3. Transition to Closed with resolution **Not a Bug**.
    4. Add the `ai-cve-triaged` label and post the summary comment, which @mentions the reporter and includes the footnote.
- **Option 2: Proceed with remediation**
  - Step 8 Case B for the 2.2.x stream. These are standard remediation tasks, with **no** `dev-dependency` label and **no** priority override. Cargo is a source dependency, so there are 2 tasks:
    - Upstream backport (or a dependency bump, if `release/0.4.z` already has the fix): bump `rustls` to >= 0.23.5 in `backend/Cargo.toml` and refresh `Cargo.lock`.
    - Downstream propagation in `rhtpa-release.0.4.z`, blocked by the upstream task.
  - Correct Affects Versions to RHTPA 2.2.0–2.2.4. Link the tasks to TC-8051 (Depend) and to the release Task from Step 7.5 (Blocks).

Waiting for the engineer to choose (1/2). No Jira changes will be made until they do.
