# Changelog

All notable changes to the sdlc-workflow plugin are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- `triage-bug`: derive sections and requiredness from the configured bug template,
  recognize common heading variants, and carry missing-section gaps through triage
  comments and generated Tasks instead of stopping incomplete reports. Empty
  descriptions still stop; unstructured descriptions proceed with a warning.
- `triage-bug`: await an explicit Keep, Replace, or Augment choice when Affects
  Version/s is already set; unavailable interactive input pauses triage rather
  than implicitly choosing Keep.
- `triage-bug`: validate template tables, reserve heading matches before aliases,
  bind renamed sections for downstream use, recognize ATX closing hashes, and
  preserve introductory context. Treat Jira content as untrusted data and stop
  retries when a linked or unlinked fix Task already exists; the retry lookup is
  not a concurrency lock.
- `triage-bug`: transport REST arguments as literal data, reject normalized template
  heading collisions, and preserve unstructured reporter evidence downstream.
  Refresh Affects Version/s before writing and renew confirmation on changes.
- `triage-bug`: require identity, visibility, and prior-create evidence for retry
  checks; review unlinked content-only matches rather than trusting them. Post the
  digest before linking new Tasks; allow explicitly authorized missing-digest
  completion only against an unchanged trusted original persisted snapshot.

### Changed

- Bug template: Attachments is now optional. `report-bug` still enforces the configured
  Required Sections table when creating Bugs; `triage-bug` reports missing required
  sections as gaps, including Attachments when a project's template still requires it.

## [0.14.3] - 2026-12-09

### Fixed

- `triage-security`: issues with no Jira remote links are accepted as a legitimate
  "no remote links" result; the pre-script now requires the remotelink endpoint to return
  a real JSON array via `jira-client get_remote_links --strict` (an empty array included) and
  fails closed on a malformed or missing prefetch instead of coercing it to `[]`
- `verify-pr`: the CI dispatch workflow no longer uses `pull_request_target` (blocked by
  GitHub on public repositories); it is manually dispatched with a `pr_number` input,
  privileged jobs skip non-`main` refs, the PR payload is passed through files instead of
  env/args, and dispatch fails closed when the PR head moves during the CI wait

## [0.14.2] - 2026-12-01

### Changed

- Release process: the version bump now lands through a pull request, and the push, fetch and
  remote steps are spelled out explicitly

### Fixed

- `triage-security`: remediation Tasks linked from sibling Vulnerabilities are now part of the
  trusted Fullsend bundle, so linking or label-editing them no longer aborts every poll with
  `unauthorized action target`
- `triage-security`: a moved issue returned under a different key, or a deleted or
  permission-restricted link, is skipped instead of widening the trusted target set or aborting
  the poll
- `triage-security`: when the cosign SBOM comparison disagrees with `rpms.lock.yaml`, the lock-file
  classification stays the reported origin (marked disputed) rather than an unresolved tie

## [0.14.1] - 2026-11-27

### Added

- `triage-security`: Fullsend runs assign the Vulnerability to the runner identity, and the new
  optional `Triage status transitions: disabled` setting keeps the issue in its current status
  while comments, links, remediation tasks and the `ai-cve-triaged` label still apply
- `triage-security`: created and reused triage issues inherit the parent Vulnerability's security
  level, re-read live before creation or repair
- `implement-task`: validated task values are checked against later override paths, with a
  conflict test required whenever a later write path exists

### Changed

- `implement-task`: execution modes are resolved once, each rule has a single home, and Step 9 is
  a check index; self-verification guidance moved to `shared/self-verification.md`
- `setup`: constraints and security-config templates retargeted to the restructured
  `implement-task` steps, and the security matrix documents the `Triage status transitions` setting

### Fixed

- `triage-security`: live ownership checked before any executor mutation; human-owned
  Vulnerabilities are skipped in Fullsend runs
- `triage-security`: fails closed on a blank `Triage status transitions` setting and omits the
  Step 0.8 transition when transitions are disabled
- `jira-client`: rejects `custom_fields` security conflicts that disagree with the validated level
- `implement-task`: the description digest check runs and scopes unlisted docs, the digest temp
  path no longer depends on `$TMPDIR`, the Step 9 index carries its decisive facts, and three
  self-verification checks are repaired
- `triage-security` and `verify-pr`: Fullsend presence gates delivered in Tirith's accepted
  `test` dialect
- Eval runner: native gate evidence pairing hardened, contradictory gate judgments rejected, and
  the tested plugin staged under an `sdlc-workflow` directory

## [0.14.0] - 2026-11-19

### Added

- Fullsend dual-mode execution for `triage-security`, with validated trusted input,
  tokenless sandbox analysis, and structured authorized or report-only Jira output
- Fullsend-native execution for `verify-pr`, with agent, policy, input/result schemas,
  and pre/post runner scripts
- `discover` entry point in `triage-security` for untriaged Vulnerabilities
- Runner-side mutation authorization opt-in in `triage-security`
- Verified container image identity capture in `setup` — new Container Images table in
  the security matrix (release commit SHA, image digest, CPE, revision-label check)
- Fail-closed coverage requirement for documented fail-open risks in `plan-feature`
- Shared-artifact writer path mapping and scope boundaries in `plan-feature`
- Eval assertion checks against requirements and fixtures in `implement-task`

### Changed

- Fullsend agents run on `claude-opus-5-5` at explicit medium effort; CLI and sandbox
  image bumped together to v0.52.0
- Fullsend runner Jira access moved to the Atlassian API gateway
- AI commit trailer convention is now harness-agnostic

### Fixed

- `triage-security`: status-transition targets resolved against the live Jira workflow
- `triage-security`: `discover` fails closed when Jira identity or access is unverified,
  and names the failing check
- `triage-security`: redundant executor comment footer removed
- `triage-security`: all matrix write paths secured; image identity verified on population
- `triage-security`: CLAUDE.md read errors reported as ERROR diagnostics
- `triage-security`: `FULLSEND_OUTPUT_DIR` created in sandbox mode
- `triage-security` and `verify-pr`: Fullsend presence gates rewritten to the `test`
  builtin so Tirith no longer blocks the `[ ... ]` test form and the gate runs
- `verify-pr`: fails closed when the Jira identity cannot be verified; requires Browse
  Projects before trusting an empty search
- `verify-pr`: waits on and reports commit statuses in the dispatch gate and CI Status
- Security matrix updates protected from concurrent writes
- `setup`: product-neutral matrix version header and aligned dynamic source columns

## [0.13.10] - 2026-10-07

### Added

- Release Jira orchestration and cross-CVE dedup in `triage-security`
- Module-level test requirement before committing for Rust repos in `implement-task`

### Fixed

- CVE Upstream Affected Component used for dedup matching in `triage-security`
- Cargo metadata resolution for crate name in workspace repos in `implement-task`

## [0.13.9] - 2026-08-24

### Added

- Symbol deduplication guidance in `implement-task` — search target package for existing constants, enums, and type aliases before declaring new ones
- Defensive property access guidance in `implement-task` — null/undefined guards when consuming data from external modules

## [0.13.8] - 2026-07-31

### Added

- Cross-cutting call-site enumeration step in `plan-feature`
- Query-scope verification for subset-targeted batch operations in `implement-task`
- Dead parameter detection and sibling pattern override in `implement-task`
- Reuse-over-duplication decision step in `implement-task`
- Persistence-impact analysis to Step 3 in `triage-bug`
- Skillsaw CI check documented in CONVENTIONS.md

### Changed

- Condensed `implement-task` SKILL.md to fit within 16,000-token context budget

### Fixed

- Scope containment rules strengthened in `implement-task`
- Step 1.5 digest backward-compatibility wording in `implement-task`
- Digest assertion accepts simulated hashes in eval mode for `plan-feature`

## [0.13.7] - 2026-07-27

### Changed

- Ecosystem classification rules consolidated in `triage-security`
- Case naming aligned to document order (A→B→C) in `triage-security`

### Fixed

- Remediation task generation logic in Step 8 of `triage-security`

## [0.13.6] - 2026-07-24

### Added

- Project-level sandbox credential deny entries in `.claude/settings.json` for GCP, Anthropic/Vertex AI, GitHub, and AWS env vars
- Sandbox credential isolation documentation in README

## [0.13.5] - 2026-07-23

### Fixed

- Version footer generation moved from workflow into render_summary.py in `run-evals`
- Eval-baseline workflow skipped on fork repositories

## [0.13.4] - 2026-07-23

### Added

- Affects Version extraction and resolution in `triage-bug` — extracts version from bug description, matches against Jira project versions, and sets affectsVersions field
- Affects Version constraints §1.88–1.91 for `triage-bug`

### Fixed

- CI sandbox credential isolation for eval pipeline

## [0.13.3] - 2026-07-22

### Added

- Environment/Version required section in default bug template for `report-bug`

### Fixed

- Fork detection added to Step 10 PR creation flows in `implement-task`

## [0.13.2] - 2026-07-10

### Fixed

- Explicit Issue Type field added to Step 6d sub-task creation templates in `verify-pr`

## [0.13.1] - 2026-07-09

### Added

- Format validation for Step 2.1 matrix loading in `triage-security`
- Canonical security matrix template in `docs/templates`

### Fixed

- Release instructions use explicit repo name instead of hardcoded remote

## [0.13.0] - 2026-07-09

### Changed

- **Breaking:** GitHub org migrated from `mrizzi` to `RHEcosystemAppEng` — existing users must re-add the marketplace with `/plugin marketplace add RHEcosystemAppEng/sdlc-plugins`
- Added Contributor Covenant Code of Conduct v2.1

## [0.12.3] - 2026-07-07

### Added

- Decision logic for dev-only and feature-gated dependencies in `triage-security`
- Transitive dependency remediation guidance in task templates for `triage-security`
- Contributors ladder with CONTRIBUTING.md, CODEOWNERS, and GitHub Issue templates (TC-5072)

### Fixed

- Guard clause for Case B unscoped issues in `triage-security`
- SBOM results no longer split into separate files in `triage-security`

## [0.12.2] - 2026-07-03

### Fixed

- Non-plannable requirement flagging added to impact map step in `plan-feature`
- Direct dependency requirement clarified for create-branch bookend in `plan-feature`
- Eval assertions rewritten for file-based evidence in `plan-feature`

## [0.12.1] - 2026-07-02

### Added

- Documentation task generation from Feature description signals in `plan-feature`
- Testing task generation from readiness template in `plan-feature`

### Fixed

- Documentation tasks exempted from template and dependency assertions in `plan-feature`

## [0.12.0] - 2026-07-02

### Added

- Epic creation and grouping strategies with configurable hierarchy preferences in `plan-feature` (TC-4869)
- Parent issue linking step in `plan-feature` (TC-4870)
- Early assignment and Assigned transition at Step 0.8 in `triage-security` (TC-5008)
- Cross-CVE traceability links and comments at Step 4.3 in `triage-security` (TC-5009)

### Fixed

- Traceability links created at identification time instead of after confirmation in `triage-security` (TC-5009)

## [0.11.1] - 2026-07-01

### Added

- Deployment context classification for remediation tasks in `triage-security`
- Concurrent triage detection before remediation task creation in `triage-security`
- Staleness detection for `security-matrix.md` in `triage-security`
- Embargo warning gate for high-severity CVEs in `triage-security`
- Optional SBOM-based base image verification via cosign in `triage-security`
- Ready for QA discovery category with remediation task completion check in `triage-security`
- ProdSec contact config and vulnerability creator @mention in `triage-security`
- Description digest comment on remediation task creation in `triage-security`
- External CVE data enrichment from MITRE and OSV.dev in `triage-security`
- Proactive cross-stream remediation with `security-preemptive` label in `triage-security`
- Cross-CVE overlap detection via Upstream Affected Component in `triage-security`
- `get_remote_links` command in `jira-client`
- Priority and `fixVersion` REST API fallback in `jira-client`
- Priority and `fixVersion` inheritance in `plan-feature` task creation
- Priority and `fixVersion` prompts in `define-feature`
- Dynamic issue type discovery and hierarchy mapping in `plan-feature`
- Jira Field Defaults configuration step in `setup`
- Bug and Hierarchy configuration in `setup`
- Hierarchy preferences step and configuration contract in `setup`
- Priority and `fixVersion` field handling constraints

### Changed

- Cross-CVE overlap fields made configurable via `/setup` in `triage-security`
- Unsupported ecosystem message generalized to use placeholder in `triage-security`

### Fixed

- Step numbering consistency (7.0/7 → 7/8) in `triage-security`
- SBOM verification output line made mandatory for RPM packages in `triage-security`
- Created column added to Ready for QA table template in `triage-security`
- `get_remote_links` guarded against non-dict responses in `jira-client`
- ADF `taskList`/`taskItem` node sanitization to prevent `INVALID_INPUT` errors in `jira-client`
- Field handling and test review feedback addressed in `jira-client`
- Feature-branch label included in workflow mode decision output in `plan-feature`
- Convention enrichment completeness check and verification pass in `plan-feature`
- Baseline comparison gate added to eval failure subtask creation in `verify-pr`
- Idempotent sibling link check documented in `triage-security` Step 4.2

## [0.11.0] - 2026-06-19

### Added

- `report-bug` skill for structured bug reporting with Jira issue creation
- `triage-bug` skill for bug lifecycle pipeline triage
- Bug Configuration scaffolding step in `setup` skill
- Bug description template scaffold
- Bug lifecycle pipeline documentation and constraints
- Eval infrastructure for `report-bug` and `triage-bug` skills

### Changed

- Improved `triage-bug` skill discoverability and navigation

### Fixed

- `triage-bug` digest comment exempted from Comment Footnote rule
- `triage-bug` eval assertion for `ai-generated-jira` label
- `report-bug` programmatic input format and composed output examples
- Bug lifecycle docs heading levels aligned with feature phases
- Corrected `report-bug` constraint source reference

## [0.10.0] - 2026-06-15

### Added

- `triage-security` skill for version-aware CVE triage with Jira sub-task creation and security matrix integration
- Security Configuration step in `setup` skill for local security-matrix scaffolding
- Security matrix template (`security-matrix.md`) for Konflux repositories
- Triage-security architectural constraints and guardrails
- Eval infrastructure for `triage-security` with discovery mode and RPM ecosystem test cases

### Changed

- `triage-security` Step 2.1 matrix loading now prefers local files with Konflux API fallback
- Applied progressive disclosure to `triage-security` SKILL.md for improved readability

### Fixed

- `verify-pr` now classifies review body suggestions alongside inline comments
- Corrected traceability index constraint references in `triage-security`
- Aligned Vulnerability issue type ID field name with project config contract in `triage-security`

## [0.9.2] - 2026-06-03

### Added

- Description digest protocol for cross-phase integrity verification in `plan-feature` and `implement-task`
- Convention applicability rules with file-type scoping for convention upgrades in `plan-feature` and `verify-pr`
- Eval-aware Test Quality integration with autonomous eval failure sub-task creation in `verify-pr`
- Description digest verification step in `implement-task`
- Documentation scope preservation check in `implement-task`
- Eval infrastructure change detection in `verify-pr` correctness check
- Failure evidence rendering in `run-evals` summary output
- Cross-phase integrity and convention applicability constraints

### Fixed

- Standardized digest computation on ADF JSON with format-tagged digests for access-method-agnostic verification
- Multiple digest comment handling disambiguation in `implement-task`
- Convention applicability format enforcement and self-verification guards in `plan-feature`
- Issue link direction for Incorporates and Depend in `plan-feature`
- Digest protocol inlined in SKILL.md to fix eval regression
- CI reporting success when no evals need to run
- HTML special character escaping in eval failure evidence output

## [0.9.1] - 2026-05-20

### Fixed

- Resolved CONVENTIONS.md lookup to use Repository Registry Path instead of hardcoded path
- Hard stop on CI check failure before commit in `implement-task`

## [0.9.0] - 2026-05-14

### Added

- Feature-branch workflow mode with automatic bookend task generation in `plan-feature`
- Target Branch support and bookend handling in `implement-task`
- Target Branch and Bookend Type sections in the task description template
- Feature-branch workflow constraints and documentation
- Fork PR eval dispatch CI workflow for cross-fork eval runs
- Commit status reporting for eval PR visibility

### Changed

- Migrated eval CI workflows to direct Workload Identity Federation
- Hardened eval dispatch against artifact poisoning and injection

### Fixed

- Resolved stale pending commit status when eval discover fails
- Fork PR resolution via `pulls.list` with pagination

### Documentation

- Excluded eval baselines from changelog scope

## [0.8.2] - 2026-04-29

### Changed

- Added skill name to eval result summary headings for clearer multi-skill output

### Added

- Eval baselines for latest skill changes

## [0.8.1] - 2026-04-29

### Changed

- Added external API claim verification to define-feature section collection
- Extracted eval coverage propagation into shared resource

### Added

- Eval coverage for external API claim verification in define-feature

## [0.8.0] - 2026-04-28

### Changed

- Rewrote `verify-pr` as a parallel sub-agent orchestrator with dedicated dispatch and finding templates
- Added intent alignment sub-agent skill file
- Added security sub-agent skill file
- Added correctness sub-agent skill file
- Added style/conventions sub-agent skill file

### Fixed

- CI: restored idempotent upsert for eval PR reviews
- CI: post eval results as PR review instead of issue comment
- Evals: stabilized assertions for stochastic behavior and sub-agent observable outputs

### Documentation

- Added verify-pr decomposition design spec
- Re-scoped verify-pr constraints for sub-agent decomposition
- Added policy mapping for autonomous skill execution with fullsend ADR references

## [0.7.2] - 2026-04-24

### Added

- Eval suite for `setup` skill
- Eval suite for `define-feature` skill
- Eval coverage for test change classification in `verify-pr`

### Changed

- Added additive-vs-reductive test change detection to verify-pr Step 12
- Added eval coverage detection to plan-feature task generation
- Added eval coverage currency check to implement-task Step 9

### Documentation

- Added test change classification constraints §1.18-§1.21

## [0.7.1] - 2026-04-23

### Added

- Eval suite for `implement-task` skill
- Eval suite for `verify-pr` skill

### Changed

- Added cross-section reference consistency check to implement-task Step 9
- Strengthened implement-task §1.6 to explicitly stop on incomplete input

### Fixed

- Eval fixture corrections: Axum framework syntax alignment, service file path, model wiring file
- CI: guard git pull --rebase against set -e abort
- CI: add pull-rebase retry loop to eval-baseline push

### Documentation

- Added framework syntax alignment convention for eval fixtures

## [0.7.0] - 2026-04-22

### Added

- `run-evals` skill for running skill evals with deterministic output layout and CI-compatible results
- `eval-pr` GitHub Actions workflow for PR-triggered eval comparisons against baselines
- `eval-baseline` GitHub Actions workflow for push-to-main baseline generation
- Plan-feature eval fixtures with cross-skill handoff contract validation assertions
- Feedback.json tracking in eval baselines for human review

### Changed

- Added convention gap task structuring guidance to verify-pr Step 5b
- Moved eval fixtures outside plugin distribution path

### Fixed

- Replaced dangerously-skip-permissions with dontAsk mode in eval workflows
- Various eval CI fixes (Vertex AI auth, plugin installation, verbose output, prompt qualification)

### Documentation

- Added skill evaluation framework design spec
- Added eval usage guide for plan-feature
- Added eval skills CI workflow design spec
- Added eval fixture annotation conventions

## [0.6.1] - 2026-04-14

### Fixed

- Fixed script execution context for jira-client.py — all examples now `cd` to plugin root before running the script, since it lives in the plugin cache, not the working directory

## [0.6.0] - 2026-04-14

### Changed

- Added test doc comment check to verify-pr Step 12
- Added REST API v3 fallback for Jira when MCP is unavailable
- Updated Jira client description format
- Added .env file support for credential management
- Refactored Jira client to accept args directly instead of using subprocess

### Fixed

- Handle code blocks with blank lines and validate JSON input in Jira client

### Documentation

- Added CONVENTIONS.md to document project coding standards

Thanks to @mrrajan for his contributions to this release!

## [0.5.11] - 2026-04-08

### Changed

- Added CONVENTIONS.md CI check verification to implement-task Step 9
- Added test documentation guidance with given-when-then structure to implement-task
- Added test quality check for repetitive test functions to verify-pr
- Added parameterized test preference guidance to implement-task
- Added untracked file check to implement-task self-verification

## [0.5.10] - 2026-04-03

### Changed

- Added example consistency check to implement-task self-verification
- Added display text vs API value comparison guidance for Figma analysis in plan-feature
- Added data component rendering scope extraction from Figma context hierarchy in plan-feature
- Added list endpoint sort order verification to implement-task cross-repo API checks

### Fixed

- Corrected inconsistent example mapping in plan-feature display text comparison

## [0.5.9] - 2026-04-03

### Changed

- Added custom sub-component visual spec extraction guidance to plan-feature

## [0.5.8] - 2026-04-02

### Changed

- Added cross-module shared entity analysis to implement-task sibling parity
- Added cross-repo API contract verification for manual REST calls

## [0.5.7] - 2026-04-01

### Changed

- Added method-vs-fact secondary test to verify-pr root-cause universality gate
- Added code quality and test assertion guidance to implement-task

Thanks to @ruromero for his contributions to this release!

## [0.5.6] - 2026-04-01

### Changed

- Added caller-site parity check to implement-task sibling parity analysis
- Updated verify-pr workflow diagram with root-cause task

## [0.5.5] - 2026-03-27

### Changed

- Extended verify-pr CI status step with failure analysis, fix sub-task creation, and root-cause investigation integration

## [0.5.4] - 2026-03-27

### Changed

- Added universality-test classification gate to verify-pr root-cause investigation, preventing skill drift from repo-specific patterns
- Added test convention analysis to implement-task Step 4, discovering sibling test patterns for use during test writing

## [0.5.3] - 2026-03-27

### Changed

- Enforced mandatory thread enumeration on every verify-pr run to prevent missed review comments
- Used structured task description template for root-cause tasks in verify-pr, with analysis posted as Jira comment
- Added convention-aware task enrichment to plan-feature Step 5

### Fixed

- Prefixed classification markers with skill name to avoid false positives from human reviewers

## [0.5.2] - 2026-03-26

### Changed

- Added convention check before classifying review feedback in verify-pr
- Reply to all review comments and use per-run GitHub comments in verify-pr

## [0.5.1] - 2026-03-26

### Changed

- Added review feedback resolution and full-chain root-cause investigation to verify-pr
- Added contract and sibling parity self-verification check to implement-task

### Documentation

- Added missing define-feature skill to README

## [0.5.0] - 2026-03-25

### Added

- `define-feature` skill for interactive Feature creation with guided template walkthrough

## [0.4.5] - 2026-03-25

### Changed

- Added data-flow trace self-verification check to implement-task

## [0.4.4] - 2026-03-25

### Changed

- Added convention conformance analysis guardrail to implement-task

### Fixed

- Used gh pr comment --edit-last for idempotent report posting in verify-pr
- Added --jq to commit traceability and CI refresh for revised reports in verify-pr

## [0.4.3] - 2026-03-24

### Changed

- Added conditional PR branch checkout to verify-pr skill
- Added systematic duplication-risk scan and Reuse Candidates section to plan-feature

### Fixed

- Replaced invalid --stat flag with gh api for diff size check in verify-pr

### Documentation

- Updated README with all four skills, complete doc index, and setup step
- Added Mermaid diagram, expanded Verify Phase, and restructured Setup in workflow docs

## [0.4.2] - 2026-03-23

### Changed

- Added documentation-impact evaluation to planning and implementation skills
- Enforced DRY principle across planning and implementation skills
- Added GitHub Issue custom field to setup skill and project configuration
- Added GitHub issue Closes reference to PR description
- Added Markdown link for Jira issue in PR description

## [0.4.1] - 2026-03-23

### Fixed

- Use inlineCard ADF node for Git Pull Request custom field

## [0.4.0] - 2026-03-20

### Added

- `verify-pr` skill for PR verification against Jira tasks

### Changed

- Added CONVENTIONS.md fill-in prompt to setup skill

### Fixed

- Added markdown footnote to verify-pr GitHub PR comment

### Documentation

- Added version bump decision guide with y-stream vs z-stream criteria

## [0.3.2] - 2026-03-20

### Changed

- Enhanced comment footer with plugin link, skill name, and version
- Added loop detection guidance to implement-task skill
- Added CONVENTIONS.md lookup to plan-feature, implement-task, and setup skills

### Documentation

- Added GitHub release creation step to releasing guide

## [0.3.1] - 2026-03-20

### Changed

- Enhanced `/setup` skill to ship a `constraints.md` template
- Enhanced `/plan-feature` with constraint-aware task generation
- Clarified PR link fallback in `/implement-task` when custom field is not configured

### Documentation

- Added workflow, tools, and conventions documentation
- Added documentation table of contents to CLAUDE.md
- Added PR description format to conventions-spec
- Added release process and changelog entries for v0.2.0 and v0.2.2

## [0.3.0] - 2025-03-20

### Added

- `/setup` skill for project configuration validation
- Project config template and reference documentation

### Changed

- Bumped version to 0.3.0

## [0.2.4] - 2025-03-19

### Added

- Self-verification step in implement-task before commit
- Verification Commands section in plan-feature task template
- Metrics definitions for AI-assisted SDLC workflow
- Architectural constraints document

## [0.2.3] - 2025-03-18

### Added

- Assign-to-me on task start in implement-task

### Fixed

- Removed hardcoded Git Pull Request custom field ID from implement-task

## [0.2.2] - 2025-03-17

### Added

- GitHub Actions workflow for plugin validation
- CLAUDE.md with version sync instructions

### Fixed

- Added version and author fields to plugin manifest
- Updated Git Pull Request custom field ID to customfield_10875
- Removed smoke-test job that requires authentication
- Fixed version reference and marketplace add command in README
- Removed invalid skills array from plugin manifest

## [0.2.1] - 2025-03-17

### Fixed

- Added missing description field to skill entries

## [0.2.0] - 2025-03-16

### Changed

- Genericized skill files to use project configuration contract references

## [0.1.0] - 2025-03-16

### Added

- Initial release of the sdlc-workflow plugin
- `plan-feature` skill — generate implementation plans and Jira tasks from a feature
- `implement-task` skill — implement Jira tasks with structured descriptions
- Plugin marketplace repository structure
- Project configuration contract documentation
- SDLC methodology documentation
- README with installation guide
