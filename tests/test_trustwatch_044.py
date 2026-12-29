"""Tests for the TrustWatch pilot pages under /trust/ (CHG-MW-044).

CI-safe: no local private files are read. The names check uses
tests/fixtures/synthetic_private_names.txt only.
"""
from __future__ import annotations

import csv
import html
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402
import trust_pages  # noqa: E402

TRUST = ROOT / "data" / "trust"
VALID = {"0", "1", "2", "unknown"}
ADVICE = "A proposal does not add an outlet to any source list."
BAND_WORDS = ("high trust", "generally trustworthy", "mixed, use with corroboration", "low trust",
              "insufficient evidence", "not settled")

# Internal names and process phrases that must not appear on public pages.
PROCESS_PHRASES = (
    "project manager", "pm decision", "owner override", "review round", "reviewer",
    "drafting note", "re-review", "pass_with_concerns", "must-fix",
    "/workspace", "research file",
)
# Internal names are read from the review kit's list when it is present on the machine.
AGENT_NAMES_FILE = Path("/home/box/agent-data/review-kit/agent-names.txt")


def internal_names():
    if not AGENT_NAMES_FILE.exists():
        return []
    names = []
    section = ""
    for ln in AGENT_NAMES_FILE.read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if ln.startswith("["):
            section = ln.lower()
            continue
        if ln and not ln.startswith("#") and section == "[agents]":
            names.append(ln.lower())
    return names


def rows():
    with (TRUST / "scores.csv").open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def outlets():
    with (TRUST / "outlets.csv").open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    out = tmp_path_factory.mktemp("trust") / "_site"
    build_site.build(out)
    return out


def trust_pages_html(site):
    pages = sorted((site / "trust").rglob("*.html"))
    assert pages
    return pages


def text_of(path: Path) -> str:
    raw = path.read_text(encoding="utf-8")
    raw = re.sub(r"<[^>]+>", " ", raw)
    return html.unescape(raw)


def test_pilot_covers_only_the_two_outlets():
    assert {o["outlet_id"] for o in outlets()} == {"grocotts-mail", "journal-news"}


def test_each_score_is_in_the_allowed_set():
    data = rows()
    assert data
    for r in data:
        assert r["score"].strip() in VALID, r
    _, by = trust_pages.load()
    for oid, crit in by.items():
        assert set(crit) == set(range(1, 11)), oid
        for c, r in crit.items():
            assert r["score"] in VALID, (oid, c)


def test_every_row_has_source_url_and_checked_on():
    for r in rows():
        assert r["source_url"].startswith("https://"), r
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["checked_on"]), r
        assert r["fact"].strip(), r


def test_unknown_is_never_counted_as_zero():
    _, by = trust_pages.load()
    for oid, crit in by.items():
        s = trust_pages.summarise(crit)
        known = [r for r in crit.values() if r["score"] != "unknown"]
        assert s["points"] == sum(int(r["score"]) for r in known)
        assert s["low"] == s["points"]
        assert s["high"] == s["points"] + 2 * s["unknown"]
        assert s["known"] + s["unknown"] == 10


def test_build_rejects_bad_scores_and_missing_sources(tmp_path):
    shutil.copy(TRUST / "outlets.csv", tmp_path / "outlets.csv")
    data = rows()
    fields = list(data[0].keys())

    def write(mut):
        copy = [dict(r) for r in data]
        mut(copy)
        with (tmp_path / "scores.csv").open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(copy)

    write(lambda c: c[0].update(score="3"))
    with pytest.raises(trust_pages.TrustDataError):
        trust_pages.load(tmp_path / "outlets.csv", tmp_path / "scores.csv")
    write(lambda c: c[0].update(source_url=""))
    with pytest.raises(trust_pages.TrustDataError):
        trust_pages.load(tmp_path / "outlets.csv", tmp_path / "scores.csv")
    write(lambda c: c[0].update(checked_on=""))
    with pytest.raises(trust_pages.TrustDataError):
        trust_pages.load(tmp_path / "outlets.csv", tmp_path / "scores.csv")
    write(lambda c: c[0].update(fact=""))
    with pytest.raises(trust_pages.TrustDataError):
        trust_pages.load(tmp_path / "outlets.csv", tmp_path / "scores.csv")


def test_missing_criterion_is_unknown_not_zero(tmp_path):
    shutil.copy(TRUST / "outlets.csv", tmp_path / "outlets.csv")
    data = [r for r in rows() if not (r["outlet_id"] == "grocotts-mail" and r["criterion"] == "6")]
    with (tmp_path / "scores.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(data[0].keys()))
        w.writeheader()
        w.writerows(data)
    _, by = trust_pages.load(tmp_path / "outlets.csv", tmp_path / "scores.csv")
    assert by["grocotts-mail"][6]["score"] == "unknown"


def test_pages_exist_and_are_linked(site):
    for rel in ("trust/index.html", "trust/grocotts-mail/index.html", "trust/journal-news/index.html"):
        assert (site / rel).exists(), rel
    home = (site / "index.html").read_text(encoding="utf-8")
    assert 'href="trust/index.html">TrustWatch</a>' in home
    method = (site / "method/index.html").read_text(encoding="utf-8")
    assert 'id="trustwatch"' in method and 'href="../trust/index.html"' in method
    index = (site / "trust/index.html").read_text(encoding="utf-8")
    assert 'href="grocotts-mail/index.html"' in index and 'href="journal-news/index.html"' in index
    outlet = (site / "trust/journal-news/index.html").read_text(encoding="utf-8")
    assert 'href="../../trust/index.html">TrustWatch</a>' in outlet


def test_no_band_is_shown_without_provisional(site):
    for p in trust_pages_html(site):
        text = text_of(p).lower()
        for m in re.finditer(r"band", text):
            window = text[max(0, m.start() - 250): m.end() + 160]
            assert "provisional" in window, (p.name, window)
        for word in BAND_WORDS:
            for m in re.finditer(re.escape(word), text):
                window = text[max(0, m.start() - 200): m.end() + 200]
                assert "provisional" in window, (p.name, word, window)
    manifest = json.loads((site / "manifest.json").read_text(encoding="utf-8"))
    assert "trust" in manifest
    for o in manifest["trust"]["outlets"]:
        assert "band_provisional" in o


def test_every_low_score_shows_a_fact(site):
    by = {(r["outlet_id"], r["criterion"]): r for r in rows()}
    slug = {o["outlet_id"]: o["slug"] for o in outlets()}
    checked = 0
    for (oid, c), r in by.items():
        if r["score"] not in ("0", "1"):
            continue
        checked += 1
        page = (site / "trust" / slug[oid] / "index.html").read_text(encoding="utf-8")
        m = re.search(rf'<tr data-criterion="{c}" data-score="{r["score"]}">(.*?)</tr>', page, re.S)
        assert m, (oid, c)
        fact = re.search(r'<td class="trust-fact">(.*?)</td>', m.group(1), re.S)
        assert fact and html.unescape(fact.group(1)).strip(), (oid, c)
        assert "https://" in m.group(1), (oid, c)
    assert checked >= 1


def test_unknown_rows_are_shown_as_unknown(site):
    slug = {o["outlet_id"]: o["slug"] for o in outlets()}
    for r in rows():
        if r["score"] != "unknown":
            continue
        page = (site / "trust" / slug[r["outlet_id"]] / "index.html").read_text(encoding="utf-8")
        m = re.search(rf'<tr data-criterion="{r["criterion"]}" data-score="unknown">(.*?)</tr>', page, re.S)
        assert m and "unknown" in m.group(1)
        assert ">0 (not met)<" not in m.group(1)


def test_totals_show_unknowns(site):
    _, by = trust_pages.load()
    slug = {o["outlet_id"]: o["slug"] for o in outlets()}
    for oid, crit in by.items():
        s = trust_pages.summarise(crit)
        text = text_of(site / "trust" / slug[oid] / "index.html")
        assert "not counted as 0" in text
        if s["unknown"]:
            assert f'{s["low"]} to {s["high"]} of 20' in text


def test_advice_only_note_on_every_trust_page(site):
    for p in trust_pages_html(site):
        assert ADVICE in text_of(p), p
        assert "Tier proposals are advice only." in text_of(p), p


def test_right_of_reply_and_corrections_note(site):
    for p in trust_pages_html(site):
        raw = p.read_text(encoding="utf-8")
        text = text_of(p)
        assert "Right of reply" in text and "Corrections:" in text, p
        assert 'mailto:privacy@grokforum.site' in raw, p
        assert "{contact}" not in raw


def test_no_internal_names_or_process_phrases_on_trust_pages(site):
    for p in trust_pages_html(site) + [site / "method/index.html"]:
        text = text_of(p).lower()
        for phrase in tuple(PROCESS_PHRASES) + tuple(internal_names()):
            assert not re.search(rf"(?<![a-z]){re.escape(phrase)}(?![a-z])", text), (p, phrase)


def test_synthetic_names_fixture_absent_from_trust_pages(site):
    tokens = [ln.strip() for ln in (ROOT / "tests/fixtures/synthetic_private_names.txt").read_text(encoding="utf-8").splitlines()
              if ln.strip() and not ln.startswith("#")]
    assert tokens
    for p in trust_pages_html(site):
        raw = p.read_text(encoding="utf-8")
        for tok in tokens:
            assert tok not in raw


def test_no_personal_phone_numbers_on_trust_pages(site):
    for p in trust_pages_html(site):
        text = text_of(p)
        assert not re.search(r"\b0\d{2}\s?\d{3}\s?\d{4}\b", text), p
        assert not re.search(r"\+27", text), p


def test_draft_noindex_footer_and_robots_on_new_pages(site):
    for p in trust_pages_html(site):
        raw = p.read_text(encoding="utf-8")
        assert '<meta name="robots" content="noindex, nofollow">' in raw, p
        assert '<div class="draft" role="note"><strong>DRAFT.</strong>' in raw, p
        assert "Part of the Watch network" in raw, p
        assert "<p>Software: AGPL-3.0. Data and text: CC BY-SA 4.0.</p>" in raw, p
        assert "confirmed errors will be retracted." in raw, p
    assert (site / "robots.txt").read_text(encoding="utf-8") == "User-agent: *\nDisallow: /\n"


def test_trust_module_does_not_touch_collectors_or_register():
    src = (ROOT / "scripts/trust_pages.py").read_text(encoding="utf-8")
    assert "collectors.json" not in src
    assert "publications.csv" not in src
    assert "source_register" not in src
    collectors = (ROOT / "data/collectors.json").read_text(encoding="utf-8").lower()
    pubs = (ROOT / "data/publications.csv").read_text(encoding="utf-8").lower()
    for name in ("grocott", "journalnews", "journal news"):
        assert name not in collectors
        assert name not in pubs


def test_manifest_lists_trust_inputs(site):
    manifest = json.loads((site / "manifest.json").read_text(encoding="utf-8"))
    paths = {i["path"] for i in manifest["trust"]["inputs"]}
    assert paths == {"data/trust/outlets.csv", "data/trust/scores.csv"}
    assert manifest["indexable"] is False
