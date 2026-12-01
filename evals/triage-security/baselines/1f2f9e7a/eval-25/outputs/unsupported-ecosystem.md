# Unsupported Ecosystem Notification: TC-8040

> "**Unsupported ecosystem**: Go modules is not yet supported for automated triage.
> Manual assessment is required."

## Details

| Item | Value |
|------|-------|
| Issue | TC-8040: CVE-2026-31812 quinn-proto - Panic on large stream counts [rhtpa-2.2] |
| CVE | CVE-2026-31812 |
| Vulnerable library | quinn-proto (affected `< 0.11.14`, fixed in `0.11.14`) |
| Issue stream scope | 2.2.x |
| Detected ecosystem | Go modules |
| Ecosystems configured in Ecosystem Mappings | 2.1.x: Cargo, RPM. 2.2.x: Cargo, RPM |

Go modules has no row in either stream's `security-matrix.md` Ecosystem Mappings table.
That means there is no lock file path, check command, or upstream branch to use for
version impact analysis. Go modules is also missing from the skill's ecosystem
classification table, so the remediation task structure is undefined.

Automated triage has **stopped at Step 1** for this ecosystem. Nothing was changed in Jira:
- Not assigned or transitioned
- Affects Versions not changed (it is still `RHTPA 2.0.0`, which does not match the `[rhtpa-2.2]` scope)
- No comments, links, or remediation tasks created
- No `ai-cve-triaged` label added

## Recommended Next Steps (manual)

1. **Assess the issue manually.** Check which supported versions (2.1.0, 2.1.1, 2.2.0 to 2.2.4,
   and the development stream) ship a vulnerable version. Inspect the relevant Go
   dependency files (`go.mod` / `go.sum`) at each pinned commit from the supportability matrix.
2. **Check the ecosystem classification.** The library (quinn-proto) and the RUSTSEC advisory
   suggest a Rust/Cargo crate. If Go modules was misdetected, confirm the correct ecosystem
   (Cargo is supported) and re-run `/sdlc-workflow:triage-security TC-8040`.
3. **Optionally add Go modules support.** Add a `Go modules` row (repository, lock file such as
   `go.sum`, check command, upstream branch) to each stream's Ecosystem Mappings table. Then
   give it a category (source dependency) in the skill's ecosystem classification table so
   later triages can be automated.
4. **Refresh the matrix.** Both stream matrices were last updated 2026-06-28 (156 days ago).
   Consider refreshing them through `/setup` before any re-triage.
