# implement-task: TC-9202 — Add package search functionality

## Step 0 – Validate Project Configuration

Checked the project CLAUDE.md (`claude-md-mock.md`) under `# Project Configuration`:

| Section | Status |
|---|---|
| Repository Registry | PASS — `trustify-backend` → Serena instance `serena_backend`, path `./` |
| Jira Configuration | PASS — Project key `TC`, Cloud ID `2b9e35e3-...`, Feature issue type ID `10142` (also PR field `customfield_10875`, GitHub Issue field `customfield_10747`) |
| Code Intelligence | PASS — naming convention `mcp__<serena-instance>__<tool>`, instance `serena_backend` (rust-analyzer) |

Configuration is valid. Proceeding.

## Step 0.5 – Jira Access

I would call Jira through the Atlassian MCP first, and offer the REST API fallback only if MCP fails. (Simulated for this eval: the issue content comes from `task-incomplete.md`.)

## Step 1 – Fetch and Parse Jira Task

`jira.get_issue("TC-9202")` → parsed the structured description:

| Section | Present? | Content / Assessment |
|---|---|---|
| Repository | Yes | `trustify-backend` (found in the Repository Registry) |
| Target Branch | Yes | `main`, so the mode is **default** (no Target PR, no Bookend Type) |
| Description | Yes, but too vague | "Add search capabilities to the package module so users can find packages more easily." It does not say which fields are searched, what the query syntax is, or what the response looks like |
| Files to Modify | Yes | `modules/fundamental/src/package/endpoints/mod.rs`: add search route |
| Files to Create | Yes | `modules/fundamental/src/package/endpoints/search.rs`: search endpoint handler |
| **API Changes** | **Missing** | No endpoint path, HTTP method, query parameters, or response type given |
| **Implementation Notes** | **Missing** | No patterns, code references, or guidance on the service layer / query helpers |
| Acceptance Criteria | Yes, but not testable | "Users can search for packages", "Search results are relevant", "Performance is acceptable". None of these can be checked objectively |
| Test Requirements | Yes, but not specific | "Test that search works correctly". No cases, inputs, or expected outputs |
| Dependencies | Not present | Optional. None to verify |
| Target PR / Review Context / Bookend Type | Not present | Optional. Mode = **default** |
| GitHub Issue (`customfield_10747`) | Would read from issue fields | Not in the mock, so skipped silently |

### Result: the description is incomplete. Execution stops here.

The skill says: *"If any required section is missing or the description doesn't follow the template, list the gaps, ask the user for clarification, and stop execution immediately."*

So I do **not** go on to Step 1.5 (digest check), Step 2 (dependencies), Step 3 (assign / transition to In Progress), Step 5 (branch creation), or any implementation planning or code changes. Jira stays in **To Do**, unassigned. No branch is created and no files are changed.

---

## Message to the user

> TC-9202 ("Add package search functionality") does not have enough detail to implement safely. I've stopped before changing anything: I haven't assigned it, transitioned it in Jira, created a branch, or edited code. Please fill in the gaps below, either by updating the Jira description or by re-running `/plan-feature` for TC-9001. Then re-run `/implement-task TC-9202`.
>
> **Missing sections**
>
> 1. **API Changes**: please give the endpoint contract:
>    - Path and method. For example, is it a new `GET /api/v2/package/search`, or a `q`/filter query parameter on the existing `GET /api/v2/package` (`list.rs`)?
>    - Query parameters (e.g. `q`, `name`, `version`, `purl`, `license`), plus pagination and sort parameters (`offset`, `limit`, `sort`).
>    - Response type. Is it `PaginatedResults<PackageSummary>`, as the other list endpoints use?
>    - Error responses (e.g. 400 for an empty or invalid query).
> 2. **Implementation Notes**: please give the patterns to follow, for example:
>    - Should this reuse the shared filtering/pagination helpers in `common/src/db/query.rs`?
>    - Should it use the existing search module (`modules/search/`, `SearchService`, `GET /api/v2/search`), or follow `AdvisoryService`'s search in `modules/fundamental/src/advisory/service/advisory.rs`? Or should it be a standalone implementation in `PackageService`?
>    - Does `PackageService` (`modules/fundamental/src/package/service/mod.rs`) need a new `search` method? If so, that file should be added to **Files to Modify**.
>    - What matching semantics: exact, prefix, case-insensitive `ILIKE`, or PostgreSQL full-text search? Is a DB index / migration needed?
>    - Should the `tower-http` caching config apply to this route?
>
> **Sections that are present but too vague to verify**
>
> 3. **Description**: which package fields are searchable, and what does "find packages more easily" mean in concrete terms?
> 4. **Acceptance Criteria**: each one needs to be objectively verifiable:
>    - "Users can search for packages" → e.g. "`GET /api/v2/package?q=openssl` returns 200 with a `PaginatedResults<PackageSummary>` containing only packages whose name contains `openssl` (case-insensitive)".
>    - "Search results are relevant" → define the matching or ranking rules and the result order.
>    - "Performance is acceptable" → give a measurable target (e.g. p95 latency under N ms at M packages, results always paginated with a max `limit`), or remove it.
> 5. **Test Requirements**: list concrete cases, e.g. a match by name, no matches (empty `items`, `total: 0`), case-insensitivity, pagination (`limit`/`offset`), invalid or empty query, and combined filters. Integration tests would go in `tests/api/` (is a new `tests/api/package.rs` expected? It is not currently listed in Files to Create).
>
> **Possible scope gaps to confirm** (based on the repository layout)
>
> - `modules/fundamental/src/package/service/mod.rs`: search logic probably belongs in `PackageService` (the `model/ + service/ + endpoints/` pattern).
> - `tests/api/package.rs` (or similar): a location for the integration tests.
> - `docs/api.md`: the REST API reference would need the new endpoint documented.
>
> When these are clarified, I'll continue from Step 1.5: verify the description digest, check dependencies, assign the task and move it to In Progress, branch `TC-9202` from `main`, implement, test, and open the PR.

---

## What would happen after clarification (for reference only, not executed)

Mode is **default**:
1. Step 1.5: verify the `[sdlc-workflow] Description digest:` comment against the updated description. An edit made to supply the missing info will likely cause a digest mismatch, so I would ask the user whether to proceed or regenerate via plan-feature.
2. Step 2: verify any dependencies are Done.
3. Step 3: `jira.user_info()`, assign TC-9202 to that user, transition to In Progress.
4. Step 4: use `mcp__serena_backend__get_symbols_overview` / `find_symbol` on `package/endpoints/mod.rs`, `package/endpoints/list.rs`, `package/service/mod.rs`, sibling `advisory/` endpoints and service, `common/src/db/query.rs`, and `modules/search/`. Read `CONVENTIONS.md` to get the CI check commands. Analyze conventions in sibling code.
5. Step 5: `git checkout main && git pull && git checkout -b TC-9202`.
6. Steps 6–9: implement within scope, write documented integration tests with value-based assertions, check each AC, then run self-verification (scope containment, duplication against `SearchService`/`query.rs`, CI checks from CONVENTIONS.md, per-crate Rust tests resolved with `cargo metadata`, etc.).
7. Step 10: Conventional Commit `feat(package): add package search endpoint` with footer `Implements TC-9202` and an `Assisted-by` trailer. Push and open a PR with `--base main` and description `Implements [TC-9202](<webUrl>)`.
8. Step 11: set `customfield_10875` (ADF inlineCard) to the PR URL, add a comment with the `implement-task` footnote, transition to In Review.
