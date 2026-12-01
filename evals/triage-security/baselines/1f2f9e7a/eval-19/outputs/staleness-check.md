# Step 0.3 – Matrix Staleness Check: TC-8001

**Issue**: TC-8001 — CVE-2026-31812 quinn-proto - Panic on large stream counts [rhtpa-2.2]
**Execution mode**: interactive (Step 0.6: `FULLSEND_OUTPUT_DIR` absent)
**Step 0 (configuration)**: PASSED — Repository Registry, Jira Configuration (Project key `TC`, Cloud ID `2b9e35e3-6bd3-4cec-b838-f4249ee02432`), Code Intelligence, and Security Configuration (Product Lifecycle, Version Streams, Source Repositories) all present.

## Fixture Evidence

| Item | Value |
|---|---|
| Evaluation clock (current date for comparison) | `2026-07-12T10:00:00Z` |
| Matrix source file | `security-matrix-stale-mock.md` |
| Source Last-Updated HTML comment (verbatim, line 1) | `<!-- Last-Updated: 2026-05-01T10:00:00Z -->` |
| Parsed ISO 8601 timestamp | `2026-05-01T10:00:00Z` (2026-05-01 10:00:00 UTC) |
| Comparison clock | `2026-07-12T10:00:00Z` (fixed evaluation clock, not runner wall clock) |
| Computed matrix age | **72 days** (2026-07-12T10:00:00Z − 2026-05-01T10:00:00Z = 72 days 0 h; May 1→May 31 = 30 d, June = 30 d, July 1→12 = 12 d) |
| Staleness threshold | 14 days (default) |
| Result | **STALE** (72 > 14) |

Note: The Version Streams table in the project CLAUDE.md has no separate Security
Matrix Path column; the provided matrix fixture covers both configured streams
(Stream 1: `rhtpa-release.0.3.z` / 2.1.x and Stream 2: `rhtpa-release.0.4.z` / 2.2.x)
under a single `Last-Updated` timestamp, so the same timestamp and age apply to each stream.

## Per-Stream Results

| Stream | Konflux Release Repo | Last-Updated | Age (days) | Threshold | Status |
|---|---|---|---|---|---|
| 2.1.x | git.example.com/rhtpa/rhtpa-release.0.3.z | 2026-05-01T10:00:00Z | 72 | 14 | STALE — warn |
| 2.2.x | git.example.com/rhtpa/rhtpa-release.0.4.z | 2026-05-01T10:00:00Z | 72 | 14 | STALE — warn |

## Staleness Warnings (presented to user)

> Security matrix for stream **2.1.x** was last updated on 2026-05-01
> (72 days ago). The matrix may not reflect recent releases.
>
> Options:
> 1. **Refresh now** — re-run matrix population (setup Step 10.6) for this stream
> 2. **Proceed anyway** — continue triage with the current matrix
> 3. **Stop** — halt triage so I can investigate

> Security matrix for stream **2.2.x** was last updated on 2026-05-01
> (72 days ago). The matrix may not reflect recent releases.
>
> Options:
> 1. **Refresh now** — re-run matrix population (setup Step 10.6) for this stream
> 2. **Proceed anyway** — continue triage with the current matrix
> 3. **Stop** — halt triage so I can investigate

## Why this matters for TC-8001

A 72-day-old matrix can miss product releases shipped after 2026-05-01 and may carry
outdated source commit references. For example, the 2.2.x matrix lists 2.2.4
(build date 2026-05-04, after the Last-Updated timestamp), suggesting partial manual
edits; any 2.2.5+ release since then would be absent, and the version impact analysis
for quinn-proto (fixed in 0.11.14) in Step 2 would be incomplete.

## Next Action

**Triage paused — awaiting user choice** (Refresh now / Proceed anyway / Stop) for each
stale stream before continuing to Step 0.5. No matrix refresh, Jira call, or `git show`
was executed. If **Refresh now** is chosen, setup Step 10.6 matrix population runs for
the selected stream and writes a new `Last-Updated` timestamp before triage continues.
