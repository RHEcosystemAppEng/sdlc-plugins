# Step 2.1.1 — Matrix Format Validation: TC-8001

**Issue**: TC-8001 — CVE-2026-31812 quinn-proto - Panic on large stream counts [rhtpa-2.2]
**Execution mode**: Interactive (Step 0.6: `FULLSEND_OUTPUT_DIR` absent)
**Issue stream scope**: `[rhtpa-2.2]` -> stream **2.2.x** (Konflux repo `rhtpa-release.0.4.z`)
**Canonical template**: `docs/templates/security-matrix.template.md`
**Matrix validated**: `security-matrix-no-forward-pointer-mock.md` (stream 2.2.x, `rhtpa-release.0.4.z`)

---

## 1. Template extraction

Required section headings (all `##` / `###` headings in the template, excluding the
informational `## Version Stream`):

| # | Required heading | Level |
|---|---|---|
| 1 | `## Supportability Matrix` | `##` |
| 2 | `### Source Pinning Method` | `###` |
| 3 | `## Ecosystem Mappings` | `##` |
| 4 | `## Forward Pointer` | `##` |

- `## Version Stream`: informational only, not enforced.
- `#### Container Images`: level 4 heading, so the 2.1.1 heading check does not cover it.

Ecosystem Mappings columns (taken from the template header row, order matters):

`Ecosystem | Repository | Lock File | Check Command | Upstream Branch`

---

## 2. Validation checks

### Check 1 — Required sections present

| Required heading | Present in matrix? | Result |
|---|---|---|
| `## Supportability Matrix` | Yes (line 10) | PASS |
| `### Source Pinning Method` | Yes (line 17) | PASS |
| `## Ecosystem Mappings` | Yes (line 21) | PASS |
| `## Forward Pointer` | **No** | **FAIL (auto-repairable)** |

`## Version Stream` is present (line 6). It is informational and not enforced.

### Check 2 — Ecosystem Mappings column structure

| Position | Expected | Actual | Match |
|---|---|---|---|
| 1 | Ecosystem | Ecosystem | Yes |
| 2 | Repository | Repository | Yes |
| 3 | Lock File | Lock File | Yes |
| 4 | Check Command | Check Command | Yes |
| 5 | Upstream Branch | Upstream Branch | Yes |

Result: **PASS**. The column count, names and order all match. Header cells have no extra whitespace, so no normalization repair is needed.

### Check 3 — Table parsability

| Table | Header row | Separator row (`---`) | Data rows | Result |
|---|---|---|---|---|
| Supportability Matrix | `Version \| Build \| Build Date \| backend \| Notes` | Present | 2 (2.2.0, 2.2.1) | PASS |
| Ecosystem Mappings | `Ecosystem \| Repository \| Lock File \| Check Command \| Upstream Branch` | Present | 1 (Cargo / backend) | PASS |

The Supportability Matrix columns are product-specific. The check only confirms that the table parses; it does not compare these column names with the template.

---

## 3. Auto-repair

**Issue detected**: missing `## Forward Pointer` section.
**Repair rule (Step 2.1.1)**: append the section to the end of the proposed matrix with the content `None`.

**Log:**

> Auto-repaired: appended missing Forward Pointer section to `security-matrix-no-forward-pointer-mock.md`.

**Proposed repaired matrix.** The repair is prepared in memory, and the original was not modified in place during validation:

```markdown
<!-- Last-Updated: 2026-06-28T10:00:00Z -->
<!-- SYNTHETIC TEST DATA — security-matrix.md fixture missing the Forward Pointer section for auto-repair eval testing -->

# Stream 1: rhtpa-release.0.4.z (2.2.x stream)

## Version Stream

This Konflux release repo covers the **2.2.x** product version stream.

## Supportability Matrix

| Version | Build | Build Date | backend | Notes |
|---------|-------|------------|---------|-------|
| 2.2.0 | 0.4.5 | 2025-12-03 | `v0.4.5` | |
| 2.2.1 | 0.4.8 | 2026-02-05 | `v0.4.8` | |

### Source Pinning Method

- **backend**: `artifacts.lock.yaml` (download URL contains tag, e.g., `v0.4.8`)

## Ecosystem Mappings

| Ecosystem | Repository | Lock File | Check Command | Upstream Branch |
|-----------|------------|-----------|---------------|-----------------|
| Cargo | backend | `Cargo.lock` | `git show <tag>:Cargo.lock` | `release/0.4.z` |

## Forward Pointer

None
```

The diff is a pure append. No existing line changes:

```diff
 | Cargo | backend | `Cargo.lock` | `git show <tag>:Cargo.lock` | `release/0.4.z` |
+
+## Forward Pointer
+
+None
```

### Local matrix write safety

These rules apply before the repair is written:

1. **Snapshot**: the exact matrix contents read above are kept as the source snapshot.
2. **Re-read and compare**: immediately before the write, re-read the target and compare its complete contents with the snapshot.
3. **Unchanged target**: write the repaired content.
4. **Changed target**: keep the current file and do not overwrite it. Either show a full merge and get fresh confirmation, or abort.
5. **Timestamp**: update `Last-Updated` only after a permitted write succeeds. A declined or aborted write leaves the file and its timestamp unchanged.

In this eval run no file is written. The eval instructions forbid external or tool side effects, and the input is a fixture. The repair is recorded here as the proposal that would be applied after a successful write-safety comparison.

---

## 4. Validation outcome

| Stream | Matrix | Issues | Classification |
|---|---|---|---|
| 2.2.x | `security-matrix-no-forward-pointer-mock.md` | Missing `## Forward Pointer` (auto-repaired) | **Repaired** |

**Result: REPAIRED.** Only an auto-fixable issue was found, and there are no warnings that need a user decision. Per Step 2.1.1, the auto-repair is reported and triage continues to aggregation **without prompting** the engineer. The pre-write comparison must show the target unchanged.

There were no critical warnings: `## Supportability Matrix` and `## Ecosystem Mappings` are both present, and both tables parse. Stream 2.2.x stays in the aggregated working matrix.

**Versions contributed to aggregation (stream 2.2.x):**

| Product Version | Build | Build Date | backend ref |
|---|---|---|---|
| 2.2.0 | 0.4.5 | 2025-12-03 | `v0.4.5` |
| 2.2.1 | 0.4.8 | 2026-02-05 | `v0.4.8` |

---

## 5. Related observations (outside Step 2.1.1 scope)

- **Step 0.3 staleness**: `Last-Updated: 2026-06-28T10:00:00Z` is 156 days before today (2026-12-01), well past the 14-day threshold. In a live run the engineer would be offered Refresh now, Proceed anyway, or Stop before Step 2.
- **Container Images section absent**: the template defines `#### Container Images`, but the matrix has no such section. The 2.1.1 heading check does not cover level 4 headings. The gap does trigger the **On-demand matrix population** procedure, which needs full image evidence and engineer confirmation before any write.
- **Stream 2.1.x**: the Security Configuration lists a 2.1.x stream (`rhtpa-release.0.3.z`), but no matrix fixture was supplied for it. The issue is scoped to `[rhtpa-2.2]`, so this validation covers only the 2.2.x matrix. A live run would validate every configured stream's matrix in the same way.
- **Config column naming**: the mock CLAUDE.md Version Streams table uses `Local Path` and has no `Security Matrix Path` column. The matrix file was mapped to stream 2.2.x using its `# Stream 1: rhtpa-release.0.4.z (2.2.x stream)` heading and `## Version Stream` text.
