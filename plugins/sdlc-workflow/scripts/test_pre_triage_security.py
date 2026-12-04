#!/usr/bin/env python3
"""Tests for the trusted triage-security evidence transformer."""

import copy
import io
import json
import os
import shutil
import subprocess
import sys
import time
from unittest.mock import MagicMock
from urllib.error import HTTPError
from urllib.request import Request

import pytest
from jsonschema import FormatChecker, validate


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

import pre_triage_security


# jsonschema only enforces uri/date-time formats when the jsonschema[format]
# extra is installed (rfc3987 / rfc3339-validator). validate_bundle now fails
# closed without it, so format-dependent tests are skipped rather than failed on
# an environment lacking the extra; CI installs it and exercises them fully.
_HAS_FORMAT_EXTRA = all(
    fmt in FormatChecker().checkers for fmt in pre_triage_security._REQUIRED_FORMATS)
requires_format_extra = pytest.mark.skipif(
    not _HAS_FORMAT_EXTRA,
    reason="requires jsonschema[format] for uri/date-time format enforcement")


def test_parse_security_configuration_extracts_required_runner_values():
    """A complete project configuration becomes the sandbox configuration object."""
    # Given a target project's populated Security Configuration
    claude_md = """# Project Configuration

## Jira Configuration

- Project key: TC

## Security Configuration

### Product Lifecycle

- Product pages URL: https://example.com/lifecycle
- Jira version prefix: PRODUCT
- Vulnerability issue type ID: 10016
- Component label pattern: pscomponent:
- ProdSec Jira account ID: account-1

### Version Streams

| Stream | Konflux Release Repo | Local Path | Security Matrix Path |
|---|---|---|---|
| 1.0.x | release-repo | /repos/release | docs/matrix.md |

### Source Repositories

| Repository | URL | Deployment Context |
|---|---|---|
| component | https://github.com/org/component | customer-shipped |
"""

    # When the runner parses the configuration before fetching evidence
    configuration = pre_triage_security.parse_security_configuration(claude_md)

    # Then all schema-required values and optional security settings are retained
    assert configuration == {
        "project_key": "TC",
        "jira_version_prefix": "PRODUCT",
        "vulnerability_issue_type_id": "10016",
        "component_label_pattern": "pscomponent:",
        "prodsec_account_id": "account-1",
        "version_streams": [{
            "name": "1.0.x",
            "matrix_path": "docs/matrix.md",
            "release_repository": "release-repo",
        }],
        "source_repositories": [{
            "name": "component",
            "url": "https://github.com/org/component",
            "deployment_context": "customer-shipped",
        }],
    }


def test_collect_bundle_escapes_configured_values_in_jql_literals(tmp_path, monkeypatch):
    """JQL searches preserve quote and backslash-containing configured values."""
    # Given configured project and CVE values containing JQL metacharacters
    project_key = 'TC"\\OPS'
    cve_id = 'CVE-2026-"\\12345'
    issue = {
        "key": "TC-42",
        "fields": {
            "summary": "security issue",
            "labels": [],
            "comment": {"comments": []},
            "issuelinks": [],
            "customfield_12345": "component",
        },
    }
    configuration = {
        "project_key": project_key,
        "vulnerability_issue_type_id": "10016",
        "upstream_affected_component_field": "customfield_12345",
    }
    searched_jql = []
    (tmp_path / "CLAUDE.md").write_text("# Project Configuration\n")

    def jira_client(command, *arguments):
        """Return minimal runner evidence while retaining each JQL search."""
        if command == "verify_identity":
            return {"accountId": "runner-account"}
        if command == "get_issue":
            return issue
        if command == "get_remote_links":
            return []
        if command in ("get_versions", "get_transitions"):
            return []
        if command == "search_jql":
            searched_jql.append(arguments[arguments.index("--jql") + 1])
            return {"issues": []}
        raise AssertionError("unexpected Jira command: {}".format(command))

    monkeypatch.setattr(
        pre_triage_security,
        "_runner_configuration",
        lambda _content, _root: (configuration, "https://example.com/lifecycle", [], {}),
    )
    monkeypatch.setattr(pre_triage_security, "_jira_client", jira_client)
    monkeypatch.setattr(pre_triage_security, "extract_cve_id", lambda _issue: cve_id)
    monkeypatch.setattr(pre_triage_security, "_fetch_url", lambda _url, **_kwargs: {})
    monkeypatch.setattr(pre_triage_security, "build_bundle", lambda **bundle: bundle)

    # When the trusted runner builds its JQL searches
    pre_triage_security.collect_bundle("TC-42", tmp_path)

    # Then every quoted configured value is escaped before interpolation
    escaped_project_key = 'TC\\"\\\\OPS'
    escaped_cve_id = 'CVE-2026-\\"\\\\12345'
    assert searched_jql == [
        'project = "{}" AND labels = "{}" AND issuetype = 10016 AND key != "TC-42"'.format(
            escaped_project_key, escaped_cve_id),
        'project = "{}" AND issuetype = 10016 AND cf[12345] ~ "component" AND key != "TC-42"'.format(
            escaped_project_key),
        'project = "{}" AND issuetype = Task AND labels = "security-preemptive" '
        'AND labels = "{}" ORDER BY created DESC'.format(escaped_project_key, escaped_cve_id),
    ]


def _issue(key, issue_type, labels=None, links=None, summary="issue"):
    """Build a minimal Jira issue fixture for bundle-related tests."""
    return {
        "key": key,
        "fields": {
            "summary": summary,
            "status": {"name": "New"},
            "issuetype": {"name": issue_type},
            "labels": labels or [],
            "issuelinks": links or [],
        },
    }


def _depend_link(issue_key, linked_key):
    """Build a Depend link as Jira returns it from either end."""
    return {
        "type": {"name": "Depend"},
        "inwardIssue": {"key": issue_key},
        "outwardIssue": {"key": linked_key},
    }


def test_collect_bundle_surfaces_sibling_remediation_tasks(tmp_path, monkeypatch):
    """A sibling Vulnerability's Depend-linked remediation Task becomes a trusted target."""
    # Given a triaged issue with no links and a sibling whose Depend links mix
    # qualifying remediation Tasks with unrelated, non-Depend, and foreign links
    issue = _issue("TC-41", "Vulnerability")
    sibling_links = [
        _depend_link("TC-43", "TC-44"),
        _depend_link("TC-43", "TC-45"),
        _depend_link("TC-43", "OTHER-1"),
        {"type": {"name": "Related"}, "inwardIssue": {"key": "TC-43"}, "outwardIssue": {"key": "TC-46"}},
        {"outwardIssue": {"key": "TC-49"}},
    ]
    issues = {
        "TC-41": issue,
        "TC-43": _issue("TC-43", "Vulnerability", labels=["CVE-2026-12345"], links=sibling_links),
        "TC-44": _issue("TC-44", "Task", labels=["ai-generated-jira"],
                        links=[_depend_link("TC-44", "TC-47")], summary="Fix CVE in component"),
        "TC-45": _issue("TC-45", "Task", summary="Unrelated linked task"),
        "TC-46": _issue("TC-46", "Task", labels=["ai-generated-jira"]),
    }
    configuration = {"project_key": "TC", "vulnerability_issue_type_id": "10016"}
    (tmp_path / "CLAUDE.md").write_text("# Project Configuration\n")
    fetched_keys = []

    def jira_client(command, *arguments):
        """Serve the sibling search and record every fetched issue key."""
        if command == "verify_identity":
            return {"accountId": "runner-account"}
        if command == "get_issue":
            fetched_keys.append(arguments[0])
            return issues[arguments[0]]
        if command in ("get_remote_links", "get_versions", "get_transitions"):
            return []
        if command == "search_jql":
            jql = arguments[arguments.index("--jql") + 1]
            return {"issues": [issues["TC-43"]] if "issuetype = 10016" in jql else []}
        raise AssertionError("unexpected Jira command: {}".format(command))

    monkeypatch.setattr(
        pre_triage_security, "_runner_configuration",
        lambda _content, _root: (configuration, "https://example.com/lifecycle", [], {}))
    monkeypatch.setattr(pre_triage_security, "_jira_client", jira_client)
    monkeypatch.setattr(pre_triage_security, "extract_cve_id", lambda _issue: "CVE-2026-12345")
    monkeypatch.setattr(pre_triage_security, "_fetch_url", lambda _url, **_kwargs: {})
    monkeypatch.setattr(pre_triage_security, "build_bundle", lambda **bundle: bundle)

    # When the trusted runner collects the bundle one Depend hop out of the sibling
    bundle = pre_triage_security.collect_bundle("TC-41", tmp_path)

    # Then only the labelled remediation Task is surfaced, in both trusted lists
    related_keys = [item["key"] for item in bundle["jira_metadata"]["related_issues"]]
    remediation_keys = [item["key"] for item in bundle["idempotency"]["existing_remediation"]]
    assert related_keys == ["TC-43", "TC-44"]
    assert remediation_keys == ["TC-43", "TC-44"]
    # And discovery follows exactly one hop, skipping foreign, non-Depend, and
    # second-hop keys before any fetch
    assert fetched_keys == ["TC-41", "TC-44", "TC-45"]
    assert "OTHER-1" not in fetched_keys
    assert "TC-46" not in fetched_keys
    assert "TC-47" not in fetched_keys


@pytest.mark.parametrize("related,expected_keys", [
    ([{"key": "TC-43", "issue_type": "Vulnerability",
       "links": [_depend_link("TC-43", "TC-44")]}], ["TC-44"]),
    ([{"key": "TC-43", "issue_type": "Vulnerability",
       "links": [{"type": {"name": "Related"},
                  "inwardIssue": {"key": "TC-43"}, "outwardIssue": {"key": "TC-44"}}]}], []),
    ([{"key": "TC-43", "issue_type": "Vulnerability",
       "links": [{"outwardIssue": {"key": "TC-44"}}]}], []),
    ([{"key": "TC-43", "issue_type": "Vulnerability",
       "links": [_depend_link("TC-43", "OTHER-1")]}], []),
    ([{"key": "TC-43", "issue_type": "Vulnerability",
       "links": [_depend_link("TC-43", "TC-44")]},
      {"key": "TC-44", "issue_type": "Task", "links": []}], []),
    ([{"key": "TC-43", "issue_type": "Task",
       "links": [_depend_link("TC-43", "TC-44")]}], []),
], ids=["one-hop", "non-depend", "no-link-type", "foreign-project",
        "already-related", "non-vulnerability"])
def test_linked_remediation_tasks_skips_non_qualifying_hops(related, expected_keys):
    """Only one Depend hop from a related Vulnerability can add a new target."""
    # Given a fetched candidate Task whose own links point at a second hop
    candidate = _issue("TC-44", "Task", labels=["ai-generated-jira"],
                       links=[_depend_link("TC-44", "TC-47")])
    fetched = {"TC-44": candidate}

    # When the helper walks the related snapshots
    discovered = pre_triage_security._linked_remediation_tasks(
        copy.deepcopy(related), {"project_key": "TC"}, fetched)

    # Then it returns only the qualifying key and never follows a second hop
    assert [item["key"] for item in discovered] == expected_keys
    assert "TC-47" not in fetched


@pytest.mark.parametrize("returned_key", ["TC-77", "OTHER-9"],
                         ids=["moved-in-project", "moved-foreign-project"])
def test_linked_remediation_tasks_rejects_mismatched_identity(returned_key):
    """A fetched issue is trusted only when its key matches the requested key."""
    # Given a linked key whose get_issue result reports a different identity
    related = [{"key": "TC-43", "issue_type": "Vulnerability",
                "links": [_depend_link("TC-43", "TC-44")]}]
    fetched = {"TC-44": _issue(returned_key, "Task", labels=["ai-generated-jira"])}

    # When the helper validates the returned identity
    discovered = pre_triage_security._linked_remediation_tasks(
        copy.deepcopy(related), {"project_key": "TC"}, fetched)

    # Then nothing is surfaced and collection does not raise
    assert discovered == []


def test_linked_remediation_tasks_skips_an_unfetchable_link(monkeypatch):
    """One stale link cannot abort collection; other qualifying Tasks still surface."""
    # Given two linked keys where one get_issue call fails
    related = [{"key": "TC-43", "issue_type": "Vulnerability",
                "links": [_depend_link("TC-43", "TC-44"), _depend_link("TC-43", "TC-45")]}]
    fetched = {}

    def jira_client(command, *arguments):
        """Return one qualifying Task and fail the other fetch."""
        assert command == "get_issue"
        key = arguments[0]
        if key == "TC-45":
            raise subprocess.CalledProcessError(1, ["jira-client.py", command, key])
        return _issue(key, "Task", labels=["ai-generated-jira"])

    monkeypatch.setattr(pre_triage_security, "_jira_client", jira_client)

    # When the helper walks both links
    discovered = pre_triage_security._linked_remediation_tasks(
        copy.deepcopy(related), {"project_key": "TC"}, fetched)

    # Then the fetched key is surfaced, the failing key is skipped, and the cache
    # never records a failed fetch
    assert [item["key"] for item in discovered] == ["TC-44"]
    assert "TC-45" not in fetched


def test_pre_triage_script_rejects_missing_poller_work_item_url():
    """The runner fails before collection when the poller supplied no work item."""
    # Given runner credentials but no work item dispatched by the poller
    script = os.path.join(SCRIPT_DIR, "pre-triage-security.sh")
    environment = {
        "PATH": os.environ["PATH"],
        "JIRA_SERVER_URL": "https://jira.example.com",
        "JIRA_API_TOKEN": "token",
    }

    # When the trusted pre-script starts
    result = subprocess.run(["bash", script], env=environment, capture_output=True, text=True)

    # Then it rejects the missing poller contract before creating a bundle
    assert result.returncode != 0
    assert "FULLSEND_WORK_ITEM_URL" in result.stderr


def test_pre_triage_script_rejects_missing_runner_credentials():
    """The runner fails before collection when its Jira credential is absent."""
    # Given a poller work item but no Jira API token on the trusted runner
    script = os.path.join(SCRIPT_DIR, "pre-triage-security.sh")
    environment = {
        "PATH": os.environ["PATH"],
        "FULLSEND_WORK_ITEM_URL": "https://jira.example.com/browse/TC-42",
        "JIRA_SERVER_URL": "https://jira.example.com",
    }

    # When the trusted pre-script starts
    result = subprocess.run(["bash", script], env=environment, capture_output=True, text=True)

    # Then no collection runs without the credential required by jira-client.py
    assert result.returncode != 0
    assert "JIRA_API_TOKEN" in result.stderr


def _run_dir_guard_environment(tmp_path, run_directory):
    """Build a pre-script environment with a stub collector for FULLSEND_RUN_DIR guard tests."""
    project_root = tmp_path / "project"
    project_root.mkdir()
    (project_root / "CLAUDE.md").write_text("# Project Configuration\n")
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    collector = fake_bin / "python3"
    collector.write_text("#!/usr/bin/env bash\nprintf '{\"issue\":\"%s\"}\\n' \"$3\"\n")
    collector.chmod(0o755)
    return {
        "PATH": "{}{}{}".format(fake_bin, os.pathsep, os.environ["PATH"]),
        "FULLSEND_WORK_ITEM_URL": "https://jira.example.com/browse/TC-42",
        "FULLSEND_PROJECT_ROOT": str(project_root),
        "FULLSEND_RUN_DIR": str(run_directory),
        "JIRA_SERVER_URL": "https://jira.example.com",
        "JIRA_API_TOKEN": "token",
    }


def test_pre_triage_script_rejects_a_relative_fullsend_run_dir(tmp_path):
    """A relative FULLSEND_RUN_DIR is rejected before any bundle or pre/ directory is created."""
    # Given a relative FULLSEND_RUN_DIR resolved from the pre-script's working directory
    script = os.path.join(SCRIPT_DIR, "pre-triage-security.sh")
    environment = _run_dir_guard_environment(tmp_path, "relative-run")

    # When the trusted pre-script starts
    result = subprocess.run(["bash", script], cwd=tmp_path, env=environment, capture_output=True, text=True)

    # Then it fails loudly, naming the value, without writing anything
    assert result.returncode != 0
    assert "FULLSEND_RUN_DIR must be an absolute path, got: relative-run" in result.stderr
    assert not (tmp_path / "relative-run").exists()


def test_pre_triage_script_accepts_an_absolute_fullsend_run_dir(tmp_path):
    """An absolute FULLSEND_RUN_DIR passes the guard and receives the bundle."""
    # Given an absolute FULLSEND_RUN_DIR outside the pre-script's working directory
    script = os.path.join(SCRIPT_DIR, "pre-triage-security.sh")
    run_directory = tmp_path / "run"
    environment = _run_dir_guard_environment(tmp_path, run_directory)
    working_directory = tmp_path / "elsewhere"
    working_directory.mkdir()

    # When the trusted pre-script runs
    result = subprocess.run(["bash", script], cwd=working_directory, env=environment, capture_output=True, text=True)

    # Then the bundle lands under the absolute run directory
    assert result.returncode == 0, result.stderr
    bundle = run_directory / "pre" / "triage-security-input.json"
    assert json.loads(bundle.read_text()) == {"issue": "TC-42"}


def test_pre_triage_script_isolates_bundles_per_fullsend_run(tmp_path, request):
    """Separate Fullsend runs publish isolated bundles through their own handoff paths."""
    # Given a harmless collector and two poller-dispatched issues on one runner
    script = os.path.join(SCRIPT_DIR, "pre-triage-security.sh")
    project_root = tmp_path / "project"
    project_root.mkdir()
    (project_root / "CLAUDE.md").write_text("# Project Configuration\n")
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    collector = fake_bin / "python3"
    collector.write_text(
        "#!/usr/bin/env bash\n"
        "touch \"${COLLECTOR_READY_DIR}/$3\"\n"
        "while [[ ! -f \"${COLLECTOR_RELEASE}\" ]]; do sleep 0.01; done\n"
        "printf '{\"issue\":\"%s\"}\\n' \"$3\"\n"
    )
    collector.chmod(0o755)
    shared_output = tmp_path / "shared"
    ready_directory = tmp_path / "ready"
    ready_directory.mkdir()
    release_file = tmp_path / "release"
    processes = []

    def release_collectors():
        release_file.touch()
        for process in processes:
            if process.poll() is None:
                process.terminate()
                process.communicate(timeout=5)

    request.addfinalizer(release_collectors)

    def environment_for(issue_key, run_directory):
        return {
            "PATH": "{}{}{}".format(fake_bin, os.pathsep, os.environ["PATH"]),
            "FULLSEND_WORK_ITEM_URL": "https://jira.example.com/browse/{}".format(issue_key),
            "FULLSEND_PROJECT_ROOT": str(project_root),
            "FULLSEND_RUN_DIR": str(run_directory),
            "PRE_DIR": str(shared_output),
            "COLLECTOR_READY_DIR": str(ready_directory),
            "COLLECTOR_RELEASE": str(release_file),
            "JIRA_SERVER_URL": "https://jira.example.com",
                "JIRA_API_TOKEN": "token",
        }

    first_run = tmp_path / "run-one"
    second_run = tmp_path / "run-two"

    # When two runs collect their dispatched issues concurrently
    first_process = subprocess.Popen(
        ["bash", script], env=environment_for("TC-42", first_run), stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True,
    )
    processes.append(first_process)
    second_process = subprocess.Popen(
        ["bash", script], env=environment_for("TC-43", second_run), stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True,
    )
    processes.append(second_process)
    first_output = first_run / "pre" / "triage-security-input.json"
    second_output = second_run / "pre" / "triage-security-input.json"
    deadline = time.monotonic() + 5
    while len(list(ready_directory.iterdir())) < 2 and time.monotonic() < deadline:
        time.sleep(0.01)

    # Then neither blocked collector can expose a partial final bundle
    assert len(list(ready_directory.iterdir())) == 2
    assert not first_output.exists()
    assert not second_output.exists()
    release_file.touch()
    first_stdout, first_stderr = first_process.communicate(timeout=5)
    second_stdout, second_stderr = second_process.communicate(timeout=5)

    # And both bundles are separately and atomically published for their run
    assert first_process.returncode == 0, first_stderr
    assert second_process.returncode == 0, second_stderr
    assert first_output.read_text() == '{"issue":"TC-42"}\n'
    assert second_output.read_text() == '{"issue":"TC-43"}\n'
    assert sorted(path.name for path in first_output.parent.iterdir()) == ["triage-security-input.json"]
    assert sorted(path.name for path in second_output.parent.iterdir()) == ["triage-security-input.json"]
    assert not shared_output.exists()
    with open(os.path.join(SCRIPT_DIR, "..", "..", "..", "harness", "triage-security.yaml")) as harness_file:
        assert "src: ${FULLSEND_RUN_DIR}/pre/triage-security-input.json" in harness_file.read()


def test_normalize_issue_rejects_missing_reporter_metadata():
    """A Jira response without reporter evidence cannot enter the sandbox bundle."""
    # Given a malformed Jira issue response without its required reporter
    issue = {"key": "TC-42", "fields": {
        "summary": "CVE-2026-12345", "description": {}, "status": {"name": "New"},
        "labels": [], "versions": [], "comment": {"comments": []},
    }}

    # When the runner normalizes the issue for the schema
    # Then it fails loudly rather than emit incomplete audit evidence
    with pytest.raises(pre_triage_security.EvidenceError, match="reporter"):
        pre_triage_security.normalize_issue(issue)


def _issue_with_security(security):
    """Build a complete Jira issue response with an optional security level."""
    issue = {"key": "TC-42", "fields": {
        "summary": "CVE-2026-12345",
        "description": {"type": "doc", "version": 1, "content": []},
        "status": {"name": "New"},
        "labels": [],
        "versions": [],
        "comment": {"comments": []},
        "reporter": {"accountId": "acc-1", "displayName": "Runner"},
    }}
    if security is not None:
        issue["fields"]["security"] = security
    return issue


def test_normalize_issue_surfaces_the_parent_security_level():
    """A protected Vulnerability keeps its security level in the trusted bundle."""
    # Given a Jira issue at level 10034 with Jira's extra level metadata
    issue = _issue_with_security({
        "id": "10034", "name": "Red Hat Employee",
        "description": "Red Hat Employee and Contractors only",
        "self": "https://jira.example/rest/api/3/securitylevel/10034",
    })

    # When the runner normalizes the issue for the sandbox
    normalized = pre_triage_security.normalize_issue(issue)

    # Then only the stable level id and name are exposed for created issues to inherit
    assert normalized["security"] == {"id": "10034", "name": "Red Hat Employee"}


def test_normalize_issue_tolerates_an_absent_security_level():
    """An unprotected issue stays representable so creation can proceed without a level."""
    # Given a Jira issue with no security field
    issue = _issue_with_security(None)

    # When the runner normalizes the issue
    normalized = pre_triage_security.normalize_issue(issue)

    # Then security is explicitly null rather than missing evidence
    assert normalized["security"] is None


@pytest.mark.parametrize("security", [{"name": "Red Hat Employee"}, {"id": " "}, "10034"])
def test_normalize_issue_rejects_a_malformed_security_level(security):
    """A level without a usable id fails loudly instead of silently dropping protection."""
    # Given a Jira security field that cannot identify a level
    issue = _issue_with_security(security)

    # When the runner normalizes the issue
    # Then it fails rather than emit an unprotectable bundle
    with pytest.raises(pre_triage_security.EvidenceError, match="security"):
        pre_triage_security.normalize_issue(issue)


def test_normalize_remote_links_accepts_an_empty_list():
    """An issue with no Jira remote links normalizes to an empty evidence list.

    Jira returns [] for /rest/api/3/issue/<key>/remotelink on any issue without
    remote links (for example TC-7638); that is a normal state, not missing
    evidence, so triage proceeds with remote_links: [].
    """
    # Given the Jira remote-link endpoint returned no links
    # When the runner normalizes the evidence
    # Then the empty list is kept rather than treated as missing evidence
    assert pre_triage_security.normalize_remote_links([]) == []


@pytest.mark.parametrize("remote_links", [None, {}, "links"])
def test_normalize_remote_links_rejects_non_list_evidence(remote_links):
    """A prefetch result that is not a list of links is still rejected."""
    # Given a remote-link prefetch result that is not a list
    # When the runner normalizes the evidence
    # Then it fails closed rather than silently continue
    with pytest.raises(pre_triage_security.EvidenceError, match="remote_links"):
        pre_triage_security.normalize_remote_links(remote_links)


@pytest.mark.parametrize(
    "link",
    [
        {},
        {"object": {"title": "Fix"}},
        {"object": {"url": "https://github.com/org/component/pull/1"}},
        {"object": {"url": "", "title": "Fix"}},
    ],
)
def test_normalize_remote_links_rejects_malformed_entries(link):
    """A remote link without a usable object.url and object.title is rejected."""
    # Given a remote-link entry missing a required object field
    # When the runner normalizes the evidence
    # Then it fails with an error naming the offending entry
    with pytest.raises(pre_triage_security.EvidenceError, match=r"remote_links\[0\]"):
        pre_triage_security.normalize_remote_links([link])


def test_remote_link_evidence_accepts_an_empty_array(monkeypatch):
    """A real [] remotelink response is valid evidence for an issue with no links."""
    # Given the strict prefetch returns the endpoint's real empty array
    monkeypatch.setattr(
        pre_triage_security, "_jira_client",
        lambda command, *arguments: [] if command == "get_remote_links" else pytest.fail(command))

    # When the runner fetches remote-link evidence
    # Then the empty array is accepted unchanged
    assert pre_triage_security._remote_link_evidence("TC-7638") == []


@pytest.mark.parametrize("response", [None, {}, "", {"remoteLinks": []}])
def test_remote_link_evidence_rejects_non_array_responses(monkeypatch, response):
    """A falsey or non-list prefetch response fails closed before triage runs."""
    # Given the strict prefetch returns something other than a JSON array
    monkeypatch.setattr(pre_triage_security, "_jira_client", lambda *_args: response)

    # When the runner fetches remote-link evidence
    # Then the malformed response raises instead of becoming an empty list
    with pytest.raises(pre_triage_security.EvidenceError, match="remote_links"):
        pre_triage_security._remote_link_evidence("TC-7638")


def test_matrix_validation_rejects_non_retag_without_pinned_commit():
    """A released matrix row without a pinned source commit is rejected."""
    # Given a non-retag release row with no source commit evidence
    matrix = {"streams": [{
        "name": "1.0.x", "matrix_source": "matrix", "rows": [{
            "version": "1.0.0", "source_commits": {}, "retag_of": None,
        }],
    }]}

    # When the runner validates the matrix before reading source repositories
    # Then it fails instead of asking the sandbox to infer a ref
    with pytest.raises(pre_triage_security.EvidenceError, match="no source commits"):
        pre_triage_security._validate_matrix(matrix)


def test_source_evidence_accepts_rpm_system_package_reads():
    """RPM lock-file evidence is retained for system-package CVE analysis."""
    # Given read-only git-show evidence for a released and development RPM lock file
    evidence = {"lock_files": [{
        "repository": "component", "ref": "abc1234", "path": "rpms.lock.yaml",
        "command": "git show abc1234:rpms.lock.yaml", "content": "openssl: 3.0.7",
    }], "development_streams": [{
        "repository": "component", "ref": "main", "path": "rpms.lock.yaml",
        "command": "git show main:rpms.lock.yaml", "content": "openssl: 3.0.8",
    }]}

    # When the runner validates the system-package evidence
    result = pre_triage_security._validate_source_evidence(evidence)

    # Then it preserves the RPM reads for the sandbox rather than assuming Cargo or npm
    assert result["lock_files"][0]["path"] == "rpms.lock.yaml"
    assert result["development_streams"][0]["content"] == "openssl: 3.0.8"


def test_action_markers_collect_prior_trusted_runner_actions():
    """Existing triage action markers are preserved for idempotency decisions."""
    # Given comment history containing a prior trusted-runner action marker
    issue = {"fields": {"comment": {"comments": [{"body": {
        "type": "doc", "content": [{"type": "text", "text": "triage-security:created-remediation"}],
    }}]}}}

    # When idempotency evidence is extracted
    # Then the sandbox receives the prior action marker exactly once
    assert pre_triage_security._action_markers(issue) == ["triage-security:created-remediation"]


def test_parse_security_matrix_preserves_rows_retags_and_ecosystem_commands():
    """Matrix parsing normalizes source refs and accepts empty branch cells."""
    # Given a configured stream matrix with populated and empty upstream branches
    matrix_markdown = """## Supportability Matrix

| PRODUCT Version | Build | component | Notes |
|---|---|---|---|
| 1.0.0 | build-1 | `abc1234` (retag) | |
| 1.0.1 | build-2 | `abc1234` | retag of 1.0.0 |

## Ecosystem Mappings

| Ecosystem | Repository | Lock File | Check Command | Upstream Branch |
|---|---|---|---|---|
| Cargo | component | `Cargo.lock` | grep library | `release/0.6.z` (pending re-point to 0.7.z) |
| RPM | component | `rpms.lock.yaml` | grep library | main |
| Go | component | go.sum | grep library | |
"""

    # When parsing the matrix on the trusted runner
    matrix, mappings = pre_triage_security.parse_security_matrix(
        stream_name="1.0.x", matrix_path="docs/matrix.md", content=matrix_markdown)

    # Then the sandbox receives both product rows and all configured read commands
    assert matrix == {
        "name": "1.0.x",
        "matrix_source": matrix_markdown,
        "rows": [
            {"version": "1.0.0", "source_commits": {"component": "abc1234"}, "retag_of": None},
            {"version": "1.0.1", "source_commits": {"component": "abc1234"}, "retag_of": "1.0.0"},
        ],
    }
    assert mappings == [
        {"ecosystem": "Cargo", "repository": "component", "lock_file": "Cargo.lock", "check_command": "grep library", "upstream_branch": "release/0.6.z"},
        {"ecosystem": "RPM", "repository": "component", "lock_file": "rpms.lock.yaml", "check_command": "grep library", "upstream_branch": "main"},
        {"ecosystem": "Go", "repository": "component", "lock_file": "go.sum", "check_command": "grep library", "upstream_branch": ""},
    ]


@pytest.mark.parametrize("cell, expected", [
    ("`release/0.6.z` (pending re-point to 0.7.z)", "release/0.6.z"),
    ("release/0.5.z", "release/0.5.z"),
    ("`main` — current stable branch", "main"),
    ("(pending re-point) release/0.6.z", "release/0.6.z"),
    ("N/A - see release/0.6.z", "release/0.6.z"),
])
def test_ref_token_extracts_branch_from_annotated_matrix_cells(cell, expected):
    """A matrix branch cell yields its ref token despite surrounding prose."""
    assert pre_triage_security._ref_token(cell) == expected


@pytest.mark.parametrize("cell", ["", None, "   ", "``"])
def test_ref_token_returns_empty_for_blank_cells(cell):
    """A blank upstream-branch cell normalizes to an empty ref."""
    assert pre_triage_security._ref_token(cell) == ""


def _complete_bundle():
    """Build complete source-dependency evidence for bundle validation tests."""
    # Given a CVE issue and all evidence gathered by the trusted runner
    issue = {
        "key": "TC-42",
        "fields": {
            "summary": "CVE-2026-12345 component: library issue",
            "description": {"type": "doc", "content": []},
            "status": {"name": "New"},
            "labels": ["CVE-2026-12345", "pscomponent:org/component"],
            "versions": [{"id": "1", "name": "1.0", "released": False, "self": "https://jira.example.com/version/1"}],
            "reporter": {"accountId": "reporter-1", "displayName": "Reporter"},
            "comment": {"comments": []},
            "issuelinks": [],
        },
    }
    configuration = {
        "project_key": "TC",
        "jira_version_prefix": "PRODUCT",
        "vulnerability_issue_type_id": "10016",
        "component_label_pattern": "pscomponent:",
        "version_streams": [{
            "name": "1.0.x",
            "matrix_path": "security-matrix.md",
            "release_repository": "release-repo",
        }],
        "source_repositories": [{
            "name": "component",
            "url": "https://github.com/org/component",
            "deployment_context": "upstream",
        }],
    }
    external_evidence = {
        name: {
            "source_url": url,
            "retrieved_at": "2026-09-21T12:00:00Z",
            "status": 200,
            "body": {"id": "CVE-2026-12345"},
        }
        for name, url in {
            "mitre": "https://cveawg.mitre.org/api/cve/CVE-2026-12345",
            "osv": "https://api.osv.dev/v1/vulns/CVE-2026-12345",
            "lifecycle": "https://example.com/lifecycle",
        }.items()
    }
    matrix = {"streams": [{
        "name": "1.0.x",
        "matrix_source": "security-matrix.md",
        "rows": [{"version": "1.0", "source_commits": {"component": "abc1234"}, "retag_of": None}],
    }]}
    source_evidence = {
        "lock_files": [{
            "repository": "component",
            "ref": "abc1234",
            "path": "Cargo.lock",
            "command": "git show abc1234:Cargo.lock",
            "content": 'name = "library"\\nversion = "1.2.3"',
        }],
        "development_streams": [{
            "repository": "component",
            "ref": "main",
            "path": "Cargo.lock",
            "command": "git show main:Cargo.lock",
            "content": 'name = "library"\\nversion = "1.2.3"',
        }],
    }

    # When transforming the runner evidence for the sandbox
    bundle = pre_triage_security.build_bundle(
        issue=issue,
        remote_links=[{"object": {"url": "https://github.com/org/component/pull/1", "title": "Fix"}}],
        configuration=configuration,
        external_evidence=external_evidence,
        matrix=matrix,
        source_evidence=source_evidence,
        jira_metadata={"versions": [], "sibling_searches": [], "related_issues": []},
        idempotency={"action_markers": [], "existing_remediation": []},
        mutation_authorized=False,
    )

    # Then the exact sandbox contract accepts the resulting bundle
    with open(os.path.join(SCRIPT_DIR, "triage-security-input.schema.json")) as schema_file:
        schema = json.load(schema_file)
    validate(instance=bundle, schema=schema)
    assert bundle["issue"]["key"] == "TC-42"
    assert bundle["issue"]["versions"] == [{"id": "1", "name": "1.0", "released": False}]
    assert bundle["remote_links"] == [{"url": "https://github.com/org/component/pull/1", "title": "Fix"}]
    return bundle


@requires_format_extra
def test_build_bundle_accepts_complete_source_dependency_evidence():
    """Complete source-dependency evidence produces schema-valid sandbox input."""
    assert _complete_bundle()["issue"]["key"] == "TC-42"


@requires_format_extra
def test_validate_bundle_accepts_an_empty_remote_links_list():
    """A bundle whose issue has no Jira remote links passes the input contract."""
    # Given an otherwise complete bundle with no remote-link evidence
    bundle = _complete_bundle()
    bundle["remote_links"] = []

    # When the bundle is schema-validated before the sandbox runs
    # Then the empty evidence list is accepted
    pre_triage_security.validate_bundle(bundle)

    # And the bundle still carries the empty list unchanged
    assert bundle["remote_links"] == []


@requires_format_extra
def test_validate_bundle_rejects_malformed_uri():
    """A malformed remote-link URL cannot enter the sandbox bundle."""
    # Given an otherwise valid bundle with an invalid URI-format field
    bundle = _complete_bundle()
    bundle["remote_links"][0]["url"] = "not a URL"

    # When the bundle is schema-validated before the sandbox runs
    # Then format validation rejects the malformed URL
    with pytest.raises(pre_triage_security.EvidenceError, match="triage-security input validation failed"):
        pre_triage_security.validate_bundle(bundle)


@requires_format_extra
def test_validate_bundle_rejects_malformed_retrieval_timestamp():
    """A malformed evidence retrieval timestamp cannot enter the sandbox bundle."""
    # Given an otherwise valid bundle with an invalid date-time-format field
    bundle = _complete_bundle()
    bundle["external_evidence"]["mitre"]["retrieved_at"] = "not-a-timestamp"

    # When the bundle is schema-validated before the sandbox runs
    # Then format validation rejects the malformed timestamp
    with pytest.raises(pre_triage_security.EvidenceError, match="triage-security input validation failed"):
        pre_triage_security.validate_bundle(bundle)


def test_validate_bundle_fails_closed_without_format_extra(monkeypatch):
    """A runner missing jsonschema[format] aborts instead of skipping format checks."""
    # Given a FormatChecker with no uri/date-time checkers (jsonschema[format] absent)
    class _NoFormatChecker:
        checkers = {"regex": None}

    monkeypatch.setattr(pre_triage_security, "FormatChecker", _NoFormatChecker)

    # When a bundle is validated on that misprovisioned runner
    # Then it fails closed, naming the missing extra, rather than validating silently
    with pytest.raises(pre_triage_security.EvidenceError, match=r"jsonschema\[format\]"):
        pre_triage_security.validate_bundle({"any": "bundle"})


@requires_format_extra
def test_validate_bundle_uses_the_schema_fetched_with_the_script(tmp_path):
    """Validation works from a scripts/-only copy, the layout Fullsend caches for a URL-pinned pre_script."""
    # Given only the scripts/ directory, as Fullsend fetches it, and a complete bundle
    cached_scripts = tmp_path / "cache" / "scripts"
    shutil.copytree(SCRIPT_DIR, cached_scripts, ignore=shutil.ignore_patterns("__pycache__"))
    bundle_path = tmp_path / "bundle.json"
    bundle_path.write_text(json.dumps(_complete_bundle()))

    # When the cached copy validates the bundle
    result = subprocess.run(
        [sys.executable, "-c",
         "import json, sys; import pre_triage_security as p; "
         "p.validate_bundle(json.load(open(sys.argv[1]))); print(p._SCHEMA_PATH)",
         str(bundle_path)],
        cwd=cached_scripts, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True, text=True,
    )

    # Then it validates against the schema inside that same directory
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == str(cached_scripts / "triage-security-input.schema.json")


def _http_error_opener(status, body=b'{"message": "gone"}'):
    """Return a urlopen replacement that raises an HTTPError with the given status."""
    def opener(url, timeout=30):
        raise HTTPError(url, status, "error", {}, io.BytesIO(body))
    return opener


def test_fetch_url_records_missing_external_evidence(monkeypatch):
    """A 404 from an incomplete evidence source is recorded, not fatal, when allowed."""
    # Given an OSV/MITRE source that does not track this CVE (a routine 404)
    monkeypatch.setattr(pre_triage_security, "urlopen", _http_error_opener(404))

    # When the runner fetches it as tolerable-missing evidence
    evidence = pre_triage_security._fetch_url(
        "https://api.osv.dev/v1/vulns/CVE-2026-12345", allow_missing=True)

    # Then the 404 is preserved as evidence rather than aborting the whole bundle
    assert evidence["status"] == 404
    assert evidence["body"] == {"message": "gone"}

    # And a 404 on required (non-missing-tolerant) evidence still fails loudly
    with pytest.raises(pre_triage_security.EvidenceError, match="HTTP 404"):
        pre_triage_security._fetch_url("https://api.osv.dev/v1/vulns/CVE-2026-12345")

    # And any non-404 failure stays fatal even when misses are tolerated
    monkeypatch.setattr(pre_triage_security, "urlopen", _http_error_opener(500))
    with pytest.raises(pre_triage_security.EvidenceError, match="HTTP 500"):
        pre_triage_security._fetch_url(
            "https://api.osv.dev/v1/vulns/CVE-2026-12345", allow_missing=True)


def test_fetch_url_sends_custom_user_agent(monkeypatch):
    """Evidence fetches send the configured User-Agent on a urllib Request."""
    # Given a successful HTTP response and an opener that records its request
    response = MagicMock()
    response.__enter__.return_value = response
    response.status = 200
    response.read.return_value = b'{"evidence": "ok"}'
    calls = []

    def open_url(request, timeout):
        calls.append((request, timeout))
        return response

    monkeypatch.setattr(pre_triage_security, "urlopen", open_url)

    # When evidence is fetched
    evidence = pre_triage_security._fetch_url("https://access.redhat.com/advisory")

    # Then urllib receives the custom User-Agent and the response is decoded
    request, timeout = calls[0]
    assert isinstance(request, Request)
    assert request.full_url == "https://access.redhat.com/advisory"
    assert request.get_header("User-agent") == pre_triage_security._EVIDENCE_USER_AGENT
    assert timeout == 30
    assert evidence["body"] == {"evidence": "ok"}


def _init_source_repository(path):
    """Create a clean source repository for read-only git evidence tests."""
    subprocess.run(
        ["git", "-C", str(path), "init", "--quiet", "--initial-branch=main"],
        check=True,
    )
    for key, value in (("user.name", "Test User"), ("user.email", "test@example.com")):
        subprocess.run(["git", "-C", str(path), "config", key, value], check=True)
    (path / "README.md").write_text("source evidence\n")
    subprocess.run(["git", "-C", str(path), "add", "README.md"], check=True)
    subprocess.run(["git", "-C", str(path), "commit", "--quiet", "-m", "fixture"], check=True)
    return subprocess.check_output(
        ["git", "-C", str(path), "rev-parse", "HEAD"], text=True).strip()


def test_resolve_ref_prefers_remotes_and_returns_none_when_missing(tmp_path):
    """Bare branches resolve to remote refs in precedence order, or None."""
    # Given a source repository with the same branch on several remotes
    repository = tmp_path / "source"
    repository.mkdir()
    commit = _init_source_repository(repository)
    branch = "release/0.5.z"
    for remote in ("backup-z", "backup-a", "origin", "upstream"):
        subprocess.run([
            "git", "-C", str(repository), "update-ref",
            "refs/remotes/{}/{}".format(remote, branch), commit,
        ], check=True)

    # When the bare branch is resolved with every remote available
    assert pre_triage_security._resolve_ref(repository, "main") == "main"
    assert pre_triage_security._resolve_ref(repository, branch) == (
        "refs/remotes/upstream/{}".format(branch))

    # Then origin wins after upstream is removed, followed by the first other remote
    subprocess.run([
        "git", "-C", str(repository), "update-ref", "-d",
        "refs/remotes/upstream/{}".format(branch),
    ], check=True)
    assert pre_triage_security._resolve_ref(repository, branch) == (
        "refs/remotes/origin/{}".format(branch))
    subprocess.run([
        "git", "-C", str(repository), "update-ref", "-d",
        "refs/remotes/origin/{}".format(branch),
    ], check=True)
    assert pre_triage_security._resolve_ref(repository, branch) == (
        "refs/remotes/backup-a/{}".format(branch))
    assert pre_triage_security._resolve_ref(repository, "missing-branch") is None


def test_git_show_records_resolved_ref_without_mutating_source_repository(tmp_path):
    """Remote-tracking evidence keeps the matrix ref and leaves the checkout intact."""
    # Given a clean source checkout with a remote-tracking development branch
    repository = tmp_path / "source"
    repository.mkdir()
    commit = _init_source_repository(repository)
    branch = "release/0.5.z"
    subprocess.run([
        "git", "-C", str(repository), "update-ref",
        "refs/remotes/upstream/{}".format(branch), commit,
    ], check=True)
    before_head = subprocess.check_output(
        ["git", "-C", str(repository), "rev-parse", "HEAD"], text=True).strip()
    before_status = subprocess.check_output(
        ["git", "-C", str(repository), "status", "--porcelain"], text=True)

    # When evidence is read from the bare matrix branch
    evidence = pre_triage_security._git_show(repository, branch, "README.md")

    # Then provenance records both refs and the source worktree remains unchanged
    assert evidence == {
        "ref": branch,
        "path": "README.md",
        "command": "git show refs/remotes/upstream/{}:README.md".format(branch),
        "content": "source evidence\n",
    }
    assert subprocess.check_output(
        ["git", "-C", str(repository), "rev-parse", "HEAD"], text=True).strip() == before_head
    assert subprocess.check_output(
        ["git", "-C", str(repository), "status", "--porcelain"], text=True) == before_status


def test_jira_client_decodes_empty_collection(monkeypatch):
    """An empty Jira collection is decoded as [] rather than a misleading JSON error."""
    # Given jira-client.py that now prints an empty collection as valid JSON
    class _Result:
        stdout = "[]\n"

    monkeypatch.setattr(pre_triage_security.subprocess, "run", lambda *a, **k: _Result())

    # When the runner reads a command with no results (e.g. get_versions)
    # Then it returns the empty list, not an "invalid JSON" evidence error
    assert pre_triage_security._jira_client("get_versions", "TC") == []


def test_parse_security_configuration_defaults_blank_deployment_context():
    """A present-but-blank Deployment Context cell falls back to 'upstream'."""
    # Given a Source Repositories table whose Deployment Context cell is left blank
    claude_md = """# Project Configuration

## Jira Configuration

- Project key: TC

## Security Configuration

### Product Lifecycle

- Product pages URL: https://example.com/lifecycle
- Jira version prefix: PRODUCT
- Vulnerability issue type ID: 10016
- Component label pattern: pscomponent:

### Version Streams

| Stream | Konflux Release Repo | Local Path | Security Matrix Path |
|---|---|---|---|
| 1.0.x | release-repo | /repos/release | docs/matrix.md |

### Source Repositories

| Repository | URL | Deployment Context |
|---|---|---|
| component | https://github.com/org/component |  |
"""

    # When the runner parses the configuration
    configuration = pre_triage_security.parse_security_configuration(claude_md)

    # Then the blank cell defaults instead of being rejected as an incomplete row
    assert configuration["source_repositories"] == [{
        "name": "component",
        "url": "https://github.com/org/component",
        "deployment_context": "upstream",
    }]


def test_parse_security_configuration_rejects_blank_repository():
    """A blank required Source Repositories cell still fails loudly."""
    # Given a Source Repositories table missing the Repository value
    claude_md = """# Project Configuration

## Jira Configuration

- Project key: TC

## Security Configuration

### Product Lifecycle

- Product pages URL: https://example.com/lifecycle
- Jira version prefix: PRODUCT
- Vulnerability issue type ID: 10016
- Component label pattern: pscomponent:

### Version Streams

| Stream | Konflux Release Repo | Local Path | Security Matrix Path |
|---|---|---|---|
| 1.0.x | release-repo | /repos/release | docs/matrix.md |

### Source Repositories

| Repository | URL | Deployment Context |
|---|---|---|
|  | https://github.com/org/component | upstream |
"""

    # When the runner parses the configuration
    # Then it rejects the row rather than emit a nameless source repository
    with pytest.raises(pre_triage_security.EvidenceError, match="Repository or URL"):
        pre_triage_security.parse_security_configuration(claude_md)


def _minimal_jira_client():
    """Return a _jira_client stub sufficient to reach collect_bundle's stream loop."""
    def jira_client(command, *arguments):
        if command == "verify_identity":
            return {"accountId": "runner-account"}
        if command == "get_issue":
            return {"key": "TC-42", "fields": {}}
        if command in ("get_remote_links", "get_versions", "get_transitions"):
            return []
        if command == "search_jql":
            return {"issues": []}
        raise AssertionError("unexpected Jira command: {}".format(command))
    return jira_client


def test_collect_bundle_reports_missing_version_streams_column(tmp_path, monkeypatch):
    """A Version Streams table missing a column raises a clear error, not a traceback."""
    # Given a runner configuration whose stream row lacks the Local Path column
    (tmp_path / "CLAUDE.md").write_text("# Project Configuration\n")
    configuration = {"project_key": "TC", "vulnerability_issue_type_id": "10016"}
    stream_rows = [{"Stream": "1.0.x", "Security Matrix Path": "docs/matrix.md"}]
    monkeypatch.setattr(
        pre_triage_security, "_runner_configuration",
        lambda _content, _root: (configuration, "https://example.com/lifecycle", stream_rows, {}))
    monkeypatch.setattr(pre_triage_security, "_jira_client", _minimal_jira_client())
    monkeypatch.setattr(pre_triage_security, "extract_cve_id", lambda _issue: "CVE-2026-12345")
    monkeypatch.setattr(pre_triage_security, "_fetch_url", lambda *a, **k: {})

    # When the runner reaches the stream loop
    # Then the missing column surfaces as an EvidenceError naming it
    with pytest.raises(pre_triage_security.EvidenceError, match="Local Path"):
        pre_triage_security.collect_bundle("TC-42", tmp_path)


def test_collect_bundle_rejects_a_malformed_remote_link_prefetch(tmp_path, monkeypatch):
    """A failed remote-link prefetch cannot reach the bundle as no-links evidence."""
    # Given a runner whose remote-link endpoint call returns an empty object
    (tmp_path / "CLAUDE.md").write_text("# Project Configuration\n")
    configuration = {"project_key": "TC", "vulnerability_issue_type_id": "10016"}
    minimal = _minimal_jira_client()

    def jira_client(command, *arguments):
        if command == "get_remote_links":
            return {}
        return minimal(command, *arguments)

    monkeypatch.setattr(
        pre_triage_security, "_runner_configuration",
        lambda _content, _root: (configuration, "https://example.com/lifecycle", [], {}))
    monkeypatch.setattr(pre_triage_security, "_jira_client", jira_client)
    monkeypatch.setattr(pre_triage_security, "extract_cve_id", lambda _issue: "CVE-2026-12345")
    monkeypatch.setattr(pre_triage_security, "_fetch_url", lambda *a, **k: {})

    # When the runner collects the bundle
    # Then the malformed prefetch fails closed instead of proceeding without evidence
    with pytest.raises(pre_triage_security.EvidenceError, match="remote_links"):
        pre_triage_security.collect_bundle("TC-42", tmp_path)


def test_related_issue_handles_null_comment_field():
    """A related issue whose comment field is JSON null yields no comments, not a crash."""
    # Given a related issue with restricted comment visibility (comment field is null)
    issue = {"key": "TC-9", "fields": {"status": {"name": "New"}, "comment": None}}

    # When the runner normalizes it for audit and idempotency
    # Then the null comment field degrades to an empty list rather than raising
    assert pre_triage_security._related_issue(issue)["comments"] == []
    assert pre_triage_security._action_markers(issue) == []


def test_collect_bundle_rejects_malformed_issue_key(tmp_path):
    """A non-conforming issue key is rejected before any JQL is constructed."""
    # Given a poller-supplied value that is not a valid Jira issue key
    (tmp_path / "CLAUDE.md").write_text("# Project Configuration\n")

    # When the runner begins collection
    # Then it fails on the key before interpolating it into any JQL
    with pytest.raises(pre_triage_security.EvidenceError, match="issue_key"):
        pre_triage_security.collect_bundle("not-a-key", tmp_path)


def _release_issue(key, summary, issue_type, parent=None, links=None, component=None):
    """Build the relevant Jira release graph without external requests."""
    fields = {
        "summary": summary, "issuetype": {
            "name": issue_type, "id": {"Epic": "10000", "Task": "10014", "Vulnerability": "10016"}[issue_type]},
        "status": {"name": "New"}, "labels": ["existing-label"],
        "issuelinks": links or [],
    }
    if parent:
        fields["parent"] = {"key": parent}
    if component is not None:
        fields["customfield_12345"] = component
    return {"key": key, "fields": fields}


def test_collect_release_evidence_preserves_scoped_dedup_graph(monkeypatch):
    """Release collection retains the parent and originating CVE component once."""
    # Given two release families sharing a stream and a dedup graph in one family
    epic = _release_issue("TC-10", "PRODUCT 3.1.2 Release Tasks", "Epic")
    task = _release_issue("TC-11", "PRODUCT 3.1.2 CVE triage", "Task", "TC-10", [
        {"type": {"name": "Blocks"}, "inwardIssue": {"key": "TC-12"}},
        {"type": {"name": "Related"}, "outwardIssue": {"key": "TC-99"}},
    ])
    remediation = _release_issue("TC-12", "Update library", "Task", links=[
        {"type": {"name": "Depend"}, "outwardIssue": {"key": "TC-13"}},
    ])
    cve = _release_issue("TC-13", "CVE issue", "Vulnerability", component="library")
    fetched = {"TC-13": cve}
    calls = []

    def jira(command, *args):
        """Return scoped synthetic release search and linked issue results."""
        calls.append((command, args))
        if command == "search_jql":
            jql = args[args.index("--jql") + 1]
            if "parent" in jql:
                return {"issues": [task], "isLast": True}
            return {"issues": [epic], "isLast": True}
        return {"TC-12": remediation}[args[0]]

    monkeypatch.setattr(pre_triage_security, "_jira_client", jira)
    configuration = {"project_key": "TC", "jira_version_prefix": "PRODUCT",
                     "vulnerability_issue_type_id": "10016",
                     "upstream_affected_component_field": "customfield_12345"}
    streams = [{"rows": [{"version": "3.0.9"}, {"version": "3.1.1"}]}]

    # When collecting only the release/remediation/CVE relationship paths
    graph = pre_triage_security._collect_release_evidence(configuration, streams, fetched)

    # Then fuzzy-search false positives do not cross release families
    assert [entry["family"] for entry in graph] == ["3.0", "3.1"]
    assert graph[0]["epics"] == graph[0]["tasks"] == []
    release = graph[1]
    assert release["tasks"][0]["parent"] == "TC-10"
    assert release["remediation"][0]["issue_type"] == "Task"
    assert release["originating_cves"][0]["upstream_affected_component"] == "library"
    assert release["originating_cves"][0]["labels"] == ["existing-label"]
    assert [args[0] for command, args in calls if command == "get_issue"] == ["TC-12"]
    assert "TC-99" not in fetched


@pytest.mark.parametrize("response", [{}, {"issues": None}, {"issues": [None]}])
def test_collect_release_evidence_rejects_malformed_search(monkeypatch, response):
    """Malformed release searches never become trusted no-match evidence."""
    # Given a broken search response from the Jira client
    monkeypatch.setattr(pre_triage_security, "_jira_client", lambda *_args: response)
    configuration = {"project_key": "TC", "jira_version_prefix": "PRODUCT"}

    # When collecting a known release family, then collection fails closed
    with pytest.raises(pre_triage_security.EvidenceError):
        pre_triage_security._collect_release_evidence(
            configuration, [{"rows": [{"version": "3.1.1"}]}], {})


def test_collect_release_evidence_keeps_search_failure(monkeypatch):
    """Failed Jira queries cannot be mistaken for absent release structures."""
    # Given an infrastructure failure instead of an empty successful result
    def failing_client(*_args):
        """Simulate the existing fail-fast Jira process."""
        raise subprocess.CalledProcessError(1, ["jira-client"])

    monkeypatch.setattr(pre_triage_security, "_jira_client", failing_client)

    # When collecting release evidence, then the original failure propagates
    with pytest.raises(subprocess.CalledProcessError):
        pre_triage_security._collect_release_evidence(
            {"project_key": "TC", "jira_version_prefix": "PRODUCT"},
            [{"rows": [{"version": "3.1.1"}]}], {})


@pytest.mark.parametrize("defect", ["wrong-parent", "wrong-project", "missing-linked-issue"])
def test_collect_release_evidence_rejects_invalid_relationship(monkeypatch, defect):
    """Release graph collection rejects unproven or out-of-scope identities."""
    # Given a matching release Epic and an invalid child/linked identity
    epic = _release_issue("TC-10", "PRODUCT 3.1.2 Release Tasks", "Epic")
    task = _release_issue("TC-11", "PRODUCT 3.1.2 CVE triage", "Task", "TC-10")
    if defect == "wrong-parent":
        task["fields"]["parent"]["key"] = "TC-99"
    elif defect == "wrong-project":
        task["key"] = "OTHER-11"
    else:
        task["fields"]["issuelinks"] = [
            {"type": {"name": "Blocks"}, "inwardIssue": {"key": "TC-12"}}]

    def jira(command, *args):
        """Return malformed bounded relationship evidence."""
        if command == "get_issue":
            return {}
        return {"issues": [task if "parent" in args[1] else epic]}

    monkeypatch.setattr(pre_triage_security, "_jira_client", jira)

    # When collecting this family, then the invalid graph is rejected
    with pytest.raises(pre_triage_security.EvidenceError):
        pre_triage_security._collect_release_evidence(
            {"project_key": "TC", "jira_version_prefix": "PRODUCT"},
            [{"rows": [{"version": "3.1.1"}]}], {})


@pytest.mark.parametrize("target", ["release-task", "remediation-task"])
@pytest.mark.parametrize("missing", [True, False])
def test_collect_release_evidence_rejects_missing_link_evidence(monkeypatch, target, missing):
    """Missing or null links cannot prove there is no release remediation to reuse."""
    # Given a matching release with an incomplete Task relationship snapshot
    epic = _release_issue("TC-10", "PRODUCT 3.1.2 Release Tasks", "Epic")
    task = _release_issue("TC-11", "PRODUCT 3.1.2 CVE triage", "Task", "TC-10", [
        {"type": {"name": "Blocks"}, "inwardIssue": {"key": "TC-12"}}])
    remediation = _release_issue("TC-12", "Update library", "Task")
    fields = (task if target == "release-task" else remediation)["fields"]
    if missing:
        fields.pop("issuelinks")
    else:
        fields["issuelinks"] = None

    def jira(command, *args):
        """Return the selected incomplete snapshot without external calls."""
        if command == "get_issue":
            return remediation
        return {"issues": [task if "parent" in args[1] else epic]}

    monkeypatch.setattr(pre_triage_security, "_jira_client", jira)

    # When collecting the relationship graph, then incomplete evidence fails
    with pytest.raises(pre_triage_security.EvidenceError, match="release issue links"):
        pre_triage_security._collect_release_evidence(
            {"project_key": "TC", "jira_version_prefix": "PRODUCT"},
            [{"rows": [{"version": "3.1.1"}]}], {})


@pytest.mark.parametrize("decisions", [
    [{"family": "3.1", "version": "3.1.2", "create_epic": True, "create_task": False}],
    [{"family": "3.1", "skip": True}],
    [],
])
def test_release_decisions_preserve_explicit_trusted_choices(decisions):
    """Trusted choices are retained without inventing creation permission."""
    assert pre_triage_security._validate_release_decisions(decisions, {"3.1"}) == decisions


@pytest.mark.parametrize("decisions", [
    None, {}, [{"family": "3.1", "create_epic": True}],
    [{"family": "3.1", "version": "3.0.2", "create_epic": True, "create_task": True}],
    [{"family": "3.0", "skip": True}],
    [{"family": "3.1", "skip": True}, {"family": "3.1", "skip": True}],
    [{"family": "3.1", "skip": True, "create_task": True}],
    [{"family": "3.1", "version": "3.1.2", "create_epic": "yes", "create_task": True}],
])
def test_release_decisions_reject_unbound_or_malformed_permissions(decisions):
    """Invalid, duplicated or cross-family decisions cannot authorize creation."""
    with pytest.raises(pre_triage_security.EvidenceError):
        pre_triage_security._validate_release_decisions(decisions, {"3.1"})


@requires_format_extra
def test_release_bundle_schema_preserves_optional_evidence_and_decisions():
    """Optional release evidence and decisions coexist with the old bundle contract."""
    # Given a previously valid trusted input and explicit release decision
    bundle = _complete_bundle()
    bundle["jira_metadata"]["release_jira"] = [{
        "family": "1.0", "epics": [], "tasks": [], "remediation": [], "originating_cves": []}]
    bundle["authorization"]["release_decisions"] = [{
        "family": "1.0", "version": "1.0.2", "create_epic": True, "create_task": True}]

    # When the extended trusted contract is validated
    pre_triage_security.validate_bundle(bundle)

    # Then release creation decisions do not enable generic mutations
    assert bundle["authorization"]["mutation_authorized"] is False


def test_release_decisions_are_supplied_by_the_trusted_runner(monkeypatch, capsys):
    """The existing runner process can supply decisions without sandbox input."""
    # Given explicit decisions on the host that invokes the collector
    decisions = [{"family": "3.1", "skip": True}]
    monkeypatch.setenv("FULLSEND_RELEASE_DECISIONS", json.dumps(decisions))
    monkeypatch.delenv("FULLSEND_TRIAGE_MUTATION_AUTHORIZED", raising=False)
    monkeypatch.setattr(pre_triage_security, "collect_bundle",
                        lambda issue, root, choices, mutation_authorized: {
                            "issue": issue, "decisions": choices, "authorized": mutation_authorized})

    # When the normal pre-script collection command runs
    assert pre_triage_security.main(["collect", "TC-42", "/project"]) == 0

    # Then host decisions reach the collector unchanged without authorizing writes
    assert json.loads(capsys.readouterr().out) == {
        "issue": "TC-42", "decisions": decisions, "authorized": False}


@pytest.mark.parametrize("decision_text", ["{", "null", "{}", '"unexpected"'])
def test_release_decisions_invalid_json_stops_collection(monkeypatch, capsys, decision_text):
    """Malformed runner decisions fail before any evidence request."""
    # Given malformed decisions and a collector that must never be called
    monkeypatch.setenv("FULLSEND_RELEASE_DECISIONS", decision_text)
    collector = MagicMock(return_value={})
    monkeypatch.setattr(pre_triage_security, "collect_bundle", collector)

    # When the normal collection command starts
    assert pre_triage_security.main(["collect", "TC-42", "/project"]) == 1

    # Then no request is made and the command reports its configuration failure
    collector.assert_not_called()
    assert "ERROR:" in capsys.readouterr().err


@pytest.mark.parametrize("value, expected", [(None, False), ("false", False), ("true", True)],
                         ids=["unset", "false", "true"])
def test_mutation_authorization_opt_in_reaches_collector(monkeypatch, capsys, value, expected):
    """Only the runner's exact opt-in authorizes mutations; unset or false stays report-only."""
    # Given the runner opt-in in the given state and a recording collector
    if value is None:
        monkeypatch.delenv("FULLSEND_TRIAGE_MUTATION_AUTHORIZED", raising=False)
    else:
        monkeypatch.setenv("FULLSEND_TRIAGE_MUTATION_AUTHORIZED", value)
    monkeypatch.delenv("FULLSEND_RELEASE_DECISIONS", raising=False)
    collector = MagicMock(return_value={"collected": True})
    monkeypatch.setattr(pre_triage_security, "collect_bundle", collector)

    # When the normal collection command runs
    assert pre_triage_security.main(["collect", "TC-42", "/project"]) == 0

    # Then the collector receives exactly the expected authorization
    collector.assert_called_once_with("TC-42", "/project", None, mutation_authorized=expected)
    assert json.loads(capsys.readouterr().out) == {"collected": True}


@pytest.mark.parametrize("value", ["TRUE", "True", "1", "yes", "", " true", "true\n"])
def test_invalid_mutation_authorization_fails_closed(monkeypatch, capsys, value):
    """A malformed opt-in exits 1 before any evidence request and writes no bundle."""
    # Given a malformed opt-in and a collector that must never be called
    monkeypatch.setenv("FULLSEND_TRIAGE_MUTATION_AUTHORIZED", value)
    monkeypatch.delenv("FULLSEND_RELEASE_DECISIONS", raising=False)
    collector = MagicMock(return_value={})
    monkeypatch.setattr(pre_triage_security, "collect_bundle", collector)

    # When the normal collection command starts
    status = pre_triage_security.main(["collect", "TC-42", "/project"])

    # Then the command fails with a diagnostic and emits no bundle on stdout
    output = capsys.readouterr()
    assert status == 1
    collector.assert_not_called()
    assert output.out == ""
    assert "ERROR: FULLSEND_TRIAGE_MUTATION_AUTHORIZED must be exactly 'true' or 'false'" in output.err


@requires_format_extra
def test_authorized_bundle_satisfies_input_contract():
    """An authorized bundle records mutation_authorized true and still validates."""
    # Given a complete bundle whose runner opted in to mutations
    bundle = _complete_bundle()
    bundle["authorization"]["mutation_authorized"] = True

    # When the trusted input contract is validated
    pre_triage_security.validate_bundle(bundle)

    # Then the authorization reaches the executor-facing field unchanged
    assert bundle["authorization"] == {"mutation_authorized": True}


@requires_format_extra
def test_collect_bundle_includes_release_evidence_without_authorizing_writes(tmp_path, monkeypatch):
    """Actual collection carries release decisions into a validated report-only bundle."""
    # Given complete mocked host evidence and a confirmed release creation decision
    original = _complete_bundle()
    (tmp_path / "CLAUDE.md").write_text("# Project Configuration\n")
    configuration = original["configuration"]
    stream = original["matrix"]["streams"][0]
    issue = {"key": original["issue"]["key"], "fields": original["issue"]["fields"]}
    decisions = [{"family": "1.0", "version": "1.0.2", "create_epic": True, "create_task": True}]
    monkeypatch.setattr(pre_triage_security, "_runner_configuration", lambda *_args: (
        configuration, "https://example.com/lifecycle",
        [{"Stream": "1.0.x", "Security Matrix Path": "matrix.md", "Local Path": str(tmp_path)}],
        {"component": tmp_path}))
    monkeypatch.setattr(pre_triage_security, "parse_security_matrix", lambda *_args: (
        stream, [{"repository": "component", "lock_file": "Cargo.lock", "upstream_branch": "main"}]))
    monkeypatch.setattr(pre_triage_security, "_git_show", lambda _repo, ref, path: {
        "ref": ref, "path": path, "command": "git show {}:{}".format(ref, path), "content": "evidence"})
    monkeypatch.setattr(pre_triage_security, "_fetch_url", lambda url, **_kwargs: next(
        item for item in original["external_evidence"].values() if item["source_url"] == url))

    def jira(command, *_args):
        """Return successful empty release searches alongside the primary CVE."""
        return {"get_issue": issue, "get_remote_links": original["remote_links"],
                "get_versions": [], "get_transitions": copy.deepcopy(_BUGZILLA_TRANSITIONS),
                "search_jql": {"issues": []},
                "verify_identity": {"accountId": "runner-account", "displayName": "Runner"}}[command]

    monkeypatch.setattr(pre_triage_security, "_jira_client", jira)

    # When the normal collector builds and validates the extended input
    bundle = pre_triage_security.collect_bundle("TC-42", tmp_path, decisions)

    # Then an empty release search is proven evidence, not authorization to mutate
    assert bundle["jira_metadata"]["release_jira"] == [{
        "family": "1.0", "epics": [], "tasks": [], "remediation": [], "originating_cves": []}]
    # And the runner's own /myself identity is recorded as trusted authorization data
    assert bundle["authorization"] == {"mutation_authorized": False, "release_decisions": decisions,
                                       "runner_account_id": "runner-account"}
    assert bundle["jira_metadata"]["related_issues"] == []
    # And the issue's live transition targets are recorded without transition IDs
    assert bundle["issue"]["transitions"] == _BUGZILLA_TARGETS


# SYNTHETIC TEST DATA — a raw Bugzilla-style get_transitions response; "Assign" and
# "Reassign" share a target so the normalized catalog lists ASSIGNED once.
_BUGZILLA_TRANSITIONS = [
    {"id": "11", "name": "Assign", "to": {"name": "ASSIGNED", "statusCategory": {"key": "indeterminate"}}},
    {"id": "12", "name": "Reassign", "to": {"name": "ASSIGNED", "statusCategory": {"key": "indeterminate"}}},
    {"id": "21", "name": "Post", "to": {"name": "POST", "statusCategory": {"key": "indeterminate"}}},
    {"id": "61", "name": "Close", "to": {"name": "Closed", "statusCategory": {"key": "done"}}},
]
_BUGZILLA_TARGETS = [
    {"name": "ASSIGNED", "category": "indeterminate"},
    {"name": "POST", "category": "indeterminate"},
    {"name": "Closed", "category": "done"},
]


def test_normalize_transitions_keeps_distinct_target_names_and_categories():
    """A raw transition catalog becomes distinct target statuses with no transition IDs."""
    # Given Jira's raw transition catalog for a Bugzilla-style Vulnerability
    transitions = copy.deepcopy(_BUGZILLA_TRANSITIONS)

    # When the runner normalizes it for the bundle
    normalized = pre_triage_security.normalize_transitions(transitions)

    # Then only each target's status name and category remain
    assert normalized == _BUGZILLA_TARGETS


@pytest.mark.parametrize("transitions,message", [
    ({"transitions": []}, "transitions must be a list"),
    (["not-an-object"], r"transitions\[0\] must be an object"),
    ([{"id": "11", "name": "Assign"}], r"transitions\[0\]\.to must be an object"),
    ([{"id": "11", "to": {"statusCategory": {"key": "new"}}}], r"transitions\[0\]\.to\.name is required"),
    ([{"id": "11", "to": {"name": "ASSIGNED"}}], r"transitions\[0\]\.to\.statusCategory must be an object"),
    ([{"id": "11", "to": {"name": "ASSIGNED", "statusCategory": {}}}],
     r"transitions\[0\]\.to\.statusCategory\.key is required"),
])
def test_normalize_transitions_rejects_malformed_responses(transitions, message):
    """A malformed get_transitions response fails collection instead of entering the bundle."""
    # Given a malformed Jira transition response
    # When the runner normalizes it, then it raises a descriptive evidence error
    with pytest.raises(pre_triage_security.EvidenceError, match=message):
        pre_triage_security.normalize_transitions(transitions)


@requires_format_extra
def test_bundle_with_transitions_satisfies_input_contract():
    """A bundle carrying the issue's normalized transitions validates against the input schema."""
    # Given a complete bundle extended with normalized transition targets
    bundle = _complete_bundle()
    bundle["issue"]["transitions"] = pre_triage_security.normalize_transitions(_BUGZILLA_TRANSITIONS)

    # When the trusted input contract is validated
    pre_triage_security.validate_bundle(bundle)

    # Then the transition targets reach the sandbox unchanged
    assert bundle["issue"]["transitions"] == _BUGZILLA_TARGETS


@requires_format_extra
def test_bundle_rejects_transition_ids():
    """The input schema rejects transition IDs so the executor keeps resolving them live."""
    # Given a bundle whose transition entry leaks a transition ID
    bundle = _complete_bundle()
    bundle["issue"]["transitions"] = [{"name": "ASSIGNED", "category": "indeterminate", "id": "11"}]

    # When the bundle is validated, then the extra property fails closed
    with pytest.raises(pre_triage_security.EvidenceError, match="triage-security input validation failed"):
        pre_triage_security.validate_bundle(bundle)


@requires_format_extra
@pytest.mark.parametrize("decisions", [
    [{"family": "1.0", "version": "2.0.1", "create_epic": True, "create_task": True}],
    [{"family": "1.0", "skip": True}, {"family": "1.0", "skip": True}],
])
def test_validate_bundle_checks_release_decision_family_bindings(decisions):
    """Schema-valid but unbound decisions fail the trusted bundle validation."""
    # Given a complete bundle with conflicting trusted family decisions
    bundle = _complete_bundle()
    bundle["jira_metadata"]["release_jira"] = [{
        "family": "1.0", "epics": [], "tasks": [], "remediation": [], "originating_cves": []}]
    bundle["authorization"]["release_decisions"] = decisions

    # When validating the full bundle, then semantic conflicts fail closed
    with pytest.raises(pre_triage_security.EvidenceError):
        pre_triage_security.validate_bundle(bundle)


_DISCOVERY_CLAUDE_MD = """# Project Configuration

## Jira Configuration

- Project key: {project_key}

## Security Configuration

### Product Lifecycle

- Product pages URL: https://example.com/lifecycle
- Jira version prefix: PRODUCT
- Vulnerability issue type ID: {issue_type_id}
- Component label pattern: pscomponent:

### Version Streams

| Stream | Konflux Release Repo | Local Path | Security Matrix Path |
|---|---|---|---|
| 1.0.x | release-repo | /repos/release | docs/matrix.md |

### Source Repositories

| Repository | URL | Deployment Context |
|---|---|---|
| component | https://github.com/org/component | customer-shipped |
"""


_SITE_URL = "https://redhat.atlassian.net"
_GATEWAY_URL = "https://api.atlassian.com/ex/jira/2b9e35e3-6bd3-4cec-b838-f4249ee02432"


def _discovery_project(tmp_path, monkeypatch, project_key="TC", issue_type_id="10016",
                       server_url="https://jira.example.com/"):
    """Write a synthetic target CLAUDE.md, set the runner's Jira REST base, and reset the serverInfo cache."""
    (tmp_path / "CLAUDE.md").write_text(
        _DISCOVERY_CLAUDE_MD.format(project_key=project_key, issue_type_id=issue_type_id))
    monkeypatch.setenv("JIRA_SERVER_URL", server_url)
    monkeypatch.setattr(pre_triage_security, "_SERVER_INFO_BASE_URL", None)
    return tmp_path


def _skill_untriaged_query():
    """Return the Discovery-mode query 1 JQL template from the triage-security SKILL.md."""
    skill = os.path.join(SCRIPT_DIR, "..", "skills", "triage-security", "SKILL.md")
    with open(skill) as handle:
        content = handle.read()
    section = content.split("**1. Untriaged issues**", 1)[1]
    return section.split('jql: "', 1)[1].split('"', 1)[0]


def test_discover_jql_matches_skill_discovery_query(tmp_path, monkeypatch):
    """The discover JQL is the SKILL.md untriaged query plus the runner-ownership clause, project key escaped."""
    # Given a configured project key containing JQL metacharacters
    root = _discovery_project(tmp_path, monkeypatch, project_key='TC"\\OPS')
    searched = []

    def jira_client(command, *arguments):
        """Record the search arguments and return no issues."""
        if command == "search_jql":
            searched.append((command, arguments))
        return {"issues": []}

    monkeypatch.setattr(pre_triage_security, "_jira_client", jira_client)

    # When discovering untriaged issues
    pre_triage_security.discover_untriaged(root)

    # Then the JQL equals the skill's query 1 after substitution, with only the
    # intentional runner-ownership clause inserted before the ordering
    expected = (_skill_untriaged_query()
                .replace("<project-key>", '"TC\\"\\\\OPS"')
                .replace("<vulnerability-issue-type-id>", "10016")
                .replace(" ORDER BY", " AND (assignee IS EMPTY OR assignee = currentUser()) ORDER BY"))
    assert searched == [("search_jql", (
        "--jql", expected, "--fields", "key", "--max-results", "20"))]


@pytest.mark.parametrize("max_results, paging, expected_keys", [
    (2, ("--max-results", "2"), ["TC-3", "TC-1"]),
    (60, ("--all",), ["TC-3", "TC-1", "TC-2"]),
])
def test_discover_returns_ordered_keys_and_urls_within_cap(
        tmp_path, monkeypatch, capsys, max_results, paging, expected_keys):
    """Search results become an ordered key/url list capped at --max-results."""
    # Given Jira returns issues in JQL order
    root = _discovery_project(tmp_path, monkeypatch)
    calls = []

    def jira_client(command, *arguments):
        """Return three issues in the order the JQL sorts them, and the site serverInfo."""
        if command == "get_server_info":
            return {"baseUrl": "https://jira.example.com"}
        if command == "search_jql":
            calls.append(arguments)
        return {"issues": [{"key": "TC-3"}, {"key": "TC-1"}, {"key": "TC-2"}]}

    monkeypatch.setattr(pre_triage_security, "_jira_client", jira_client)

    # When the poller runs the discover command with a cap
    status = pre_triage_security.main(
        ["discover", str(root), "--max-results", str(max_results)])

    # Then the output keeps JQL order, honours the cap, and pages only when needed
    assert status == 0
    assert calls[0][-len(paging):] == paging
    assert json.loads(capsys.readouterr().out) == {"issues": [
        {"key": key, "url": "https://jira.example.com/browse/{}".format(key)}
        for key in expected_keys
    ]}


@pytest.mark.parametrize("key", ["OTHER-1", "tc-1", "TC-1 OR x", None])
def test_discover_rejects_unexpected_issue_keys(tmp_path, monkeypatch, capsys, key):
    """A malformed or foreign-project key fails closed instead of being dispatched."""
    # Given Jira returns one valid and one unexpected key
    root = _discovery_project(tmp_path, monkeypatch)
    monkeypatch.setattr(pre_triage_security, "_jira_client",
                        lambda *_args: {"issues": [{"key": "TC-1"}, {"key": key}]})

    # When the poller runs the discover command
    status = pre_triage_security.main(["discover", str(root)])

    # Then it exits non-zero with an error and prints no issue list
    captured = capsys.readouterr()
    assert status == 1
    assert captured.out == ""
    assert "ERROR: untriaged issue is outside the configured project" in captured.err


def test_discover_reports_jira_client_failure(tmp_path, monkeypatch, capsys):
    """A failed Jira search exits 1 rather than reporting an empty list."""
    # Given a Jira client process that fails on the search
    root = _discovery_project(tmp_path, monkeypatch)

    def failing_client(command, *_arguments):
        """Simulate the existing fail-fast Jira process on the untriaged search."""
        if command == "search_jql":
            raise subprocess.CalledProcessError(1, ["jira-client"])
        return {}

    monkeypatch.setattr(pre_triage_security, "_jira_client", failing_client)

    # When the poller runs the discover command
    status = pre_triage_security.main(["discover", str(root)])

    # Then it exits 1 with a stderr message and no stdout list
    captured = capsys.readouterr()
    assert status == 1
    assert captured.out == ""
    assert captured.err.startswith("ERROR:")


@pytest.mark.parametrize("failure", [
    subprocess.CalledProcessError(1, ["jira-client", "verify_identity"]),
    subprocess.CalledProcessError(2, ["jira-client", "verify_identity"],
                                  stderr="Jira identity could not be verified"),
], ids=["exit-1", "exit-2-with-stderr"])
def test_discover_fails_closed_when_identity_is_unverified(
        tmp_path, monkeypatch, capsys, failure):
    """An unverified Jira identity aborts discover before the untriaged search runs."""
    # Given a credential whose /myself verification fails
    root = _discovery_project(tmp_path, monkeypatch)
    commands = []

    def jira_client(command, *arguments):
        """Fail the identity check and record every command attempted."""
        commands.append((command, arguments))
        if command == "verify_identity":
            raise failure
        return {"issues": []}

    monkeypatch.setattr(pre_triage_security, "_jira_client", jira_client)

    # When the poller runs the discover command
    status = pre_triage_security.main(["discover", str(root)])

    # Then it exits 1 with an ERROR, prints no issue list, and never searches
    captured = capsys.readouterr()
    assert status == 1
    assert captured.out == ""
    assert "ERROR:" in captured.err
    assert "Jira identity could not be verified" in captured.err
    assert commands == [("verify_identity", ())]


@pytest.mark.parametrize("failure", [
    subprocess.CalledProcessError(1, ["jira-client", "verify_project_access"]),
    subprocess.CalledProcessError(2, ["jira-client", "verify_project_access"],
                                  stderr="The Jira credential cannot browse project TC"),
], ids=["exit-1", "exit-2-with-stderr"])
def test_discover_fails_closed_without_project_access(
        tmp_path, monkeypatch, capsys, failure):
    """Missing Browse Projects on the configured project aborts discover before the search."""
    # Given a verified identity whose project-access check fails
    root = _discovery_project(tmp_path, monkeypatch)
    commands = []

    def jira_client(command, *arguments):
        """Pass the identity check, fail project access, and record every command."""
        commands.append((command, arguments))
        if command == "verify_project_access":
            raise failure
        return {"accountId": "sa-1"}

    monkeypatch.setattr(pre_triage_security, "_jira_client", jira_client)

    # When the poller runs the discover command
    status = pre_triage_security.main(["discover", str(root)])

    # Then it exits 1 with an ERROR, checks the configured project, and never searches
    captured = capsys.readouterr()
    assert status == 1
    assert captured.out == ""
    assert "ERROR:" in captured.err
    assert "Jira access to project TC could not be verified" in captured.err
    assert commands == [
        ("verify_identity", ()),
        ("verify_project_access", ("TC",)),
    ]


def test_discover_reports_empty_search_only_after_access_checks(
        tmp_path, monkeypatch, capsys):
    """A verified identity and project access make an empty search a genuine no-work result."""
    # Given a verified credential and an untriaged search that matches nothing
    root = _discovery_project(tmp_path, monkeypatch)
    commands = []

    def jira_client(command, *arguments):
        """Answer the access checks, record every command, and return no issues."""
        commands.append((command, arguments))
        return {"issues": []}

    monkeypatch.setattr(pre_triage_security, "_jira_client", jira_client)

    # When the poller runs the discover command
    status = pre_triage_security.main(["discover", str(root)])

    # Then it reports the empty list after the checks and the search, in that order
    assert status == 0
    assert json.loads(capsys.readouterr().out) == {"issues": []}
    assert commands == [
        ("verify_identity", ()),
        ("verify_project_access", ("TC",)),
        ("search_jql", ("--jql", pre_triage_security.untriaged_jql(
            {"project_key": "TC", "vulnerability_issue_type_id": "10016"}),
            "--fields", "key", "--max-results", "20")),
    ]


@pytest.mark.parametrize("server_url", [_SITE_URL, _GATEWAY_URL])
def test_discover_links_use_server_info_base_url(tmp_path, monkeypatch, capsys, server_url):
    """Discover links come from serverInfo.baseUrl whether the REST base is the site or the gateway."""
    # Given a REST base (site or gateway) and serverInfo reporting the site address
    root = _discovery_project(tmp_path, monkeypatch, server_url=server_url)
    commands = []

    def jira_client(command, *_arguments):
        """Return one issue and the site serverInfo, recording each command."""
        commands.append(command)
        if command == "get_server_info":
            return {"baseUrl": _SITE_URL + "/"}
        return {"issues": [{"key": "TC-7"}, {"key": "TC-8"}]}

    monkeypatch.setattr(pre_triage_security, "_jira_client", jira_client)

    # When the poller runs the discover command
    status = pre_triage_security.main(["discover", str(root)])

    # Then every link is on the site, and serverInfo is fetched once for both links
    assert status == 0
    assert json.loads(capsys.readouterr().out) == {"issues": [
        {"key": "TC-7", "url": _SITE_URL + "/browse/TC-7"},
        {"key": "TC-8", "url": _SITE_URL + "/browse/TC-8"},
    ]}
    assert commands == ["verify_identity", "verify_project_access",
                        "search_jql", "get_server_info"]


def test_discover_skips_server_info_when_no_issues(tmp_path, monkeypatch, capsys):
    """An empty untriaged search builds no links, so serverInfo is never fetched."""
    # Given a search with no untriaged issues
    root = _discovery_project(tmp_path, monkeypatch)
    commands = []

    def jira_client(command, *_arguments):
        """Record each command and return no issues."""
        commands.append(command)
        return {"issues": []}

    monkeypatch.setattr(pre_triage_security, "_jira_client", jira_client)

    # When the poller runs the discover command
    status = pre_triage_security.main(["discover", str(root)])

    # Then it reports an empty list after the access checks and a single search
    assert status == 0
    assert json.loads(capsys.readouterr().out) == {"issues": []}
    assert commands == ["verify_identity", "verify_project_access", "search_jql"]


@pytest.mark.parametrize("server_info", [
    subprocess.CalledProcessError(1, ["jira-client"]),
    {"version": "1001.0.0"},
    {"baseUrl": ""},
])
def test_discover_fails_when_server_info_is_unusable(tmp_path, monkeypatch, capsys, server_info):
    """A failed or baseUrl-less serverInfo aborts discover instead of emitting guessed links."""
    # Given a valid search and a serverInfo call that fails or lacks baseUrl
    root = _discovery_project(tmp_path, monkeypatch)

    def jira_client(command, *_arguments):
        """Return one issue; fail or return a malformed serverInfo."""
        if command != "get_server_info":
            return {"issues": [{"key": "TC-7"}]}
        if isinstance(server_info, Exception):
            raise server_info
        return server_info

    monkeypatch.setattr(pre_triage_security, "_jira_client", jira_client)

    # When the poller runs the discover command
    status = pre_triage_security.main(["discover", str(root)])

    # Then it exits 1 with an error and prints no issue list
    captured = capsys.readouterr()
    assert status == 1
    assert captured.out == ""
    assert captured.err.startswith("ERROR:")


@pytest.mark.parametrize("setup, message", [
    (lambda root, mp: (root / "CLAUDE.md").unlink(), "target project CLAUDE.md is required"),
    (lambda root, mp: (root / "CLAUDE.md").write_text("# Project Configuration\n"),
     "missing Jira Configuration heading"),
    (lambda root, mp: (root / "CLAUDE.md").write_text(
        _DISCOVERY_CLAUDE_MD.format(project_key="TC", issue_type_id="10016 OR x")),
     "Vulnerability issue type ID must be numeric"),
])
def test_discover_rejects_invalid_configuration(tmp_path, monkeypatch, capsys, setup, message):
    """Missing or invalid runner configuration fails before any Jira search."""
    # Given a broken configuration and a Jira client that must never be called
    root = _discovery_project(tmp_path, monkeypatch)
    setup(root, monkeypatch)
    jira = MagicMock()
    monkeypatch.setattr(pre_triage_security, "_jira_client", jira)

    # When the poller runs the discover command
    status = pre_triage_security.main(["discover", str(root)])

    # Then it exits 1 with the configuration error and searches nothing
    captured = capsys.readouterr()
    assert status == 1
    assert captured.out == ""
    assert "ERROR: {}".format(message) in captured.err
    jira.assert_not_called()


def _make_unreadable(path):
    """Remove read permission from the file at path."""
    path.chmod(0)


def _make_invalid_utf8(path):
    """Replace the file at path with bytes that are not valid UTF-8."""
    path.write_bytes(b"# Project Configuration\n\xff\xfe\n")


@pytest.mark.parametrize("command", [
    lambda root: ["discover", str(root)],
    lambda root: ["collect", "TC-42", str(root)],
    lambda root: ["parse-configuration", str(root / "CLAUDE.md")],
], ids=["discover", "collect", "parse-configuration"])
@pytest.mark.parametrize("corrupt", [_make_unreadable, _make_invalid_utf8],
                         ids=["unreadable", "invalid-utf8"])
def test_claude_md_read_failure_reports_error(tmp_path, monkeypatch, capsys, command, corrupt):
    """An unreadable or non-UTF-8 CLAUDE.md exits 1 with an ERROR diagnostic, not a traceback."""
    # Given a target CLAUDE.md that exists but cannot be read or decoded
    if corrupt is _make_unreadable and hasattr(os, "geteuid") and os.geteuid() == 0:
        pytest.skip("root bypasses file permission checks")
    root = _discovery_project(tmp_path, monkeypatch)
    monkeypatch.delenv("FULLSEND_RELEASE_DECISIONS", raising=False)
    corrupt(root / "CLAUDE.md")
    jira = MagicMock()
    monkeypatch.setattr(pre_triage_security, "_jira_client", jira)

    # When the command reads the configuration
    try:
        status = pre_triage_security.main(command(root))
    finally:
        (root / "CLAUDE.md").chmod(0o644)

    # Then it exits 1 with the read error on stderr, emits no stdout, and searches nothing
    captured = capsys.readouterr()
    assert status == 1
    assert captured.out == ""
    assert captured.err.startswith("ERROR: cannot read ")
    jira.assert_not_called()


@pytest.mark.parametrize("max_results", ["0", "-1"])
def test_discover_rejects_non_positive_cap(tmp_path, monkeypatch, capsys, max_results):
    """A non-positive --max-results is rejected instead of returning an empty list."""
    # Given a valid project and a non-positive cap
    root = _discovery_project(tmp_path, monkeypatch)
    monkeypatch.setattr(pre_triage_security, "_jira_client", MagicMock())

    # When the poller runs the discover command
    status = pre_triage_security.main(["discover", str(root), "--max-results", max_results])

    # Then it exits 1 with an error
    assert status == 1
    assert "ERROR: max_results must be a positive integer" in capsys.readouterr().err


_TRANSITIONS_CLAUDE_MD = """# Project Configuration

## Jira Configuration

- Project key: TC

## Security Configuration

### Product Lifecycle

- Product pages URL: https://example.com/lifecycle
- Jira version prefix: PRODUCT
- Vulnerability issue type ID: 10016
- Component label pattern: pscomponent:
{setting}
### Version Streams

| Stream | Konflux Release Repo | Local Path | Security Matrix Path |
|---|---|---|---|
| 1.0.x | release-repo | /repos/release | docs/matrix.md |

### Source Repositories

| Repository | URL | Deployment Context |
|---|---|---|
| component | https://github.com/org/component | upstream |
"""


@pytest.mark.parametrize("setting,expected", [
    ("", None),
    ("- Triage status transitions: {{triage-status-transitions}}\n", None),
    ("- Triage status transitions: enabled\n", True),
    ("- Triage status transitions: disabled\n", False),
    ("- Triage status transitions: Disabled\n", False),
])
def test_parse_security_configuration_reads_triage_status_transitions(setting, expected):
    """The optional transitions setting maps absent/enabled/disabled to the bundle's configuration."""
    # Given a Security Configuration with the setting absent, a placeholder, or a value
    claude_md = _TRANSITIONS_CLAUDE_MD.format(setting=setting)

    # When the runner parses the configuration
    configuration = pre_triage_security.parse_security_configuration(claude_md)

    # Then an absent setting leaves today's default and a value becomes a boolean
    assert configuration.get("status_transitions_enabled", "absent") == (
        "absent" if expected is None else expected)


@pytest.mark.parametrize("setting", [
    "- Triage status transitions: off\n",
    "- Triage status transitions:\n",
    "- Triage status transitions:   \n",
    "- Triage status transitions:\n- Embargo policy URL: https://example.com/embargo\n",
], ids=["unknown-value", "blank", "whitespace-only", "blank-before-another-setting"])
def test_parse_security_configuration_rejects_unknown_triage_status_transitions(setting):
    """A typo or a blank value in the transitions setting fails closed instead of silently picking a mode."""
    # Given a Security Configuration with an unrecognized or blank value
    claude_md = _TRANSITIONS_CLAUDE_MD.format(setting=setting)

    # When the runner parses it, then the value is rejected
    with pytest.raises(pre_triage_security.EvidenceError, match="Triage status transitions"):
        pre_triage_security.parse_security_configuration(claude_md)


@pytest.mark.parametrize("response", [{}, {"accountId": ""}, {"accountId": None}, []])
def test_runner_identity_requires_a_jira_account_id(monkeypatch, response):
    """Collection aborts when /myself does not yield the runner's accountId."""
    # Given a verify_identity response without a usable accountId
    monkeypatch.setattr(pre_triage_security, "_jira_client", lambda *_args: response)

    # When the runner resolves its identity, then collection fails closed
    with pytest.raises(pre_triage_security.EvidenceError):
        pre_triage_security._runner_identity()


def test_runner_identity_comes_from_verify_identity(monkeypatch):
    """The runner identity is the accountId Jira returns for the run's own credential."""
    # Given a Jira client that records commands
    commands = []

    def jira(command, *args):
        """Answer verify_identity with the Service Account's identity."""
        commands.append((command, args))
        return {"accountId": "sa-account", "displayName": "Service Account"}

    monkeypatch.setattr(pre_triage_security, "_jira_client", jira)

    # When the runner resolves its identity
    account_id = pre_triage_security._runner_identity()

    # Then it is taken from /myself (verify_identity), not from configuration
    assert account_id == "sa-account"
    assert commands == [("verify_identity", ())]


@requires_format_extra
@pytest.mark.parametrize("extra", [
    {},
    {"authorization": {"runner_account_id": "sa-account"}},
    {"configuration": {"status_transitions_enabled": False}},
    {"authorization": {"runner_account_id": "sa-account"},
     "configuration": {"status_transitions_enabled": True}},
])
def test_bundle_schema_accepts_bundles_with_and_without_runner_fields(extra):
    """Bundles validate with and without the optional runner identity and transitions fields."""
    # Given a complete bundle with or without the new optional fields
    bundle = _complete_bundle()
    for section, values in extra.items():
        bundle[section].update(values)

    # When the bundle is schema-validated, then it is accepted
    pre_triage_security.validate_bundle(bundle)


@requires_format_extra
@pytest.mark.parametrize("section,field,value", [
    ("authorization", "runner_account_id", ""),
    ("authorization", "runner_account_id", 42),
    ("configuration", "status_transitions_enabled", "disabled"),
])
def test_bundle_schema_rejects_malformed_runner_fields(section, field, value):
    """Malformed runner identity or transitions values cannot enter the bundle."""
    # Given a complete bundle with a malformed new field
    bundle = _complete_bundle()
    bundle[section][field] = value

    # When the bundle is schema-validated, then it is rejected
    with pytest.raises(pre_triage_security.EvidenceError, match="triage-security input validation failed"):
        pre_triage_security.validate_bundle(bundle)


def test_untriaged_jql_skips_issues_owned_by_someone_other_than_the_runner():
    """The poller query keeps unassigned and runner-assigned issues and skips human-owned ones."""
    # Given a valid Security Configuration
    configuration = {"project_key": "TC", "vulnerability_issue_type_id": "10016"}

    # When the poller's discovery query is built
    jql = pre_triage_security.untriaged_jql(configuration)

    # Then it is exactly the Discovery query plus the runner-ownership clause
    assert jql == (
        'project = "TC" AND issuetype = 10016 AND labels NOT IN (ai-cve-triaged) '
        'AND (assignee IS EMPTY OR assignee = currentUser()) '
        'ORDER BY status ASC, created DESC'
    )
