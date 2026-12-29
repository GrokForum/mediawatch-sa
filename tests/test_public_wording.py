"""Published output and documentation use neutral, public wording."""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402
import public_wording  # noqa: E402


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


def test_tracked_documentation_and_data_have_only_public_wording():
    names = public_wording.local_agent_names()
    problems = []
    files = public_wording.repository_files()
    assert "README.md" in files and "docs/METHODOLOGY.md" in files
    for rel in files:
        path = ROOT / rel
        problems += report(rel + " (file name)", rel, names)
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        problems += report(rel, text, names)
    assert not problems, "\n".join(problems[:100])


@pytest.mark.parametrize("text", [
    "Reviewer A passed this.",
    "Independent reviewer.",
    "PASS",
    "BLOCK",
    "This is a must-fix.",
    "PM decision.",
    "Via the project manager.",
    "Subject to owner override.",
    "Open owner decision.",
    "Pending owner GO.",
    "Via the PM.",
    "Built in a worktree by the executor.",
    "Drafting notes.",
])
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
    assert public_wording.find("Under review", public_wording.local_agent_names())
