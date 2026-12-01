# TC-8060 — Step 2: Version Impact Analysis

CVE-2026-99010: h2 < 0.4.5 (fixed in 0.4.5). Issue scope is **2.2.x**.

## 2.1 – Supportability matrix (security-matrix-mock.md)

Both streams were enumerated from the Version Streams table. The format check found every required section present (Supportability Matrix, Source Pinning Method, Ecosystem Mappings, Forward Pointer), so validation passed.

| Stream | Version | Build | backend ref | Notes |
|--------|---------|-------|-------------|-------|
| 2.1.x | 2.1.0 | 0.3.8 | `v0.3.8` | |
| 2.1.x | 2.1.1 | 0.3.12 | `v0.3.12` | |
| 2.2.x | 2.2.0 | 0.4.5 | `v0.4.5` | |
| 2.2.x | 2.2.1 | 0.4.8 | `v0.4.8` | |
| 2.2.x | 2.2.2 | 0.4.9 | `v0.4.8` | backend retag of 2.2.1 |
| 2.2.x | 2.2.3 | 0.4.11 | `v0.4.11` | |
| 2.2.x | 2.2.4 | 0.4.12 | `v0.4.12` | |

## 2.2 – Development stream

No Jira version metadata (unreleased versions) was available in this eval. 2.2.x is the latest configured stream ("no forward pointer"). Without `getJiraIssueTypeMetaWithFields` output, a development stream cannot be identified, and it was **not checked**. The engineer must confirm whether an unreleased development version exists and check its branch HEAD.

## 2.3 – Dependency versions (simulated `git show <tag>:Cargo.lock | grep -A2 'name = "h2"'`)

> **Data discrepancy flagged.** The two fixtures disagree on h2 versions for the 2.2.x stream:
> - `vuln-issue-transitive.md` (TC-8060 mock dependency chain and lock evidence): Cargo.lock for **2.2.0 through 2.2.2 has h2 0.4.4** and for **2.2.3+ has h2 0.4.5**.
> - `security-matrix-mock.md` ("h2 versions by tag"): v0.4.5 → 0.4.8, v0.4.8 → 0.4.8, v0.4.11/v0.4.12 → 0.4.9. Under these values no version would be affected.
>
> This analysis uses the issue fixture's lock-file evidence for 2.2.x. That evidence is scenario-specific for TC-8060 and is the data the task instructs to use. In a real triage, the actual `git show` output would decide the question. **Engineer confirmation is required** before the Step 3 Affects Versions correction. For the out-of-scope 2.1.x stream, only the matrix data exists (h2 0.4.5).

## 2.4 – Version Impact Table

```
Version Impact for CVE-2026-99010 (h2 < 0.4.5):

| Version | h2      | Affected? | Notes |
|---------|---------|-----------|-------|
| 2.1.0   | 0.4.5   | NO        | out of issue scope (2.1.x); matrix data, tag v0.3.8 |
| 2.1.1   | 0.4.5   | NO        | out of issue scope (2.1.x); matrix data, tag v0.3.12 |
| 2.2.0   | 0.4.4   | YES       | tag v0.4.5 |
| 2.2.1   | 0.4.4   | YES       | tag v0.4.8 |
| 2.2.2   | —       | YES       | same as 2.2.1 (backend retag of v0.4.8; lock check skipped, result carried forward) |
| 2.2.3   | 0.4.5   | NO        | tag v0.4.11; ships fixed version |
| 2.2.4   | 0.4.5   | NO        | tag v0.4.12; ships fixed version |
| dev     | n/a     | UNKNOWN   | development stream not determinable without Jira version metadata |
```

**Summary:** within the issue scope (2.2.x), **2.2.0, 2.2.1 and 2.2.2 are affected**. 2.2.3 and 2.2.4 already ship h2 0.4.5. No other stream is affected (2.1.x ships 0.4.5), so Case A cross-stream impact does not apply.

### 2.3.5 – Dependency chain context

Simulated from the manifest and Cargo.lock evidence in the TC-8060 fixture:

```
Dependency chain for h2:
  backend (workspace) → reqwest → hyper → h2
  Type: transitive (3 levels deep)
  Profile: production (reqwest is a runtime dependency in [dependencies])

Resolved versions in affected lock files (2.2.0–2.2.2):
  reqwest 0.12.5  → depends on hyper
  hyper   1.4.1   → depends on h2
  h2      0.4.4   (vulnerable; fixed in 0.4.5)

Fixed lock files (2.2.3+): h2 0.4.5

First appeared: 2.1.0 (initial project setup; reqwest has always depended on hyper/h2)
Present in all versions

Remediation: two-tier
  1. Preferred: bump the direct dependency (reqwest, and with it hyper)
     to a version whose transitive closure resolves h2 >= 0.4.5
  2. Fallback: pin h2 directly (cargo add h2@0.4.5 / cargo update -p h2 --precise 0.4.5)
     if the reqwest/hyper bump is not viable (breaking API changes, no compatible release)
```

Manifest evidence: `backend/Cargo.toml` declares `reqwest = { version = "0.12", features = ["json"] }` under `[dependencies]`. h2 is **not** a direct dependency.

Scope assessment:
- Production dependency. It is not in `[dev-dependencies]` or `[build-dependencies]`, and it is not feature-gated optional. So there is no `dev-dependency` label, no priority override, and no VEX "not in execute path" option.
- Intermediate packages: hyper (h2's direct consumer) and reqwest (backend's direct dependency). If hyper 1.4.1 or reqwest 0.12.5 constrain h2 to a range that excludes 0.4.5, coordination with those maintainers or a higher hyper/reqwest version is needed. The fixture does not record their version requirements, so that is **unverified**.

## 2.5 – Upstream fix status

| Stream | Ecosystem | Upstream Branch | Version at HEAD | Fixed? |
|--------|-----------|-----------------|-----------------|--------|
| 2.2.x  | Cargo     | release/0.4.z   | not inspected (git show forbidden in eval) | **Likely YES, unverified.** Tags v0.4.11 and v0.4.12, cut from this branch, already ship h2 0.4.5 |

Implication: the fix has most likely already landed on `release/0.4.z`, because the 2.2.3/2.2.4 builds ship h2 0.4.5. If an engineer confirms this with `git -C /home/dev/repos/rhtpa-backend show release/0.4.z:Cargo.lock | grep -A2 'name = "h2"'`, remediation for 2.2.x reduces to the dependency-bump/propagation path, or to "upgrade to 2.2.3+". If the affected 2.2.0–2.2.2 releases need a fix of their own, use the two-tier transitive approach in remediation.md.

## Steps 3–7 summary (proposed, not executed)

- **Step 3 – Affects Versions correction (scoped to 2.2.x):** PSIRT set `RHTPA 2.2.0`. Lock evidence supports **RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2**. The proposal is to add 2.2.1 and 2.2.2 and keep 2.2.0. 2.2.3 and 2.2.4 stay excluded. Version IDs must be discovered dynamically. This needs confirmation, and the correction comment must carry the footnote.
- **Step 4 – Duplicates/siblings:** JQL `project = TC AND issuetype = 10024 AND labels = CVE-2026-99010` was not run. Step 4.3 (cross-CVE overlap) is skipped because the Upstream Affected Component field is not configured.
- **Step 5 – Lifecycle:** the product pages URL was not queried. EOL status for 2.2.0–2.2.2 is unverified.
- **Step 6 – Already fixed:** no resolved siblings are known. Note that 2.2.3+ already ships the fix in the latest releases.
- **Step 7 – Concurrent triage:** skipped, because the Upstream Affected Component field is not configured.
- **Step 7.5 – Release Jira:** find or create "RHTPA <next 2.2.z> Release Tasks" Epic and "RHTPA <next 2.2.z> CVE triage" Task. The version must be confirmed individually by the engineer and is not inferred here.
