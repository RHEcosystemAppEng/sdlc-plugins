#!/usr/bin/env python3
"""Tests for jira-client.py markdown-to-ADF conversion.

Verifies that the markdown parser correctly handles:
- Fenced code blocks with blank lines
- Multi-paragraph list items
- Nested markdown structures
"""

import sys
import json
import os
import importlib.util

import pytest
from urllib.error import HTTPError, URLError
from urllib.request import Request

# Import jira-client.py dynamically (has hyphen in name)
script_dir = os.path.dirname(os.path.abspath(__file__))
jira_client_path = os.path.join(script_dir, 'jira-client.py')
spec = importlib.util.spec_from_file_location("jira_client", jira_client_path)
jira_client = importlib.util.module_from_spec(spec)
spec.loader.exec_module(jira_client)
markdown_to_adf = jira_client.markdown_to_adf
sanitize_adf = jira_client.sanitize_adf
get_versions = jira_client.get_versions
create_issue = jira_client.create_issue
search_jql = jira_client.search_jql
search_jql_all = jira_client.search_jql_all


def test_code_block_with_blank_lines():
    """Test that code blocks with blank lines are parsed correctly."""
    md = """Here is some code:

```python
def foo():
    print("first")

    print("second")
```

After the code block."""

    result = markdown_to_adf(md)

    # Should have 3 content nodes: paragraph, code block, paragraph
    assert len(result["content"]) == 3, f"Expected 3 nodes, got {len(result['content'])}"

    # Second node should be a code block
    code_node = result["content"][1]
    assert code_node["type"] == "codeBlock", f"Expected codeBlock, got {code_node['type']}"
    assert code_node["attrs"]["language"] == "python"

    # Code should contain the blank line
    code_text = code_node["content"][0]["text"]
    assert 'print("first")' in code_text
    assert 'print("second")' in code_text
    # Count newlines to verify blank line is preserved
    assert code_text.count('\n') >= 3, f"Expected at least 3 newlines in code, got {code_text.count(chr(10))}"

    print("✓ Code block with blank lines test passed")


def test_multi_paragraph_list_item():
    """Test that multi-paragraph list items are parsed correctly."""
    md = """- First item with paragraph.

  Second paragraph of first item.

- Second item"""

    result = markdown_to_adf(md)

    # Should parse as list followed by paragraph and another list
    # (Current implementation treats double-newline as block boundary,
    # so this will create separate blocks. This test documents current behavior.)
    assert len(result["content"]) >= 1, "Should have at least one content node"

    # First node should be a bullet list
    first_node = result["content"][0]
    assert first_node["type"] == "bulletList", f"Expected bulletList, got {first_node['type']}"

    print("✓ Multi-paragraph list item test passed")


def test_code_block_at_start():
    """Test code block at the very start of the document."""
    md = """```bash
echo "hello"
echo "world"
```"""

    result = markdown_to_adf(md)

    # Should have 1 code block
    assert len(result["content"]) == 1, f"Expected 1 node, got {len(result['content'])}"
    assert result["content"][0]["type"] == "codeBlock"

    print("✓ Code block at start test passed")


def test_code_block_without_language():
    """Test code block without language specifier."""
    md = """```
plain text

with blank line
```"""

    result = markdown_to_adf(md)

    # Should have 1 code block with default language
    assert len(result["content"]) == 1
    code_node = result["content"][0]
    assert code_node["type"] == "codeBlock"
    assert code_node["attrs"]["language"] == "text"

    # Should preserve blank line
    code_text = code_node["content"][0]["text"]
    assert "plain text" in code_text
    assert "with blank line" in code_text

    print("✓ Code block without language test passed")


def test_multiple_code_blocks():
    """Test multiple code blocks in sequence."""
    md = """First block:

```python
x = 1

y = 2
```

Second block:

```javascript
const a = 1;

const b = 2;
```"""

    result = markdown_to_adf(md)

    # Should have: paragraph, code, paragraph, code
    assert len(result["content"]) == 4, f"Expected 4 nodes, got {len(result['content'])}"
    assert result["content"][0]["type"] == "paragraph"
    assert result["content"][1]["type"] == "codeBlock"
    assert result["content"][1]["attrs"]["language"] == "python"
    assert result["content"][2]["type"] == "paragraph"
    assert result["content"][3]["type"] == "codeBlock"
    assert result["content"][3]["attrs"]["language"] == "javascript"

    print("✓ Multiple code blocks test passed")


def test_nested_structures():
    """Test nested markdown structures (lists with code)."""
    md = """## Implementation Notes

- Step 1: Do this
- Step 2: Run this code:

```bash
npm install
```

- Step 3: Verify"""

    result = markdown_to_adf(md)

    # Should have multiple nodes including heading, list, code, list
    assert len(result["content"]) >= 3, f"Expected at least 3 nodes, got {len(result['content'])}"

    # First should be heading (rendered as bold paragraph)
    assert result["content"][0]["type"] == "paragraph"

    # Should have a code block somewhere
    has_code_block = any(node["type"] == "codeBlock" for node in result["content"])
    assert has_code_block, "Expected to find a codeBlock node"

    print("✓ Nested structures test passed")


def test_horizontal_rule():
    """Test horizontal rules are parsed correctly."""
    md = """Before

---

After"""

    result = markdown_to_adf(md)

    # Should have: paragraph, rule, paragraph
    assert len(result["content"]) == 3
    assert result["content"][0]["type"] == "paragraph"
    assert result["content"][1]["type"] == "rule"
    assert result["content"][2]["type"] == "paragraph"

    print("✓ Horizontal rule test passed")


def test_sanitize_adf_converts_tasklist_to_bulletlist():
    """Verifies that taskList/taskItem nodes without localId are converted to bulletList/listItem."""
    # Given an ADF document with taskList/taskItem nodes missing localId
    doc = {
        "type": "doc",
        "version": 1,
        "content": [
            {
                "type": "taskList",
                "content": [
                    {
                        "type": "taskItem",
                        "attrs": {"state": "TODO"},
                        "content": [{"type": "text", "text": "First criterion"}]
                    },
                    {
                        "type": "taskItem",
                        "attrs": {"state": "TODO"},
                        "content": [{"type": "text", "text": "Second criterion"}]
                    }
                ]
            }
        ]
    }

    # When sanitizing the ADF
    result = sanitize_adf(doc)

    # Then taskList becomes bulletList and taskItems become listItems
    list_node = result["content"][0]
    assert list_node["type"] == "bulletList", f"Expected bulletList, got {list_node['type']}"
    assert "attrs" not in list_node, "bulletList should not have attrs"

    for item in list_node["content"]:
        assert item["type"] == "listItem", f"Expected listItem, got {item['type']}"
        assert "attrs" not in item, "listItem should not have attrs"

    assert list_node["content"][0]["content"][0]["text"] == "First criterion"
    assert list_node["content"][1]["content"][0]["text"] == "Second criterion"

    print("✓ sanitize_adf converts taskList to bulletList test passed")


def test_sanitize_adf_preserves_content():
    """Verifies that taskItem inner content (paragraph and text nodes) is preserved."""
    # Given a taskItem with nested paragraph content
    doc = {
        "type": "doc",
        "version": 1,
        "content": [
            {
                "type": "taskList",
                "content": [
                    {
                        "type": "taskItem",
                        "attrs": {"state": "TODO"},
                        "content": [
                            {
                                "type": "paragraph",
                                "content": [
                                    {"type": "text", "text": "Bold text", "marks": [{"type": "strong"}]},
                                    {"type": "text", "text": " and normal text"}
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    }

    # When sanitizing
    result = sanitize_adf(doc)

    # Then inner content is preserved
    item = result["content"][0]["content"][0]
    para = item["content"][0]
    assert para["type"] == "paragraph"
    assert para["content"][0]["text"] == "Bold text"
    assert para["content"][0]["marks"] == [{"type": "strong"}]
    assert para["content"][1]["text"] == " and normal text"

    print("✓ sanitize_adf preserves content test passed")


def test_sanitize_adf_handles_nested_tasklist():
    """Verifies that nested taskList inside other ADF containers is recursively sanitized."""
    # Given a taskList nested inside a panel
    doc = {
        "type": "doc",
        "version": 1,
        "content": [
            {
                "type": "panel",
                "attrs": {"panelType": "info"},
                "content": [
                    {
                        "type": "taskList",
                        "content": [
                            {
                                "type": "taskItem",
                                "attrs": {"state": "TODO"},
                                "content": [{"type": "text", "text": "Nested item"}]
                            }
                        ]
                    }
                ]
            }
        ]
    }

    # When sanitizing
    result = sanitize_adf(doc)

    # Then the nested taskList is also converted
    panel = result["content"][0]
    assert panel["type"] == "panel", "Panel should remain unchanged"
    nested_list = panel["content"][0]
    assert nested_list["type"] == "bulletList", f"Expected bulletList, got {nested_list['type']}"
    assert nested_list["content"][0]["type"] == "listItem"

    print("✓ sanitize_adf handles nested taskList test passed")


def test_sanitize_adf_noop_for_bulletlist():
    """Verifies that ADF with only bulletList/listItem passes through unchanged."""
    # Given an ADF document with standard bulletList
    doc = {
        "type": "doc",
        "version": 1,
        "content": [
            {
                "type": "bulletList",
                "content": [
                    {
                        "type": "listItem",
                        "content": [
                            {
                                "type": "paragraph",
                                "content": [{"type": "text", "text": "Already a bullet"}]
                            }
                        ]
                    }
                ]
            }
        ]
    }

    import copy
    original = copy.deepcopy(doc)

    # When sanitizing
    result = sanitize_adf(doc)

    # Then the document is unchanged
    assert result == original, "bulletList document should pass through unchanged"

    print("✓ sanitize_adf no-op for bulletList test passed")


def test_create_issue_adf_has_no_tasklist():
    """Verifies that create_issue() output ADF contains no taskList/taskItem nodes."""
    # Given markdown with checkbox-style items (the format that triggers the bug)
    md = "## Acceptance Criteria\n\n- [ ] First criterion\n- [ ] Second criterion"

    # When converting to ADF (same path as create_issue)
    adf = sanitize_adf(markdown_to_adf(md))

    # Then no taskList or taskItem nodes should exist anywhere in the tree
    def find_node_types(node):
        types = {node.get("type")}
        for child in node.get("content", []):
            if isinstance(child, dict):
                types.update(find_node_types(child))
        return types

    all_types = find_node_types(adf)
    assert "taskList" not in all_types, "ADF should not contain taskList nodes"
    assert "taskItem" not in all_types, "ADF should not contain taskItem nodes"

    print("✓ create_issue ADF has no taskList test passed")


def test_get_versions_unreleased_only_filters_correctly():
    """Verifies that get_versions with unreleased_only filters out released and archived versions."""
    # Given a list of versions with mixed released/archived states
    all_versions = [
        {"id": "1", "name": "1.0.0", "released": True, "archived": False},
        {"id": "2", "name": "1.1.0", "released": False, "archived": False},
        {"id": "3", "name": "0.9.0", "released": True, "archived": True},
        {"id": "4", "name": "2.0.0", "released": False, "archived": False},
        {"id": "5", "name": "1.2.0", "released": False, "archived": True},
    ]

    original_make_request = jira_client.make_request
    jira_client.make_request = lambda method, endpoint, data=None: all_versions
    try:
        # When calling get_versions with unreleased_only=True
        filtered = get_versions("TEST", unreleased_only=True)

        # Then only non-released, non-archived versions remain
        assert len(filtered) == 2, f"Expected 2 versions, got {len(filtered)}"
        assert filtered[0]["name"] == "1.1.0"
        assert filtered[1]["name"] == "2.0.0"

        # When calling with unreleased_only=False, no filtering happens
        unfiltered = get_versions("TEST", unreleased_only=False)
        assert len(unfiltered) == 5, f"Expected 5 versions, got {len(unfiltered)}"
    finally:
        jira_client.make_request = original_make_request

    print("✓ get_versions unreleased_only filter test passed")


def test_search_jql_posts_fields_as_array():
    """search_jql must POST to search/jql with fields as a JSON array.

    Regression guard: the enhanced endpoint replaced /rest/api/3/search (410
    Gone). Passing fields as a URL-encoded comma string (GET) made the endpoint
    return issues without the requested custom fields; POST with a fields array
    avoids that. Also asserts the legacy startAt offset is gone.
    """
    captured = {}
    original_make_request = jira_client.make_request

    def fake_make_request(method, endpoint, data=None):
        captured["method"] = method
        captured["endpoint"] = endpoint
        captured["data"] = data
        return {"issues": [], "isLast": True}

    jira_client.make_request = fake_make_request
    try:
        search_jql(
            'cf[10875] ~ "https://example/pull/1"',
            fields="status,labels,customfield_10875",
            max_results=50,
        )
        assert captured["method"] == "POST", captured["method"]
        assert captured["endpoint"] == "search/jql", captured["endpoint"]
        assert captured["data"]["fields"] == [
            "status", "labels", "customfield_10875",
        ], captured["data"]["fields"]
        assert captured["data"]["jql"] == 'cf[10875] ~ "https://example/pull/1"'
        assert captured["data"]["maxResults"] == 50
        assert "startAt" not in captured["data"]
        assert "nextPageToken" not in captured["data"]  # omitted on first page
    finally:
        jira_client.make_request = original_make_request

    print("✓ search_jql posts fields as array test passed")


def test_search_jql_all_collects_issues_beyond_first_page():
    """search_jql_all follows nextPageToken so an exact match on a later page is
    not dropped (the TC-6233 false ADR-0072 skip). Two pages, 60 issues total;
    the exact PR match sits on page 2 (index 55, beyond the first 50).
    """
    page1 = {
        "issues": [{"key": f"TC-{i}"} for i in range(50)],
        "nextPageToken": "PAGE2",
    }
    # Page 2 carries the exact match beyond the first 50 recall results; the last
    # page omits nextPageToken, which is the loop's stop condition.
    page2 = {"issues": [{"key": f"TC-{i}"} for i in range(50, 60)]}
    pages = [page1, page2]
    calls = []
    original_make_request = jira_client.make_request

    def fake_make_request(method, endpoint, data=None):
        calls.append({"method": method, "endpoint": endpoint, "data": data})
        return pages[len(calls) - 1]

    jira_client.make_request = fake_make_request
    try:
        result = search_jql_all('cf[10875] ~ "https://example/pull/1"')
        # All 60 issues aggregated, including the beyond-page-1 exact match
        assert len(result["issues"]) == 60, len(result["issues"])
        assert {"key": "TC-55"} in result["issues"]
        assert result["isLast"] is True
        assert "nextPageToken" not in result
        # Exactly two POSTs; page 1 omits the cursor, page 2 sends PAGE2
        assert len(calls) == 2, calls
        assert calls[0]["endpoint"] == "search/jql"
        assert "nextPageToken" not in calls[0]["data"]
        assert calls[1]["data"]["nextPageToken"] == "PAGE2"
    finally:
        jira_client.make_request = original_make_request

    print("✓ search_jql_all collects issues beyond first page test passed")


def test_search_jql_all_single_page_stops_without_token():
    """A response without nextPageToken ends pagination after one request."""
    calls = []
    original_make_request = jira_client.make_request

    def fake_make_request(method, endpoint, data=None):
        calls.append(endpoint)
        return {"issues": [{"key": "TC-1"}], "isLast": True}

    jira_client.make_request = fake_make_request
    try:
        result = search_jql_all('cf[10875] ~ "x"')
        assert result["issues"] == [{"key": "TC-1"}]
        assert len(calls) == 1, calls
    finally:
        jira_client.make_request = original_make_request

    print("✓ search_jql_all single page test passed")


def test_search_jql_all_fails_loud_on_runaway_pagination():
    """A server that never stops returning a cursor must fail loud (exit 1), not
    loop forever or silently truncate (CONVENTIONS.md §Error Handling).
    """
    original_make_request = jira_client.make_request

    def fake_make_request(method, endpoint, data=None):
        return {"issues": [{"key": "TC-x"}], "nextPageToken": "ALWAYS"}

    jira_client.make_request = fake_make_request
    try:
        raised = False
        try:
            search_jql_all('cf[10875] ~ "x"', max_pages=3)
        except SystemExit as e:
            raised = True
            assert e.code == 1, e.code
        assert raised, "expected SystemExit on runaway pagination"
    finally:
        jira_client.make_request = original_make_request

    print("✓ search_jql_all runaway-pagination guard test passed")


def test_create_issue_priority_field_mapping():
    """Verifies that create_issue maps priority parameter to correct Jira field structure."""
    captured = {}
    original_make_request = jira_client.make_request

    def fake_make_request(method, endpoint, data=None):
        captured["data"] = data
        return {"key": "TEST-1", "id": "1"}

    jira_client.make_request = fake_make_request
    try:
        # When creating an issue with a priority
        create_issue("TC", "Test", "desc", "Task", priority="Major")

        # Then the priority field is correctly mapped
        assert captured["data"]["fields"]["priority"] == {"name": "Major"}
    finally:
        jira_client.make_request = original_make_request

    print("✓ create_issue priority field mapping test passed")


def test_create_issue_fix_versions_field_mapping():
    """Verifies that create_issue maps fix_versions list to correct Jira fixVersions array."""
    captured = {}
    original_make_request = jira_client.make_request

    def fake_make_request(method, endpoint, data=None):
        captured["data"] = data
        return {"key": "TEST-1", "id": "1"}

    jira_client.make_request = fake_make_request
    try:
        # When creating an issue with fix_versions
        create_issue("TC", "Test", "desc", "Task", fix_versions=["RHTPA 1.5.0", "RHTPA 1.6.0"])

        # Then each version is wrapped in a name object
        fv = captured["data"]["fields"]["fixVersions"]
        assert len(fv) == 2, f"Expected 2 fixVersions, got {len(fv)}"
        assert fv[0] == {"name": "RHTPA 1.5.0"}
        assert fv[1] == {"name": "RHTPA 1.6.0"}
    finally:
        jira_client.make_request = original_make_request

    print("✓ create_issue fix_versions field mapping test passed")


def test_create_issue_omits_priority_when_none():
    """Verifies that create_issue omits priority field when not provided."""
    captured = {}
    original_make_request = jira_client.make_request

    def fake_make_request(method, endpoint, data=None):
        captured["data"] = data
        return {"key": "TEST-1", "id": "1"}

    jira_client.make_request = fake_make_request
    try:
        create_issue("TC", "Test", "desc", "Task")
        assert "priority" not in captured["data"]["fields"]
    finally:
        jira_client.make_request = original_make_request

    print("✓ create_issue omits priority when None test passed")


def test_create_issue_omits_fix_versions_when_none():
    """Verifies that create_issue omits fixVersions field when not provided."""
    captured = {}
    original_make_request = jira_client.make_request

    def fake_make_request(method, endpoint, data=None):
        captured["data"] = data
        return {"key": "TEST-1", "id": "1"}

    jira_client.make_request = fake_make_request
    try:
        create_issue("TC", "Test", "desc", "Task")
        assert "fixVersions" not in captured["data"]["fields"]
    finally:
        jira_client.make_request = original_make_request

    print("✓ create_issue omits fix_versions when None test passed")


def test_create_issue_all_optional_fields_together():
    """Verifies that create_issue correctly merges all optional fields into the payload."""
    captured = {}
    original_make_request = jira_client.make_request

    def fake_make_request(method, endpoint, data=None):
        captured["data"] = data
        return {"key": "TEST-1", "id": "1"}

    jira_client.make_request = fake_make_request
    try:
        # When creating an issue with all optional fields
        create_issue(
            "TC", "Test", "desc", "Task",
            labels=["ai-generated-jira", "feature"],
            assignee_id="user-123",
            priority="Major",
            fix_versions=["1.5.0", "1.6.0"],
            custom_fields={"customfield_10010": "value"},
        )

        # Then all fields are present and correctly structured
        fields = captured["data"]["fields"]
        assert fields["labels"] == ["ai-generated-jira", "feature"]
        assert fields["assignee"] == {"id": "user-123"}
        assert fields["priority"] == {"name": "Major"}
        assert fields["fixVersions"] == [{"name": "1.5.0"}, {"name": "1.6.0"}]
        assert fields["customfield_10010"] == "value"
    finally:
        jira_client.make_request = original_make_request

    print("✓ create_issue all optional fields together test passed")


def test_create_issue_security_level_mapping():
    """Verifies that create_issue posts an inherited security level as its id."""
    captured = {}
    original_make_request = jira_client.make_request

    def fake_make_request(method, endpoint, data=None):
        captured["data"] = data
        return {"key": "TEST-1", "id": "1"}

    jira_client.make_request = fake_make_request
    try:
        # When creating an issue at the parent vulnerability's security level
        create_issue("TC", "Test", "desc", "Task",
                     security={"id": "10034", "name": "Red Hat Employee"})

        # Then the payload carries only the level id, as the Jira field expects
        assert captured["data"]["fields"]["security"] == {"id": "10034"}
    finally:
        jira_client.make_request = original_make_request

    print("✓ create_issue security level mapping test passed")


def test_create_issue_security_accepts_bare_level_id():
    """Verifies that a bare level id is serialized the same way as an object."""
    captured = {}
    original_make_request = jira_client.make_request

    def fake_make_request(method, endpoint, data=None):
        captured["data"] = data
        return {"key": "TEST-1", "id": "1"}

    jira_client.make_request = fake_make_request
    try:
        # When creating an issue with a numeric level id
        create_issue("TC", "Test", "desc", "Task", security=10034)

        # Then it is normalized to Jira's string id form
        assert captured["data"]["fields"]["security"] == {"id": "10034"}
    finally:
        jira_client.make_request = original_make_request

    print("✓ create_issue bare security level id test passed")


def test_create_issue_omits_security_when_none():
    """Verifies that create_issue omits the security field when no level is given."""
    captured = {}
    original_make_request = jira_client.make_request

    def fake_make_request(method, endpoint, data=None):
        captured["data"] = data
        return {"key": "TEST-1", "id": "1"}

    jira_client.make_request = fake_make_request
    try:
        # When the parent vulnerability is unprotected
        create_issue("TC", "Test", "desc", "Task")

        # Then the payload has no security key, so Jira applies no level
        assert "security" not in captured["data"]["fields"]
    finally:
        jira_client.make_request = original_make_request

    print("✓ create_issue omits security when None test passed")


def test_create_issue_fails_fast_on_invalid_security():
    """Verifies that a malformed security level exits non-zero without a request."""
    called = {"made": False}
    original_make_request = jira_client.make_request

    def fake_make_request(method, endpoint, data=None):
        called["made"] = True
        return {"key": "TEST-1", "id": "1"}

    jira_client.make_request = fake_make_request
    try:
        # When the supplied level has no usable id
        exit_code = None
        try:
            create_issue("TC", "Test", "desc", "Task", security={"name": "Red Hat Employee"})
            raised = False
        except SystemExit as e:
            raised = True
            exit_code = e.code

        # Then it fails fast rather than silently creating an unprotected issue
        assert raised, "Expected create_issue to fail fast (SystemExit) on an invalid security level"
        assert exit_code == 1, f"Expected exit code 1, got {exit_code}"
        assert not called["made"], "Expected no HTTP request to be issued"
    finally:
        jira_client.make_request = original_make_request

    print("✓ create_issue fails fast on invalid security level test passed")


def test_create_issue_fix_versions_filters_empty_names():
    """Verifies that create_issue filters out empty version names from fixVersions."""
    captured = {}
    original_make_request = jira_client.make_request

    def fake_make_request(method, endpoint, data=None):
        captured["data"] = data
        return {"key": "TEST-1", "id": "1"}

    jira_client.make_request = fake_make_request
    try:
        # When creating an issue with empty version names mixed in
        create_issue("TC", "Test", "desc", "Task", fix_versions=["1.0", "", "2.0"])

        # Then empty names are filtered out
        fv = captured["data"]["fields"]["fixVersions"]
        assert len(fv) == 2, f"Expected 2 fixVersions (empty filtered), got {len(fv)}"
        assert fv[0] == {"name": "1.0"}
        assert fv[1] == {"name": "2.0"}
    finally:
        jira_client.make_request = original_make_request

    print("✓ create_issue fix_versions filters empty names test passed")


def test_create_issue_merges_unrelated_custom_fields_with_security():
    """Verifies that unrelated custom fields still merge alongside the validated level."""
    captured = {}
    original_make_request = jira_client.make_request

    def fake_make_request(method, endpoint, data=None):
        captured["data"] = data
        return {"key": "TEST-1", "id": "1"}

    jira_client.make_request = fake_make_request
    try:
        # When creating an issue with a level and an unrelated custom field
        create_issue("TC", "Test", "desc", "Task",
                     security={"id": "10034", "name": "Red Hat Employee"},
                     custom_fields={"customfield_10010": "value"})

        # Then both the level and the custom field reach the payload
        fields = captured["data"]["fields"]
        assert fields["security"] == {"id": "10034"}
        assert fields["customfield_10010"] == "value"
    finally:
        jira_client.make_request = original_make_request

    print("✓ create_issue merges unrelated custom fields with security test passed")


@pytest.mark.parametrize("conflicting", [
    {"security": {"id": "10038"}},
    {"security": None},
])
def test_create_issue_rejects_custom_fields_security_conflict(conflicting):
    """Verifies a custom_fields security key cannot override the validated level."""
    called = {"made": False}
    original_make_request = jira_client.make_request

    def fake_make_request(method, endpoint, data=None):
        called["made"] = True
        return {"key": "TEST-1", "id": "1"}

    jira_client.make_request = fake_make_request
    try:
        # When both the validated argument and a generic security key are supplied
        exit_code = None
        try:
            create_issue("TC", "Test", "desc", "Task",
                         security={"id": "10034", "name": "Red Hat Employee"},
                         custom_fields=conflicting)
            raised = False
        except SystemExit as e:
            raised = True
            exit_code = e.code

        # Then it fails fast instead of letting the merge replace or drop the level
        assert raised, "Expected create_issue to fail fast on a conflicting security key"
        assert exit_code == 1, f"Expected exit code 1, got {exit_code}"
        assert not called["made"], "Expected no HTTP request to be issued"
    finally:
        jira_client.make_request = original_make_request

    print("✓ create_issue rejects custom_fields security conflict test passed")


def test_create_issue_fails_fast_on_empty_issue_type():
    """Verifies create_issue with an empty issue_type fails fast without issuing a request."""
    called = {"made": False}
    original_make_request = jira_client.make_request

    def fake_make_request(method, endpoint, data=None):
        called["made"] = True
        return {"key": "TEST-1", "id": "1"}

    jira_client.make_request = fake_make_request
    try:
        # When creating an issue with an empty issue_type
        exit_code = None
        try:
            create_issue("TC", "Test", "desc", "")
            raised = False
        except SystemExit as e:
            raised = True
            exit_code = e.code

        # Then it fails fast (SystemExit 1) and issues no HTTP request
        assert raised, "Expected create_issue to fail fast (SystemExit) on empty issue_type"
        assert exit_code == 1, f"Expected exit code 1, got {exit_code}"
        assert not called["made"], "Expected no HTTP request to be issued"
    finally:
        jira_client.make_request = original_make_request

    print("✓ create_issue fails fast on empty issue_type test passed")


_SITE_URL = "https://redhat.atlassian.net"
_GATEWAY_URL = "https://api.atlassian.com/ex/jira/2b9e35e3-6bd3-4cec-b838-f4249ee02432"


class _FakeResponse:
    """Minimal urlopen() context-manager response returning a JSON body."""

    def __init__(self, body):
        self._body = json.dumps(body).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def read(self):
        return self._body


@pytest.mark.parametrize("email, expected_auth", [
    (None, "Bearer s3cr3t-token"),
    ("", "Bearer s3cr3t-token"),
    ("me@example.com", "Basic bWVAZXhhbXBsZS5jb206czNjcjN0LXRva2Vu"),
])
def test_make_request_auth_scheme_follows_jira_email(monkeypatch, email, expected_auth):
    """make_request sends Bearer when JIRA_EMAIL is unset or empty, and Basic email:token when set."""
    # Given a gateway REST base, a token, and JIRA_EMAIL unset, empty, or set
    monkeypatch.setenv("JIRA_SERVER_URL", _GATEWAY_URL + "/")
    monkeypatch.setenv("JIRA_API_TOKEN", "s3cr3t-token")
    if email is None:
        monkeypatch.delenv("JIRA_EMAIL", raising=False)
    else:
        monkeypatch.setenv("JIRA_EMAIL", email)
    captured = []

    def fake_urlopen(request):
        captured.append(request)
        return _FakeResponse({"accountId": "abc"})

    monkeypatch.setattr(jira_client, "urlopen", fake_urlopen)

    # When a command issues a request
    result = jira_client.get_user_info()

    # Then the request targets the gateway with the expected Authorization scheme
    assert result == {"accountId": "abc"}
    assert captured[0].full_url == _GATEWAY_URL + "/rest/api/3/myself"
    assert captured[0].get_header("Authorization") == expected_auth


def test_get_credentials_requires_server_url_and_token_only(monkeypatch, capsys):
    """Missing JIRA_SERVER_URL/JIRA_API_TOKEN abort; a missing JIRA_EMAIL is not reported."""
    # Given no Jira variables at all
    for key in ("JIRA_SERVER_URL", "JIRA_EMAIL", "JIRA_API_TOKEN"):
        monkeypatch.delenv(key, raising=False)

    # When reading credentials
    with pytest.raises(SystemExit) as excinfo:
        jira_client.get_credentials()

    # Then it exits 1 naming only the two required variables
    err = capsys.readouterr().err
    assert excinfo.value.code == 1
    assert "Missing credentials: JIRA_SERVER_URL, JIRA_API_TOKEN" in err
    assert "JIRA_EMAIL" not in err


def test_get_server_info_is_cached_per_process(monkeypatch):
    """serverInfo is requested once; later calls and browse links reuse the cached response."""
    # Given an empty cache and a Jira that reports the site baseUrl
    monkeypatch.setattr(jira_client, "_SERVER_INFO_CACHE", None)
    requests = []

    def fake_make_request(method, endpoint, data=None):
        requests.append((method, endpoint))
        return {"baseUrl": _SITE_URL, "deploymentType": "Cloud"}

    monkeypatch.setattr(jira_client, "make_request", fake_make_request)

    # When fetching serverInfo twice and building a browse link
    first = jira_client.get_server_info()
    second = jira_client.get_server_info()
    link = jira_client.browse_url("TC-1")

    # Then exactly one GET serverInfo was issued and every caller saw the same data
    assert requests == [("GET", "serverInfo")]
    assert first == second == {"baseUrl": _SITE_URL, "deploymentType": "Cloud"}
    assert link == _SITE_URL + "/browse/TC-1"


@pytest.mark.parametrize("response", [{}, {"baseUrl": ""}, {"baseUrl": None}, []])
def test_get_server_info_without_base_url_exits(monkeypatch, capsys, response):
    """A serverInfo response without a usable baseUrl aborts and is not cached."""
    # Given a Jira whose serverInfo lacks baseUrl
    monkeypatch.setattr(jira_client, "_SERVER_INFO_CACHE", None)
    monkeypatch.setattr(jira_client, "make_request", lambda *_args, **_kwargs: response)

    # When fetching serverInfo
    with pytest.raises(SystemExit) as excinfo:
        jira_client.get_server_info()

    # Then it exits 1 with a clear error and leaves the cache empty
    assert excinfo.value.code == 1
    assert "serverInfo response has no baseUrl" in capsys.readouterr().err
    assert jira_client._SERVER_INFO_CACHE is None


def test_get_server_info_request_failure_raises(monkeypatch):
    """A failed serverInfo request propagates SystemExit rather than falling back to JIRA_SERVER_URL."""
    # Given a reachable REST base but a failing serverInfo request
    monkeypatch.setenv("JIRA_SERVER_URL", _SITE_URL)
    monkeypatch.setattr(jira_client, "_SERVER_INFO_CACHE", None)

    def failing_make_request(method, endpoint, data=None):
        raise SystemExit(1)

    monkeypatch.setattr(jira_client, "make_request", failing_make_request)

    # When building a browse link
    with pytest.raises(SystemExit) as excinfo:
        jira_client.browse_url("TC-1")

    # Then the failure propagates
    assert excinfo.value.code == 1


@pytest.mark.parametrize("server_url", [_SITE_URL, _GATEWAY_URL])
def test_browse_url_uses_site_base_for_site_and_gateway(monkeypatch, server_url):
    """browse_url emits a site link whether JIRA_SERVER_URL is the site or the gateway."""
    # Given a REST base (site or gateway) whose serverInfo reports the site with a trailing slash
    monkeypatch.setenv("JIRA_SERVER_URL", server_url)
    monkeypatch.setenv("JIRA_API_TOKEN", "t")
    monkeypatch.delenv("JIRA_EMAIL", raising=False)
    monkeypatch.setattr(jira_client, "_SERVER_INFO_CACHE", None)
    captured = []

    def fake_urlopen(request):
        captured.append(request.full_url)
        return _FakeResponse({"baseUrl": _SITE_URL + "/"})

    monkeypatch.setattr(jira_client, "urlopen", fake_urlopen)

    # When building a browse link
    link = jira_client.browse_url("TC-6191")

    # Then serverInfo was read through the REST base and the link is on the site
    assert captured == [server_url + "/rest/api/3/serverInfo"]
    assert link == _SITE_URL + "/browse/TC-6191"


@pytest.mark.parametrize("user", [{}, {"accountId": ""}, {"accountId": None}, []])
def test_verify_identity_without_account_id_exits(monkeypatch, capsys, user):
    """verify_identity aborts when /myself resolves no accountId (anonymous or unresolved principal)."""
    # Given a /myself response with no usable accountId
    monkeypatch.setattr(jira_client, "make_request", lambda *_args, **_kwargs: user)

    # When verifying identity
    with pytest.raises(SystemExit) as excinfo:
        jira_client.verify_identity()

    # Then it exits 1 with a clear error
    assert excinfo.value.code == 1
    assert "Jira identity could not be verified" in capsys.readouterr().err


def test_verify_identity_returns_resolved_user(monkeypatch):
    """verify_identity returns the /myself user when it carries an accountId."""
    # Given a /myself response for a real principal
    requests = []

    def fake_make_request(method, endpoint, data=None):
        requests.append((method, endpoint))
        return {"accountId": "sa-123", "displayName": "tpa-fullsend-jira-sa"}

    monkeypatch.setattr(jira_client, "make_request", fake_make_request)

    # When verifying identity
    user = jira_client.verify_identity()

    # Then the user is returned after one GET myself
    assert user == {"accountId": "sa-123", "displayName": "tpa-fullsend-jira-sa"}
    assert requests == [("GET", "myself")]


@pytest.mark.parametrize("response", [
    {"permissions": {"BROWSE_PROJECTS": {"havePermission": False}}},
    {"permissions": {"BROWSE_PROJECTS": {}}},
    {"permissions": {}},
    {},
    [],
])
def test_verify_project_access_without_browse_permission_exits(monkeypatch, capsys, response):
    """verify_project_access aborts unless BROWSE_PROJECTS.havePermission is exactly true."""
    # Given a mypermissions response that does not grant Browse Projects
    monkeypatch.setattr(jira_client, "make_request", lambda *_args, **_kwargs: response)

    # When verifying project access
    with pytest.raises(SystemExit) as excinfo:
        jira_client.verify_project_access("TC")

    # Then it exits 1 naming the project
    assert excinfo.value.code == 1
    assert "cannot browse project TC" in capsys.readouterr().err


def test_verify_project_access_queries_browse_permission(monkeypatch):
    """verify_project_access requests BROWSE_PROJECTS for the URL-encoded project key and returns the grant."""
    # Given a mypermissions response granting Browse Projects
    granted = {"permissions": {"BROWSE_PROJECTS": {"havePermission": True}}}
    requests = []

    def fake_make_request(method, endpoint, data=None):
        requests.append((method, endpoint))
        return granted

    monkeypatch.setattr(jira_client, "make_request", fake_make_request)

    # When verifying access to a project key needing encoding
    result = jira_client.verify_project_access("T C")

    # Then the query names the project and permission, and the grant is returned
    assert result == granted
    assert requests == [("GET", "mypermissions?projectKey=T+C&permissions=BROWSE_PROJECTS")]


def test_get_remote_links_strict_preserves_an_empty_object(monkeypatch):
    """Strict mode returns the raw payload so callers can reject a malformed fetch."""
    # Given the remotelink endpoint answered with an empty object body
    monkeypatch.setattr(jira_client, "make_request", lambda method, endpoint, data=None: {})

    # When fetching strict remote links
    # Then the empty object is preserved instead of being coerced to []
    assert jira_client.get_remote_links("TC-1", strict=True) == {}


def test_get_remote_links_default_coerces_a_falsey_response(monkeypatch):
    """The default mode keeps the falsey-to-[] coercion other callers rely on."""
    # Given the remotelink endpoint answered with an empty object body
    monkeypatch.setattr(jira_client, "make_request", lambda method, endpoint, data=None: {})

    # When fetching remote links in the default mode
    # Then the historical empty-list result is unchanged
    assert jira_client.get_remote_links("TC-1") == []


class _NoSleep:
    """Stand-in for the time module: makes retry backoff instant."""

    @staticmethod
    def sleep(_seconds):
        return None


class _swap:
    """Minimal attribute-swap context manager (no pytest fixtures needed)."""

    def __init__(self, **attrs):
        self._attrs = attrs

    def __enter__(self):
        self._original = {key: getattr(jira_client, key) for key in self._attrs}
        for key, value in self._attrs.items():
            setattr(jira_client, key, value)

    def __exit__(self, *_exc):
        for key, value in self._original.items():
            setattr(jira_client, key, value)
        return False


def _with_env(env, fn):
    """Run fn with the given env vars set, restoring os.environ afterwards."""
    original = {key: os.environ.get(key) for key in env}
    os.environ.update(env)
    try:
        return fn()
    finally:
        for key, value in original.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def test_read_with_retry_succeeds_after_transient_failures():
    """Connection-level URLError is retried until the body is read."""
    attempts = []

    def flaky_urlopen(request):
        attempts.append(request)
        if len(attempts) < 3:
            raise URLError("Connection refused")
        return _FakeResponse({"ok": True})

    def call():
        with _swap(urlopen=flaky_urlopen):
            return jira_client._read_with_retry(Request("https://example.invalid/"))

    result = _with_env({"JIRA_SERVER_URL": "https://example.invalid", "JIRA_API_TOKEN": "token"}, call)
    assert json.loads(result) == {"ok": True}
    assert len(attempts) == 3


def test_read_with_retry_gives_up_after_bounded_attempts():
    """Persistent connection failures raise after CONNECT_ATTEMPTS tries."""
    attempts = []

    def dead_urlopen(_request):
        attempts.append(1)
        raise URLError("Connection refused")

    def call():
        with _swap(urlopen=dead_urlopen, time=_NoSleep):
            return jira_client._read_with_retry(Request("https://example.invalid/"))

    try:
        _with_env({"JIRA_SERVER_URL": "https://example.invalid", "JIRA_API_TOKEN": "token"}, call)
        assert False, "expected URLError"
    except URLError:
        pass
    assert len(attempts) == jira_client.CONNECT_ATTEMPTS


def test_read_with_retry_does_not_retry_http_errors():
    """HTTP errors (4xx/5xx) propagate immediately without retrying."""
    attempts = []

    def http_error_urlopen(_request):
        attempts.append(1)
        raise HTTPError("https://example.invalid/", 429, "Too Many Requests", {}, None)

    def call():
        with _swap(urlopen=http_error_urlopen):
            return jira_client._read_with_retry(Request("https://example.invalid/"))

    try:
        _with_env({"JIRA_SERVER_URL": "https://example.invalid", "JIRA_API_TOKEN": "token"}, call)
        assert False, "expected HTTPError"
    except HTTPError:
        pass
    assert len(attempts) == 1


def test_is_retryable_scopes_to_idempotent_methods_and_search():
    """Write POSTs are never retried; GET/HEAD/PUT/DELETE and search/jql are."""
    assert jira_client._is_retryable("GET", "issue/TC-1")
    assert jira_client._is_retryable("HEAD", "serverInfo")
    assert jira_client._is_retryable("PUT", "issue/TC-1")
    assert jira_client._is_retryable("DELETE", "issueLink/1")
    assert jira_client._is_retryable("POST", "search/jql")
    assert not jira_client._is_retryable("POST", "issue")
    assert not jira_client._is_retryable("POST", "issue/TC-1/comment")
    assert not jira_client._is_retryable("POST", "issue/TC-1/transitions")
    assert not jira_client._is_retryable("POST", "issueLink")


def test_write_post_is_not_retried_after_connection_failure():
    """A write POST fails fast without duplicating the action."""
    attempts = []

    def dead_urlopen(_request):
        attempts.append(1)
        raise URLError("Connection refused")

    def run():
        with _swap(urlopen=dead_urlopen, time=_NoSleep):
            try:
                jira_client.make_request("POST", "issue", {"fields": {}})
                return False
            except SystemExit:
                return True

    assert _with_env({"JIRA_SERVER_URL": "https://example.invalid", "JIRA_API_TOKEN": "token"}, run)
    assert len(attempts) == 1


def test_search_jql_is_retried_after_connection_failure():
    """The read-only search POST is retried on connection drops."""
    attempts = []

    def flaky_urlopen(_request):
        attempts.append(1)
        if len(attempts) < 3:
            raise URLError("Connection refused")
        return _FakeResponse({"issues": [{"key": "TC-1"}], "nextPageToken": None})

    def run():
        with _swap(urlopen=flaky_urlopen, time=_NoSleep):
            return jira_client.search_jql("project = TC")

    result = _with_env({"JIRA_SERVER_URL": "https://example.invalid", "JIRA_API_TOKEN": "token"}, run)
    assert isinstance(result, dict)
    assert len(attempts) == 3


def run_all_tests():
    """Run all tests and report results."""
    tests = [
        test_code_block_with_blank_lines,
        test_multi_paragraph_list_item,
        test_code_block_at_start,
        test_code_block_without_language,
        test_multiple_code_blocks,
        test_nested_structures,
        test_horizontal_rule,
        test_sanitize_adf_converts_tasklist_to_bulletlist,
        test_sanitize_adf_preserves_content,
        test_sanitize_adf_handles_nested_tasklist,
        test_sanitize_adf_noop_for_bulletlist,
        test_create_issue_adf_has_no_tasklist,
        test_get_versions_unreleased_only_filters_correctly,
        test_create_issue_priority_field_mapping,
        test_create_issue_fix_versions_field_mapping,
        test_create_issue_omits_priority_when_none,
        test_create_issue_omits_fix_versions_when_none,
        test_create_issue_all_optional_fields_together,
        test_create_issue_fix_versions_filters_empty_names,
        test_create_issue_fails_fast_on_empty_issue_type,
        test_read_with_retry_succeeds_after_transient_failures,
        test_read_with_retry_gives_up_after_bounded_attempts,
        test_read_with_retry_does_not_retry_http_errors,
        test_is_retryable_scopes_to_idempotent_methods_and_search,
        test_write_post_is_not_retried_after_connection_failure,
        test_search_jql_is_retried_after_connection_failure,
    ]

    failed = []

    for test in tests:
        try:
            test()
        except AssertionError as e:
            print(f"✗ {test.__name__} failed: {e}")
            failed.append(test.__name__)
        except Exception as e:
            print(f"✗ {test.__name__} error: {e}")
            failed.append(test.__name__)

    print(f"\n{'='*60}")
    if failed:
        print(f"FAILED: {len(failed)} test(s) failed:")
        for name in failed:
            print(f"  - {name}")
        sys.exit(1)
    else:
        print(f"SUCCESS: All {len(tests)} tests passed!")
        sys.exit(0)


if __name__ == '__main__':
    run_all_tests()
