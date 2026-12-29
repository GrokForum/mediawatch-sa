"""Published output and documentation use neutral, public wording."""
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402
import public_wording  # noqa: E402

DETECTION_EXAMPLES = public_wording.CONFIG["detection_examples"]


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("public-wording") / "site"
    build_site.build(out)
    return out


def report(label, text, names):
    problems = []
    for number, line in enumerate(text.splitlines(), 1):
        hits = public_wording.find(line, names)
        if hits:
            words = ", ".join(dict.fromkeys(word for word, _ in hits))
            problems.append(f"{label}:{number}: {words}")
    return problems


def test_built_site_has_only_public_wording(built):
    names = public_wording.local_agent_names()
    problems = []
    files = [p for p in sorted(built.rglob("*")) if p.is_file()]
    assert (built / "llms.txt").is_file()
    assert (built / "manifest.json").is_file()
    for path in files:
        rel = path.relative_to(built).as_posix()
        problems += report(rel + " (file name)", rel, names)
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        problems += report(rel, text, names)
        if path.suffix == ".html":
            # Detect phrases split by inline markup or line breaks.
            plain = re.sub(r"<[^>]+>", " ", text)
            collapsed = re.sub(r"\s+", " ", plain)
            if not any(p.startswith(rel + ":") for p in problems):
                hits = public_wording.find(collapsed, names)
                if hits:
                    problems.append(f"{rel}: " + ", ".join(dict.fromkeys(w for w, _ in hits)))
    assert not problems, "\n".join(problems[:100])


def test_all_tracked_files_have_only_public_wording():
    names = public_wording.local_agent_names()
    problems = []
    files = public_wording.repository_files()
    assert {"README.md", "docs/METHODOLOGY.md", "scripts/build_site.py", "tests/test_site.py"} <= set(files)
    tracked = set(subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode("utf-8").split("\0")) - {""}
    assert {f for f in tracked if (ROOT / f).exists()} <= set(files)
    for rel in files:
        path = ROOT / rel
        problems += report(rel + " (file name)", rel, names)
        raw = path.read_bytes()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            # Still inspect textual metadata and embedded strings in binary files.
            text = raw.decode("latin-1")
        for number, line in enumerate(text.splitlines(), 1):
            hits = public_wording.repository_find(rel, line, names)
            if hits:
                words = ", ".join(dict.fromkeys(word for word, _ in hits))
                problems.append(f"{rel}:{number}: {words}")
    assert not problems, "\n".join(problems[:100])


@pytest.mark.parametrize("text", DETECTION_EXAMPLES[:-1])
def test_detector_flags_internal_wording(text):
    assert public_wording.find(text)


def test_detector_allows_source_and_technical_wording():
    text = (
        'The prime minister sought a judicial review. '
        'User-agent: *\nNo user-agent spoofing. '
        'Owner decision (29 Dec 2026): "resume collection as before and accept the risk".'
    )
    assert public_wording.find(text) == []


def test_optional_local_names(tmp_path, monkeypatch):
    names_file = tmp_path / "names.txt"
    names_file.write_text("[agents]\nExampleAgent\n[context]\nExampleProject\n", encoding="utf-8")
    monkeypatch.setenv("MEDIAWATCH_AGENT_NAMES_FILE", str(names_file))
    names = public_wording.local_agent_names()
    assert names == ["ExampleAgent"]
    assert public_wording.find("source: ExampleAgent; key=exampleagent_note", names)
    assert public_wording.find("The project owner decided.", names) == []


def test_generic_checks_work_without_local_names(tmp_path, monkeypatch):
    monkeypatch.delenv("MEDIAWATCH_AGENT_NAMES_FILE", raising=False)
    monkeypatch.setattr(public_wording, "ROOT", tmp_path)
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    assert public_wording.local_agent_names() == []
    assert public_wording.find(DETECTION_EXAMPLES[-1], public_wording.local_agent_names())


def test_steelman_filter_without_local_names(monkeypatch, tmp_path):
    monkeypatch.delenv("MEDIAWATCH_AGENT_NAMES_FILE", raising=False)
    pattern = public_wording.steelman_note_pattern([])
    for rel_prefix in public_wording.CONFIG["steelman_detection_examples"]:
        for sep in ("; ", " → ", " -> "):
            monkeypatch.setattr(build_site, "_INTERNAL_NOTE", pattern)
            assert build_site.public_text("Public analysis" + sep + rel_prefix + " remove this.") == "Public analysis."

    monkeypatch.setattr(build_site, "_INTERNAL_NOTE", pattern)
    assert build_site.public_text("Public analysis → Example: unspecified (example).") == "Public analysis."
    assert build_site.public_text("Public analysis → Example unspecified (example).") == "Public analysis."
    assert build_site.public_text("Public analysis; Example: counts against one writer only.") == "Public analysis."

    public = "The article filed a complaint; the court dismissed it → the outlet appealed."
    assert build_site.public_text(public) == public


def test_local_names_extend_steelman_filter(monkeypatch):
    text = "Public analysis → ExampleAgent additional coding detail."
    monkeypatch.setattr(build_site, "_INTERNAL_NOTE", public_wording.steelman_note_pattern([]))
    assert build_site.public_text(text) == text
    monkeypatch.setattr(build_site, "_INTERNAL_NOTE", public_wording.steelman_note_pattern(["ExampleAgent"]))
    assert build_site.public_text(text) == "Public analysis."


def test_committed_patterns_work_in_fresh_process(tmp_path):
    env = dict(os.environ)
    env.pop("MEDIAWATCH_AGENT_NAMES_FILE", None)
    env["HOME"] = str(tmp_path)
    code = (
        "import sys; sys.path.insert(0, 'scripts'); "
        "import public_wording as p; "
        "assert p.PATTERN_FILE.is_file(); "
        "pattern = p.steelman_note_pattern([]); "
        "assert all(pattern.sub('', 'Text; ' + x + ' internal.') == 'Text' "
        "for x in p.CONFIG['steelman_detection_examples'])"
    )
    result = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
