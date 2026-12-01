#!/usr/bin/env python3
"""Guard: every `scripts/<name>.py|sh` reference in skill and shared markdown resolves.

Skills reference bundled helpers two ways:

* plugin-relative — `scripts/execute-actions.py`, `scripts/sha256-digest.py`
* skill-relative  — `scripts/aggregate_benchmark.py` inside run-evals

Both are legitimate, so this test accepts either, but only the ones that exist on
disk. It was written after the description-digest script was found to be missing
from `plugins/sdlc-workflow/scripts/` entirely: it lived at the repository root,
so plugin installs and eval sandboxes resolved nothing and the digest step could
never run.
"""

import re
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
# Anchored so a longer repo-relative path (`plugins/sdlc-workflow/skills/.../scripts/x.py`)
# is not mistaken for a plugin- or skill-relative reference.
SCRIPT_REF = re.compile(r"(?<![\w./-])scripts/([A-Za-z0-9_.-]+\.(?:py|sh))")

DIGEST_SCRIPT_CALL = "scripts/sha256-digest.py"


def _markdown_files(root: Path = PLUGIN_ROOT):
    yield from sorted((root / "skills").rglob("*.md"))
    yield from sorted((root / "shared").rglob("*.md"))


def _resolution_bases(md_file: Path, root: Path = PLUGIN_ROOT):
    """Directories a `scripts/<name>` reference in this file may resolve against."""
    bases = [root / "scripts"]
    rel = md_file.relative_to(root)
    if rel.parts[0] == "skills" and len(rel.parts) > 2:
        bases.append(root / "skills" / rel.parts[1] / "scripts")
    return bases


def _missing_references(root: Path):
    missing = []
    for md_file in _markdown_files(root):
        text = md_file.read_text(encoding="utf-8")
        for name in sorted(set(SCRIPT_REF.findall(text))):
            if not any((base / name).is_file() for base in _resolution_bases(md_file, root)):
                missing.append(f"{md_file.relative_to(root)} -> scripts/{name}")
    return missing


def test_every_documented_script_exists():
    missing = _missing_references(PLUGIN_ROOT)
    assert not missing, "documented scripts that do not resolve:\n  " + "\n  ".join(missing)


def test_description_digest_script_ships_with_the_plugin():
    assert (PLUGIN_ROOT / "scripts" / "sha256-digest.py").is_file()


def test_skill_bodies_do_not_call_the_digest_script_with_a_bare_relative_path():
    """A bare `scripts/...` resolves against the repository under analysis, not the plugin."""
    offenders = []
    for skill_md in sorted((PLUGIN_ROOT / "skills").rglob("SKILL.md")):
        for line in skill_md.read_text(encoding="utf-8").splitlines():
            if DIGEST_SCRIPT_CALL in line and "${CLAUDE_PLUGIN_ROOT}" not in line:
                offenders.append(f"{skill_md.relative_to(PLUGIN_ROOT)}: {line.strip()}")
    assert not offenders, (
        "digest script invoked without ${CLAUDE_PLUGIN_ROOT}:\n  " + "\n  ".join(offenders)
    )


def test_guard_detects_a_missing_reference(tmp_path):
    """The guard must fail when a referenced script is absent, not pass vacuously."""
    (tmp_path / "skills" / "demo").mkdir(parents=True)
    (tmp_path / "shared").mkdir()
    (tmp_path / "skills" / "demo" / "SKILL.md").write_text(
        "run `python3 scripts/does-not-exist.py`\n", encoding="utf-8"
    )
    missing = _missing_references(tmp_path)
    assert any("does-not-exist.py" in item for item in missing)
