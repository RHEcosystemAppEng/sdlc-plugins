# Steps 2–3 – Reproduce/Trace and Codebase Investigation: ACME-510

## Step 2 – Reproduce / Trace

### Runnable reproduction
The Steps to Reproduce are runnable in principle (start backend, `curl` the
endpoint, inspect headers):

```
curl -si "http://localhost:8080/api/v2/advisories?publishedAfter=2025-01-01&publishedBefore=2025-06-30&limit=10" | head -20
curl -si "http://localhost:8080/api/v2/advisories?limit=10" | head -20   # control: unfiltered
```

**Outcome: not executed** — this eval forbids running external services, and the
acme-backend repository (`/home/dev/repos/acme-backend`) is not available in this
environment. Reproduction status: **environment-dependent / not attempted**.

### Code-path trace (from the bug report)
- Entry point: HTTP handler for `GET /api/v2/advisories`.
- Divergence: the unfiltered path emits `X-Total-Count` and `Link`; the path taken
  when `publishedAfter` / `publishedBefore` are present does not, while still
  returning correctly filtered bodies.
- This strongly indicates **two distinct response-building branches** in the list
  handler (or query layer), where only the unfiltered branch computes the total
  count and attaches pagination headers. The filtered branch most likely returns
  only the page of items (e.g., a plain `Vec<Advisory>` / `Json(items)`) without the
  paginated wrapper / total count.

## Step 3 – Codebase Investigation

### Target repository
- Repository Registry: single entry `acme-backend` (Rust backend service,
  Serena instance `serena_backend`, path `/home/dev/repos/acme-backend`).
- Selected because the bug concerns a backend REST endpoint. (The Component
  `sdlc-workflow` does not map to a registered repo and does not help narrow scope.)

### Code intelligence availability
- The Registry lists `serena_backend`, but the Code Intelligence section states
  **no Serena MCP servers are configured**. Per the skill's fallback rule,
  Read/Grep/Glob on the repo path would be used instead.
- Intended searches (Serena or Grep equivalent):
  - `search_for_pattern("/api/v2/advisories|\"/advisories\"")` — locate route registration
  - `search_for_pattern("X-Total-Count|x-total-count")` — locate where pagination headers are set
  - `search_for_pattern("publishedAfter|published_after|publishedBefore|published_before")` — locate filter parsing/branch
  - `find_symbol("Paginated", substring_matching=true)` / `find_symbol("pagination", substring_matching=true)` — shared pagination helper
  - `find_referencing_symbols(<pagination header helper>)` — confirm which handlers/branches call it

### Findings from the provided repository context (repo-context-mock.md)
**Important gap:** the supplied repository context does **not** describe the
advisories endpoint. It documents code for a different bug (ACME-500): the
plan-feature `CONVENTIONS.md` heading-extraction issue (`line[3:]` not stripping
trailing whitespace in `plugins/sdlc-workflow/skills/plan-feature/SKILL.md`).
That code path is unrelated to HTTP pagination headers and is **not** used as
evidence for ACME-510.

Consequently, the following could **not** be verified from the available context:
- The concrete file(s) implementing `GET /api/v2/advisories`
- The pagination header helper symbol name
- The query/service function that applies date filters
- Existing test files for the advisories endpoint

These are listed as investigation targets rather than asserted facts. No file
paths are fabricated.

### CONVENTIONS.md
Repository context states acme-backend has **no CONVENTIONS.md** at its root.
No convention-driven Implementation Notes apply.

### Test patterns
No existing advisories-endpoint tests were surfaced in the provided context. The
implementer must locate the existing endpoint/integration tests for advisories
(e.g., by grepping test modules for `/api/v2/advisories`) and add the reproducer
alongside them, following their request/assertion style.

### Reusable utilities (expected, to be confirmed)
- The helper that the **unfiltered** branch already uses to compute total count
  and emit `X-Total-Count` / `Link` headers. The fix should reuse it in the
  filtered branch rather than reimplementing header logic.

### Persistence-impact analysis
- The defect is in HTTP response construction (headers) for a read-only list
  endpoint. Header values (total count, next link) are computed per request from
  the query; nothing is written to the database.
- **No persistence boundary** — no data migration required.

### Decomposition check (Step 6)
Single symptom (missing pagination headers on the filtered path) with a single
probable cause (filtered branch bypasses pagination metadata). Not a
multi-root-cause bug; a single Task is appropriate.
