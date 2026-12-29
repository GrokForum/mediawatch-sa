"""Published output and documentation use neutral, public wording."""
import hashlib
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


def report(label, text, names, check=None):
    check = check or public_wording.find
    # Scan the whole text first, including phrases split across lines.
    hits = check(text, names)
    if not hits:
        return []
    problems = []
    found = set()
    for number, line in enumerate(text.splitlines(), 1):
        line_hits = check(line, names)
        if line_hits:
            words = ", ".join(dict.fromkeys(word for word, _ in line_hits))
            found.update(word.lower() for word, _ in line_hits)
            problems.append(f"{label}:{number}: {words}")
    extra = [word for word, _ in hits if word.lower() not in found]
    if extra:
        problems.append(f"{label}: " + ", ".join(dict.fromkeys(extra)))
    return problems


def test_built_site_has_only_public_wording(built):
    names = public_wording.local_agent_names()
    problems = []
    files = [p for p in sorted(built.rglob("*")) if p.is_file()]
    assert (built / "llms.txt").is_file()
    assert (built / "manifest.json").is_file()
    assert {"trust/index.html", "trust/grocotts-mail/index.html", "trust/journal-news/index.html"} <= {
        p.relative_to(built).as_posix() for p in files
    }
    for path in files:
        rel = path.relative_to(built).as_posix()
        problems += report(rel + " (file name)", rel, names)
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        problems += report(rel, text, names)
        if path.suffix == ".html":
            # Detect words and phrases split by markup.
            found = {word.lower() for problem in problems if problem.startswith(rel + ":")
                     for word in problem[len(rel) + 1:].split(": ", 1)[-1].split(", ")}
            hits = public_wording.find_html(text, names)
            extra = [w for w, _ in hits if w.lower() not in found]
            if extra:
                problems.append(f"{rel}: " + ", ".join(dict.fromkeys(extra)))
    assert not problems, "\n".join(problems[:100])


def test_all_tracked_files_have_only_public_wording():
    names = public_wording.local_agent_names()
    problems = []
    files = public_wording.repository_files()
    assert {"README.md", "docs/METHODOLOGY.md", "scripts/build_site.py", "tests/test_site.py",
            "scripts/trust_pages.py", "data/trust/outlets.csv", "data/trust/scores.csv"} <= set(files)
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
        problems += report(
            rel, text, names,
            lambda value, selected, rel=rel: public_wording.repository_find(rel, value, selected),
        )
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

    monkeypatch.setattr(build_site, "_INTERNAL_NOTE", public_wording.steelman_note_pattern(["ExampleAgent"]))
    assert build_site.public_text("Public analysis → ExampleAgent: unspecified (example).") == "Public analysis."
    assert build_site.public_text("Public analysis → ExampleAgent unspecified (example).") == "Public analysis."
    assert build_site.public_text("Public analysis; ExampleAgent: counts against one writer only.") == "Public analysis."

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


@pytest.fixture
def no_local_names(tmp_path, monkeypatch):
    monkeypatch.delenv("MEDIAWATCH_AGENT_NAMES_FILE", raising=False)
    monkeypatch.setattr(public_wording, "ROOT", tmp_path)
    return public_wording.local_agent_names()


@pytest.fixture
def synthetic_hashes(tmp_path, monkeypatch, no_local_names):
    path = tmp_path / "hashes.txt"
    values = ["ExampleAgent", "Second Example"]
    path.write_text("".join(sorted(hashlib.sha256(v.lower().encode()).hexdigest() + "\n" for v in values)))
    monkeypatch.setattr(public_wording, "HASH_FILE", path)
    return no_local_names


def test_committed_name_hashes_are_used_without_local_list(no_local_names):
    assert isinstance(no_local_names, public_wording.HashedNames)
    path = Path(__file__).resolve().parent / "fixtures" / "agent_name_hashes.txt"
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines and lines == sorted(set(lines))
    assert all(re.fullmatch(r"[0-9a-f]{64}", line) for line in lines)


def test_local_list_takes_precedence_over_hashes(tmp_path, synthetic_hashes, monkeypatch):
    local = tmp_path / "names.txt"
    local.write_text("AnotherExample\n", encoding="utf-8")
    selected = public_wording.local_agent_names(local)
    assert type(selected) is list and selected == ["AnotherExample"]
    assert public_wording.find("AnotherExample", selected)
    assert not public_wording.find("ExampleAgent", selected)
    monkeypatch.setenv("MEDIAWATCH_AGENT_NAMES_FILE", str(local))
    assert public_wording.local_agent_names() == ["AnotherExample"]


@pytest.mark.parametrize("text", [
    "ExampleAgent wrote this.",
    "EXAMPLEAGENT",
    "key=exampleagent_note",
    "Example Agent is separate. Second\nExample",
    "second-example_note",
    "Example&#65;gent",
    "Exam\u200bpleAgent",
])
def test_hashed_names_detect_tokens_and_phrases(text, synthetic_hashes):
    hits = public_wording.find(text, synthetic_hashes)
    assert hits
    assert all(word == "[name withheld]" for word, _ in hits)


def test_hashed_names_respect_word_boundaries(synthetic_hashes):
    assert public_wording.find("ExampleAgents and preExampleAgent", synthetic_hashes) == []


def test_site_with_inserted_name_fails_without_local_list(synthetic_hashes, tmp_path):
    site = tmp_path / "site"
    site.mkdir()
    (site / "llms.txt").write_text("", encoding="utf-8")
    (site / "manifest.json").write_text("{}", encoding="utf-8")
    pages = [site / "index.html"] + [
        site / "trust" / part
        for part in ("index.html", "grocotts-mail/index.html", "journal-news/index.html")
    ]
    for page in pages:
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text("<p>Public information.</p>", encoding="utf-8")
    test_built_site_has_only_public_wording(site)
    for page in pages:
        page.write_text("<p>Public information from ExampleAgent.</p>", encoding="utf-8")
        with pytest.raises(AssertionError, match="name withheld"):
            test_built_site_has_only_public_wording(site)
        page.write_text("<p>Public information.</p>", encoding="utf-8")
    assert public_wording.repository_find("docs/STATUS.md", "ExampleAgent", synthetic_hashes)
    assert public_wording.repository_find(
        "scripts/public_wording_patterns.json", "ExampleAgent", synthetic_hashes
    )


def test_hashed_names_are_removed_from_displayed_analysis(synthetic_hashes, monkeypatch):
    monkeypatch.setattr(build_site, "_INTERNAL_NOTE", public_wording.steelman_note_pattern(synthetic_hashes))
    assert build_site.public_text("Public analysis → ExampleAgent: unspecified (example).") == "Public analysis."
    assert build_site.public_text("Public analysis; Second Example: counts against one writer only.") == "Public analysis."
    public = "Public analysis; AnotherExample commented."
    assert build_site.public_text(public) == public


@pytest.mark.parametrize("contents", [None, "", "not-a-hash\n"])
def test_missing_or_invalid_hash_list_fails(tmp_path, no_local_names, monkeypatch, contents):
    path = tmp_path / "hashes.txt"
    if contents is not None:
        path.write_text(contents, encoding="utf-8")
    monkeypatch.setattr(public_wording, "HASH_FILE", path)
    with pytest.raises((FileNotFoundError, ValueError)):
        public_wording.find("Public information.", no_local_names)


@pytest.mark.parametrize("phrase", [('s' + 'ign' + '-off'), ('s' + 'ign' + ' off'), ('s' + 'ign' + 's off'), ('s' + 'igne' + 'd off'), ('S' + 'IGN' + 'S OFF'), ('s' + 'igni' + 'ng off')])
def test_approval_wording_is_detected(phrase):
    assert public_wording.find(f"The project owner {phrase} the scores.")


@pytest.mark.parametrize("rel", ["scripts/check_live.py", "scripts/validate_schema.py"])
def test_technical_result_exceptions_cover_only_specific_lines(rel):
    lines = public_wording.CONFIG["repository_technical_exceptions"][rel]
    source = (ROOT / rel).read_text(encoding="utf-8")
    for line in lines:
        assert line in source.splitlines()
        assert public_wording.repository_find(rel, line) == []
        assert public_wording.repository_find(rel, line + ('  # ' + 'P' + 'ASS'))
    term = ('P' + 'A' + 'SS')
    assert public_wording.repository_find(rel, f"# The assessment was {term}.")
    assert public_wording.repository_find(rel, source + f'\nother = "{term}"\n')


def test_default_display_filter_removes_process_notes(monkeypatch):
    # Build a fresh default filter, independent of the local names file.
    monkeypatch.delenv("MEDIAWATCH_AGENT_NAMES_FILE", raising=False)
    assert build_site.public_text("Public analysis; internal note: remove this.") == "Public analysis."
    assert build_site.public_text(('Public analysis \u2192 P' + 'M ' + 'decision: remove this.')) == "Public analysis."
    assert build_site.public_text(('Public analysis; r' + 'ev' + 'iewer A: remove this.')) == "Public analysis."


@pytest.mark.parametrize("text", [
    "The report is accurate; NOTE: figures cover 2025 only.",
    "; PM Ramaphosa denied the report.",
    "The outlet replied; PM Ramaphosa denied the report.",
    ('The outlet replied; the p' + 'roje' + 'ct manager denied the report.'),
    "The article is accurate → actor unspecified (AfriMAGA).",
    "The article is accurate; coding: counts against the reposter only.",
    "The article is accurate; TODO: add the 2025 figures.",
])
def test_default_display_filter_keeps_content(text):
    expected = text.strip()
    assert build_site.public_text(text) == expected
    assert build_site._INTERNAL_NOTE.subn("", text) == (text, 0)


@pytest.mark.parametrize("text", [
    "PM\ndecision",
    ('PM  de' + 'cision'),
    "PM\t\tdecision",
    ('Re\u200bvi' + 'ewer A'),
    ('Re\u200cvi' + 'ewer A'),
    ('Re\u200dvi' + 'ewer A'),
    ('Re\ufeffvi' + 'ewer A'),
    ('Re&#8203' + ';viewer A'),
    "Re\\u200bviewer A",
])
def test_detector_finds_split_or_hidden_wording(text):
    assert public_wording.find(text)
    assert report("example", text, [])


@pytest.mark.parametrize("text", [
    "<p>Re<b>viewer</b> A</p>",
    "<p>Re<!-- hidden -->viewer A</p>",
    "<p>PM</p><p>decision</p>",
    "<p>PM <em>decision</em></p>",
])
def test_rendered_html_finds_wording_split_by_tags(text):
    assert public_wording.find_html(text)


def test_schema_summary_uses_the_failed_validation_rule():
    import validate_schema
    schema = {"$schema": "https://json-schema.org/draft/2020-12/schema",
              "properties": {"rows": {"items": {"type": "object", "properties": {"x": {"type": "string"}}}}}}
    errors = list(validate_schema._schema_checker(schema, "rows").iter_errors([{"x": 1}]))
    assert errors
    errors[0].schema_path.append(0)
    summary = validate_schema.summarise({"rows": errors})
    assert summary["rows"]["by_field"] == {"x: type": 1}

    line = next(l for l in (ROOT / "scripts/validate_schema.py").read_text(encoding="utf-8").splitlines()
                if "kinds[f" in l)
    attribute = line.split("{e.", 1)[1].split("}", 1)[0]
    assert public_wording.repository_find("scripts/validate_schema.py", line, [attribute]) == []
    assert public_wording.repository_find("scripts/validate_schema.py", line + "  # " + attribute, [attribute])
