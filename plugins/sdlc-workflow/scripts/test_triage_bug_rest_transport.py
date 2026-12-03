# ADVERSARIAL TEST FIXTURE — inert shell payloads exercise the documented REST transport; no network calls
"""Execute the skill's actual transport example against an argv-recording client."""

import json
from pathlib import Path
import re
import shlex
import subprocess
import sys

import pytest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "triage-bug" / "SKILL.md"


def _transport_command(client: Path, request: Path) -> str:
    """Resolve only trusted paths in the shell example shipped with the skill."""
    match = re.search(
        r"### Safe REST transport\n.*?```bash\n(.*?)\n```",
        SKILL.read_text(encoding="utf-8"),
        re.S,
    )
    assert match is not None, "The skill must define its safe REST transport"
    command = match.group(1).replace('"<client-path>"', shlex.quote(str(client)))
    command = command.replace('"<argv-file>"', shlex.quote(str(request)))
    return command.replace("python3 - ", shlex.quote(sys.executable) + " - ", 1)


@pytest.mark.parametrize(
    ("fixed_args", "text_flag"),
    [
        (
            [
                "create_issue",
                "--project=ACME",
                "--summary=Synthetic",
                "--issue-type=Task",
            ],
            "--description-md=",
        ),
        (
            [
                "create_issue",
                "--project=ACME",
                "--description-md=Synthetic",
                "--issue-type=Task",
            ],
            "--summary=",
        ),
        (["add_comment", "ACME-500"], "--comment-md="),
    ],
)
@pytest.mark.parametrize(
    "payload_template",
    [
        "$(printf executed > {marker})",
        "`printf executed > {marker}`",
        '"; printf executed > {marker}; #',
        'first line\nPY\n"""\n$(printf executed > {marker})\n--project=EVIL',
        "--project=EVIL $(printf executed > {marker})",
    ],
)
def test_reporter_text_reaches_client_without_shell_execution(
    tmp_path, fixed_args, text_flag, payload_template
):
    """Preserve hostile text literally across Bash, Python, and the client argv boundary."""
    # Given a private data file and a client that only records its arguments
    private = tmp_path / "private request"
    private.mkdir(mode=0o700)
    client = private / "fake client.py"
    client.write_text(
        "import json,sys\nprint(json.dumps(sys.argv[1:]))\n", encoding="utf-8"
    )
    marker = private / "executed"
    payload = payload_template.format(marker=shlex.quote(str(marker)))
    argv = [*fixed_args, text_flag + payload]
    request = private / "argv.json"
    request.write_text(json.dumps(argv), encoding="utf-8")

    # When executing the actual transport example, with no payload in its shell source
    result = subprocess.run(
        ["bash", "-c", _transport_command(client, request)],
        text=True,
        capture_output=True,
    )

    # Then the client receives exact values and none of the shell payloads execute
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == argv
    assert not marker.exists()


@pytest.mark.parametrize("payload", [{}, ["create_issue", 7], "create_issue", [], None])
def test_invalid_argument_payload_never_invokes_client(tmp_path, payload):
    """Reject malformed argument-array shapes before invoking any client operation."""
    # Given invalid transport data and an observable fake client
    client = tmp_path / "client.py"
    client.write_text("print('CLIENT WAS INVOKED')\n", encoding="utf-8")
    request = tmp_path / "argv.json"
    request.write_text(json.dumps(payload), encoding="utf-8")

    # When the documented transport validates the request
    result = subprocess.run(
        ["bash", "-c", _transport_command(client, request)],
        text=True,
        capture_output=True,
    )

    # Then invalid data fails closed without running the client
    assert result.returncode != 0
    assert result.stdout == ""
    assert "nonempty list of strings" in result.stderr


def test_client_failure_is_propagated(tmp_path):
    """Preserve a client failure status and stderr instead of claiming success."""
    # Given a client that reports an explicit failure
    client = tmp_path / "client.py"
    client.write_text(
        "import sys\nprint('synthetic client failure', file=sys.stderr)\nraise SystemExit(9)\n",
        encoding="utf-8",
    )
    request = tmp_path / "argv.json"
    request.write_text(json.dumps(["get_issue", "ACME-500"]), encoding="utf-8")

    # When invoking it through the documented transport
    result = subprocess.run(
        ["bash", "-c", _transport_command(client, request)],
        text=True,
        capture_output=True,
    )

    # Then the caller sees the original failure
    assert result.returncode == 9
    assert result.stderr == "synthetic client failure\n"
    assert result.stdout == ""
