#!/usr/bin/env python3
"""Tests for sha256-digest.py and the description-digest protocol contract.

The script is shipped inside the plugin (`plugins/sdlc-workflow/scripts/`) because
plan-feature, triage-bug, implement-task and triage-security all invoke it through
`${CLAUDE_PLUGIN_ROOT}/scripts/sha256-digest.py`. It previously lived at the
repository root, where plugin installs and the eval sandboxes could not find it.
"""

import hashlib
import importlib.util
import json
import os
import subprocess
import sys

import pytest

script_dir = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(script_dir, "sha256-digest.py")

spec = importlib.util.spec_from_file_location("sha256_digest", SCRIPT)
sha256_digest = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sha256_digest)

HEX = "0123456789abcdef"


def _run(*args, stdin=None):
    return subprocess.run(
        [sys.executable, SCRIPT, *args],
        input=stdin,
        capture_output=True,
        text=True,
    )


def test_adf_digest_hashes_compact_reserialization():
    raw = '{\n  "type": "doc",\n  "version": 1\n}\n'
    expected = hashlib.sha256(
        json.dumps(json.loads(raw), separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    assert sha256_digest.compute_adf_digest(raw) == expected


def test_adf_digest_is_insensitive_to_json_whitespace():
    compact = '{"a":1,"b":[2,3]}'
    pretty = '{\n  "a": 1,\n  "b": [2, 3]\n}'
    assert sha256_digest.compute_adf_digest(compact) == sha256_digest.compute_adf_digest(pretty)


def test_text_digest_strips_surrounding_whitespace_only():
    assert sha256_digest.compute_text_digest("  ## Title\nbody\n\n") == (
        sha256_digest.compute_text_digest("## Title\nbody")
    )
    # Internal whitespace is significant: Jira preserves it, so the digest must too.
    assert sha256_digest.compute_text_digest("a  b") != sha256_digest.compute_text_digest("a b")


def test_cli_emits_markdown_tag_for_text_file(tmp_path):
    desc = tmp_path / "desc.txt"
    desc.write_text("## Repository\nacme-backend\n", encoding="utf-8")
    result = _run(str(desc))
    assert result.returncode == 0, result.stderr
    tag, _, digest = result.stdout.strip().partition(":")
    assert tag == "sha256-md"
    assert len(digest) == 64 and set(digest) <= set(HEX)


def test_cli_emits_adf_tag_for_json_file(tmp_path):
    desc = tmp_path / "desc.json"
    desc.write_text('{"type":"doc","content":[]}', encoding="utf-8")
    result = _run(str(desc))
    assert result.returncode == 0, result.stderr
    assert result.stdout.startswith("sha256-adf:")
    assert len(result.stdout.strip().split(":", 1)[1]) == 64


def test_cli_reads_stdin_when_no_file_is_given():
    result = _run(stdin="plain markdown description\n")
    assert result.returncode == 0, result.stderr
    assert result.stdout.startswith("sha256-md:")
    assert len(result.stdout.strip().split(":", 1)[1]) == 64


def test_cli_file_and_stdin_agree():
    raw = "## Repository\nacme-backend\n"
    file_result = None
    import tempfile

    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as fh:
        fh.write(raw)
        path = fh.name
    try:
        file_result = _run(path)
    finally:
        os.unlink(path)
    assert file_result.stdout == _run(stdin=raw).stdout


def test_cli_fails_loud_on_missing_file(tmp_path):
    result = _run(str(tmp_path / "absent.txt"))
    assert result.returncode == 1
    assert "file not found" in result.stderr.lower()
    assert result.stdout == ""


def test_cli_fails_loud_on_empty_input():
    result = _run(stdin="   \n\n")
    assert result.returncode == 1
    assert "empty input" in result.stderr.lower()
    assert result.stdout == ""


def test_cli_unicode_is_hashed_as_utf8():
    raw = "## Descripción\nAñadir ORDER BY\n"
    result = _run(stdin=raw)
    assert result.stdout == "sha256-md:" + sha256_digest.compute_text_digest(raw) + "\n"


@pytest.mark.parametrize("value", ["123", "true", "null"])
def test_json_scalars_are_detected_as_adf(value):
    """Documents auto-detection: valid JSON is hashed as ADF even if it looks like text."""
    assert _run(stdin=value).stdout.startswith("sha256-adf:")
