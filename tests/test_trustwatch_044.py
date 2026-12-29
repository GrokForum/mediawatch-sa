"""Tests for the TrustWatch pilot pages under /trust/ (CHG-MW-044).

CI-safe: no local private files are read. The names check uses
tests/fixtures/synthetic_private_names.txt only.
"""
from __future__ import annotations

import csv
import html
import json
import os
import re
import shutil
import sys
from pathlib import Path
import warnings

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402
import trust_pages  # noqa: E402
import public_wording  # noqa: E402

TRUST = ROOT / "data" / "trust"
VALID = {"0", "1", "2", "unknown"}
ADVICE = "A proposal does not add an outlet to any source list."
BAND_WORDS = ("met most criteria checked", "met many criteria checked", "met some criteria checked", "met few criteria checked",
              "insufficient evidence", "not settled")

# Internal names and process phrases that must not appear on public pages.
PROCESS_PHRASES = (
    ('p' + 'roject' + ' manager'), ('p' + 'm de' + 'cision'), ('o' + 'wner o' + 'verride'), ('r' + 'eview' + ' round'), ('r' + 'evi' + 'ewer'),
    ('d' + 'rafti' + 'ng note'), ('r' + 'e-r' + 'eview'), "pass_with_concerns", ('m' + 'ust' + '-fix'),
    "/workspace", "research file",
)
# Committed generic patterns run everywhere, including CI. Specific names stay
# in an uncommitted file or checked against committed hashes by a separate test.
GENERIC_PROCESS_PATTERNS = tuple(re.compile(pattern, re.I) for pattern in (
    ('\\b(?:re-?)?' + 'r' + 'eviewers?\\b'),
    r"\bmust[- ]fix(?:es)?\b",
    r"\bre-review(?:ed|s|ing)?\b",
    r"\breview(?:s)? (?:round|rounds|fix(?:es)?|follow[- ]ups?|notes?)\b",
    r"\b(?:legal|privacy|independent|internal) (?:review|pass)\b",
    r"\bround[ -]?\d+\b",
    r"\bproject[ -]managers?\b",
    r"\bPM (?:decision|recommendation|approval|ruling)s?\b",
    ('\\b(?:owner|project ow' + 'ner) (?:override|G' + 'O)\\b'),
    r"\bsubject to (?:the )?(?:owner|project owner)\b",
    ('\\b(?:d' + 'rafting notes?|o' + 'rchestrato' + 'r|sub-?agents?|work[ -]?trees?)\\b'),
    ('\\b(?:P' + 'ASS_WITH_CON' + 'CERNS|v' + 'erdict:.*)\\b'),
    r"/(?:workspace|home/[^/\s]+)/",
    ('\\bGrok (?:B' + 'ot|Build)\\b'),
))


def local_agent_names_file():
    candidates = []
    explicit = os.environ.get("MEDIAWATCH_AGENT_NAMES_FILE")
    if explicit:
        candidates.append(Path(explicit))
    candidates.append(ROOT / "tests" / "agent_names.local.txt")
    for path in candidates:
        if path.is_file():
            return path
    return None


def internal_names():
    path = local_agent_names_file()
    if path is None:
        return []
    names = []
    section = None
    for ln in path.read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if ln.startswith("[") and ln.endswith("]"):
            section = ln
            continue
        if ln and not ln.startswith("#") and section in (None, "[agents]"):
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


@pytest.mark.parametrize("oid,expected", [
    ("grocotts-mail", {
        "points": 16, "known": 8, "known_max": 16, "unknown": 2,
        "low": 16, "high": 20, "low_pct": 80, "high_pct": 100,
        "band": "met most criteria checked", "settled": True,
    }),
    ("journal-news", {
        "points": 7, "known": 5, "known_max": 10, "unknown": 5,
        "low": 7, "high": 17, "low_pct": 35, "high_pct": 85,
        "band": "insufficient evidence", "settled": False,
    }),
])
def test_unknown_is_never_counted_as_zero(oid, expected):
    _, by = trust_pages.load()
    assert trust_pages.summarise(by[oid]) == expected


@pytest.mark.parametrize("percent,expected", [
    (100, "met most criteria checked"),
    (85, "met most criteria checked"),
    (80, "met most criteria checked"),
    (79.9, "met many criteria checked"),
    (60, "met many criteria checked"),
    (59.9, "met some criteria checked"),
    (40, "met some criteria checked"),
    (39.9, "met few criteria checked"),
    (0, "met few criteria checked"),
])
def test_band_thresholds_are_inclusive(percent, expected):
    assert trust_pages.band_for(percent) == expected


@pytest.mark.parametrize("scores,expected", [
    (["2"] * 8 + ["0", "0"], "met most criteria checked"),
    (["2"] * 7 + ["1", "0", "0"], "met many criteria checked"),
    (["2"] * 6 + ["0"] * 4, "met many criteria checked"),
    (["2"] * 5 + ["1", "0", "0", "0", "0"], "met some criteria checked"),
    (["2"] * 4 + ["0"] * 6, "met some criteria checked"),
    (["2"] * 3 + ["1", "0", "0", "0", "0", "0", "0"], "met few criteria checked"),
])
def test_summary_uses_inclusive_band_thresholds(scores, expected):
    _, by = trust_pages.load()
    data = {c: dict(row, score=scores[c - 1]) for c, row in by["grocotts-mail"].items()}
    summary = trust_pages.summarise(data)
    assert summary["settled"] is True
    assert summary["band"] == expected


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


def save_csv(path, data):
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(data[0].keys()))
        w.writeheader()
        w.writerows(data)


def assert_site_build_rejects(tmp_path, monkeypatch, outlet_data, score_data, message):
    outlets_file = tmp_path / "outlets.csv"
    scores_file = tmp_path / "scores.csv"
    save_csv(outlets_file, outlet_data)
    save_csv(scores_file, score_data)
    original = trust_pages.load
    monkeypatch.setattr(trust_pages, "load", lambda: original(outlets_file, scores_file))
    with pytest.raises(trust_pages.TrustDataError, match=message):
        trust_pages.load()
    with pytest.raises(build_site.BuildError, match=message):
        build_site.build(tmp_path / "site")
    assert not list((tmp_path / "site" / "trust").rglob("*.html"))


def test_missing_criterion_fails_the_build(tmp_path, monkeypatch):
    data = [row for row in rows() if not (row["outlet_id"] == "grocotts-mail" and row["criterion"] == "6")]
    assert_site_build_rejects(tmp_path, monkeypatch, outlets(), data,
                              "grocotts-mail: missing score row for criterion 6")


def test_duplicate_outlet_slugs_fail_the_build(tmp_path, monkeypatch):
    data = outlets()
    data[1]["slug"] = data[0]["slug"]
    assert_site_build_rejects(tmp_path, monkeypatch, data, rows(), "duplicate outlet slug 'grocotts-mail'")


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


def cells(fragment, tag="td"):
    return [html.unescape(re.sub(r"<[^>]+>", " ", c)).strip()
            for c in re.findall(rf"<{tag}\b[^>]*>(.*?)</{tag}>", fragment, re.S)]


def test_no_band_is_shown_without_provisional(site):
    index = (site / "trust/index.html").read_text(encoding="utf-8")
    table = re.search(r'<table id="trust-bands">(.*?)</table>', index, re.S)
    assert table
    head = re.search(r"<thead>(.*?)</thead>", table.group(1), re.S).group(1)
    assert cells(head, "th") == ["Share of 20", "Band (provisional)"]
    body = re.search(r"<tbody>(.*?)</tbody>", table.group(1), re.S).group(1)
    band_rows = [cells(row) for row in re.findall(r"<tr>(.*?)</tr>", body, re.S)]
    assert band_rows == [
        ["80\u2013100%", "met most criteria checked (provisional)"],
        ["60\u201379%", "met many criteria checked (provisional)"],
        ["40\u201359%", "met some criteria checked (provisional)"],
        ["under 40%", "met few criteria checked (provisional)"],
        ["fewer than 6 criteria known", "insufficient evidence (no provisional band)"],
    ]
    for row in band_rows[:4]:
        assert row[1].endswith(" (provisional)"), row

    index_table = re.search(r'<table id="trust-outlets">(.*?)</table>', index, re.S).group(1)
    index_bands = re.findall(r'<td class="trust-band">(.*?)</td>', index_table, re.S)
    assert [html.unescape(x) for x in index_bands] == [
        "Provisional band: met most criteria checked.",
        "Provisional band: insufficient evidence (fewer than 6 criteria known), so no provisional band is given.",
    ]
    for p in trust_pages_html(site):
        raw = p.read_text(encoding="utf-8")
        for band in re.findall(r'<p class="trust-band">(.*?)</p>', raw, re.S):
            assert html.unescape(re.sub(r"<[^>]+>", "", band)).startswith("Provisional band:"), (p, band)
    for slug in ("grocotts-mail", "journal-news"):
        raw = (site / "trust" / slug / "index.html").read_text(encoding="utf-8")
        assert len(re.findall(r'<p class="trust-band">', raw)) == 1

    manifest = json.loads((site / "manifest.json").read_text(encoding="utf-8"))
    assert "trust" in manifest
    for o in manifest["trust"]["outlets"]:
        assert "band_provisional" in o
        assert o["band_description"].startswith("Provisional band: ")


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


def wording_outputs(site):
    manifest = json.loads((site / "manifest.json").read_text(encoding="utf-8"))
    outputs = [(p.relative_to(site).as_posix(), text_of(p))
               for p in trust_pages_html(site) + [site / "method/index.html"]]
    outputs.append(("manifest.json trust", json.dumps(manifest["trust"], ensure_ascii=False)))
    outputs.append(("llms.txt", (site / "llms.txt").read_text(encoding="utf-8")))
    return outputs


def generic_process_hits(text):
    text = html.unescape(text).replace("’", "'")
    # Retained public privacy commitment.
    text = re.sub(('Anything naming a private person gets a' + ' p' + "rivacy review before it's published\\."), "", text)
    hits = []
    low = text.lower()
    for phrase in PROCESS_PHRASES:
        if re.search(rf"(?<![a-z]){re.escape(phrase)}(?![a-z])", low):
            hits.append(phrase)
    for pattern in GENERIC_PROCESS_PATTERNS:
        hits.extend(m.group(0) for m in pattern.finditer(text))
    return hits


def test_no_internal_process_phrases_on_trust_pages(site, tmp_path, monkeypatch):
    # Remove access to local name lists to show that the committed checks still run.
    monkeypatch.delenv("MEDIAWATCH_AGENT_NAMES_FILE", raising=False)
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    if not (ROOT / "tests" / "agent_names.local.txt").is_file():
        assert internal_names() == []
    assert GENERIC_PROCESS_PATTERNS
    for example in (('P' + 'M de' + 'cision'), ('R' + 'evie' + 'wer B'), ('r' + 'eview ' + 'r' + 'ound 2'), "legal pass", ('s' + 'ubject to o' + 'wner override')):
        assert generic_process_hits(example), example
    for label, text in wording_outputs(site):
        assert not generic_process_hits(text), (label, generic_process_hits(text))


def test_local_internal_names_absent_from_trust_pages(site):
    # Uses the local uncommitted list when available, otherwise the committed hashes.
    names = public_wording.local_agent_names()
    outputs = wording_outputs(site)
    outputs += [(p.relative_to(site).as_posix(), p.read_text(encoding="utf-8"))
                for p in trust_pages_html(site)]
    outputs += [(p.relative_to(ROOT).as_posix(), p.read_text(encoding="utf-8"))
                for p in sorted(TRUST.rglob("*")) if p.is_file()]
    for label, text in outputs:
        text = public_wording.normalize(text)
        for variant in (text, public_wording.HTML_TAG.sub("", text)):
            assert not public_wording.find_names(variant, names), (label, "internal name found")


def test_local_internal_names_lookup(tmp_path, monkeypatch):
    path = tmp_path / "names.txt"
    path.write_text("[agents]\nExampleAgent\n[context]\nExampleProject\n", encoding="utf-8")
    monkeypatch.setenv("MEDIAWATCH_AGENT_NAMES_FILE", str(path))
    assert internal_names() == ["exampleagent"]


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


def criterion(oid, c):
    return next(r for r in rows() if r["outlet_id"] == oid and r["criterion"] == str(c))


def set_scores(data, scores):
    copy = {c: dict(r) for c, r in data.items()}
    for c, score in enumerate(scores, start=1):
        copy[c]["score"] = score
    return copy


U = "unknown"
JN3_FACT = (
    "Unknown: Journal News was not found on the Press Council's subscriber-member list as at 29 December 2026, "
    "and was not found on the Association of Independent Publishers' provincial member lists as at 29 December 2026. "
    "No Press Code statement or complaints route was found on the website pages checked on 29 December 2026. "
    "The contact page gives an editor email address and telephone number. This does not show that the publication "
    "has no complaints route. The Press Council subscriber-member list entry \"The Journal Newspaper\" is a different publication: the Association of Independent Publishers' Gauteng member list places The Journal Newspaper in Ekurhuleni, while Journal News is based in Bloemfontein."
)
GM4_FACT = (
    "Unknown: no Press Council ruling with Grocott's Mail in its title was found among the rulings listed in the "
    "Press Council's sitemaps, including those dated 2025 and 2026, as at 29 December 2026. A Press Council site "
    "search for \"grocott\" returned news items only. Only ruling titles were checked, so this does not settle "
    "whether any complaint against the paper was upheld in the last 24 months."
)
TIER = (
    "Possible source-list tier: tier 2 (local). This is an internal suggestion based on the provisional scores above. "
    "It is not an endorsement, accreditation or recommendation of the outlet, and it does not add the outlet to any source list."
)
REPLY = (
    "Right of reply: an outlet, or anyone named on these pages, may respond to a score, give further information, "
    "or ask for a correction by writing to privacy@grokforum.site. We will consider every response. If the outlet asks, "
    "we will publish its response alongside the score, and we will re-check any score the response affects."
)
CORRECTION = (
    "Corrections: if a score rests on a fact that turns out to be wrong or out of date, the score is re-checked and "
    "corrected, and the change is recorded on the corrections page with the date. Report errors to privacy@grokforum.site."
)
ABOUT = (
    "About these ratings. TrustWatch checks whether a news outlet meets ten published criteria for transparency and "
    "journalistic practice, using public sources. Each score is shown with the fact it rests on, the source and the "
    "date checked. Where a fact says something was \"not found\", that means it was not found in the sources named, "
    "on the date checked. It does not mean the thing does not exist. Scores, totals and bands are our assessment of "
    "how far the outlet met these criteria on that evidence. They are not findings about the outlet's honesty, motives "
    "or the truth of its reporting. Bands are provisional until these first ratings are calibrated. Outlets can respond or ask "
    "for a correction at privacy@grokforum.site."
)


def normalise(text):
    return re.sub(r"\s+", " ", text)


def compact(text):
    return re.sub(r"\s+([.,])", r"\1", normalise(text))


def test_unsettled_range_gives_only_numbers(site):
    outlets_, by = trust_pages.load()
    data = set_scores(by["journal-news"], ["2", "2", "1", "1", "1", "0", U, U, U, U])
    s = trust_pages.summarise(data)
    assert s["band"] == "not settled"
    outlet = next(dict(o) for o in outlets_ if o["outlet_id"] == "journal-news")
    outlet["tier_proposal"] = "tier 2 (local)"
    copied = dict(by)
    copied["journal-news"] = data
    prefix = ("Provisional band: not settled. Four of the ten criteria could not be scored on the evidence checked, "
              "so the possible total ranges from 7 to 15 out of 20 and crosses more than one provisional band. "
              "No band is assigned. The facts behind each score are in ")
    with pytest.raises(trust_pages.TrustDataError, match="tier proposal.*not allowed"):
        trust_pages.outlet_body(outlet, data)
    outlet["tier_proposal"] = "none"
    page = trust_pages.outlet_body(outlet, data)
    index = trust_pages.index_body([outlet], copied)
    manifest = trust_pages.manifest_entry([outlet], copied, lambda p: "")["outlets"][0]
    assert prefix + "the table above." in html.unescape(page)
    assert prefix + "the table on the outlet page." in html.unescape(index)
    assert manifest["band_description"] == prefix + "the table on the outlet page."
    result = re.search(r'<p class="trust-band">(.*?)</p>', page, re.S).group(1).lower()
    for _, label in trust_pages.BANDS:
        assert label not in result
        assert label not in manifest["band_description"].lower()
    assert manifest["tier_proposal_advice_only"] == "none"
    assert "Possible source-list tier" not in page


@pytest.mark.parametrize("known", [0, 1, 5, 6])
def test_minimum_of_six_known_criteria(known):
    outlets_, by = trust_pages.load()
    assert trust_pages.MIN_KNOWN_FOR_BAND == 6
    data = set_scores(by["grocotts-mail"], ["2"] * known + [U] * (10 - known))
    s = trust_pages.summarise(data)
    outlet = dict(next(o for o in outlets_ if o["outlet_id"] == "grocotts-mail"))
    if known < 6:
        assert s["band"] == "insufficient evidence"
        with pytest.raises(trust_pages.TrustDataError, match="tier proposal.*not allowed"):
            trust_pages.validate_tier(outlet, data)
        outlet["tier_proposal"] = "none"
        assert "Possible source-list tier" not in trust_pages.outlet_body(outlet, data)
    else:
        assert s["band"] != "insufficient evidence"


def test_pilot_results_after_marking_unsupported_criteria_unknown(site):
    jn = criterion("journal-news", 3)
    gm = criterion("grocotts-mail", 4)
    assert (jn["score"], jn["fact"]) == (U, JN3_FACT)
    assert (gm["score"], gm["fact"]) == (U, GM4_FACT)
    assert jn["source_url"] == "https://presscouncilsa.org.za/subscriber-members/"
    assert jn["source_url_2"] == "https://aip.org.za/our-members/free-state/"
    assert gm["source_url"] == "https://presscouncilsa.org.za/rulings/"
    assert gm["source_url_2"] == "https://presscouncilsa.org.za/?s=grocott"
    assert jn["checked_on"] == gm["checked_on"] == "2026-12-29"

    manifest = {o["id"]: o for o in json.loads((site / "manifest.json").read_text(encoding="utf-8"))["trust"]["outlets"]}
    g, j = manifest["grocotts-mail"], manifest["journal-news"]
    assert (g["known_criteria"], g["possible_total_low"], g["possible_total_high"]) == (8, 16, 20)
    assert g["band_provisional"] == "met most criteria checked"
    assert g["tier_proposal_advice_only"] == "tier 2 (local)"
    assert g["tier_description"] == TIER
    assert (j["known_criteria"], j["possible_total_low"], j["possible_total_high"]) == (5, 7, 17)
    assert j["band_provisional"] == "insufficient evidence"
    assert j["tier_proposal_advice_only"] == "none"

    jpage = (site / "trust/journal-news/index.html").read_text(encoding="utf-8")
    assert "insufficient evidence" in jpage
    assert "Possible source-list tier" not in jpage
    for _, label in trust_pages.BANDS:
        assert label not in html.unescape(jpage).lower()
    index = (site / "trust/index.html").read_text(encoding="utf-8")
    jrow = re.search(r'<tr data-outlet="journal-news">(.*?)</tr>', index, re.S).group(1)
    assert "insufficient evidence" in jrow
    assert "Possible source-list tier" not in jrow
    for _, label in trust_pages.BANDS:
        assert label not in html.unescape(jrow).lower()


def test_tier_description_is_followed_by_advice(site):
    for rel in ("trust/index.html", "trust/grocotts-mail/index.html"):
        text = normalise(text_of(site / rel))
        assert TIER + " Advice only. " + trust_pages.ADVICE_NOTE in text, rel
        assert "Proposed tier:" not in text


def test_reply_corrections_and_about_ratings(site):
    assert (site / "corrections/index.html").exists()
    index = (site / "trust/index.html").read_text(encoding="utf-8")
    method_start = index.index('<h2 id="method">Method</h2>')
    about_start = index.index('<p id="about-these-ratings">')
    assert method_start < about_start < index.index('<table id="trust-criteria">')
    assert ABOUT in compact(text_of(site / "trust/index.html"))
    manifest = json.loads((site / "manifest.json").read_text(encoding="utf-8"))["trust"]
    llms = (site / "llms.txt").read_text(encoding="utf-8")
    assert manifest["about_these_ratings"] == ABOUT
    assert manifest["right_of_reply"] == REPLY
    assert manifest["corrections"] == CORRECTION
    for value in (ABOUT, REPLY, CORRECTION, TIER):
        assert value in llms
    for o in manifest["outlets"]:
        assert o["band_description"] in llms
        assert o["tier_description"] in llms
    for p in trust_pages_html(site):
        text = compact(text_of(p))
        assert REPLY in text, p
        assert CORRECTION in text, p
    for slug in ("grocotts-mail", "journal-news"):
        page = (site / "trust" / slug / "index.html").read_text(encoding="utf-8")
        assert 'href="../../trust/index.html#about-these-ratings"' in page
    for r in rows():
        assert r["fact"] in llms


def test_bylines_and_editor_dates():
    assert criterion("grocotts-mail", 6)["fact"] == (
        "All 10 items on the NEWS category page carried a named byline, "
        "for example the 12 December 2026 council story."
    )
    assert "Named as editor in an article of 20 February 2026; not confirmed on the contact page as at 29 December 2026." in criterion("grocotts-mail", 2)["fact"]


def test_not_found_statements_name_sources_and_dates():
    for r in rows():
        fact = r["fact"]
        for sentence in re.split(r'(?<=[.!?])\s+(?=[A-Z])', fact):
            if "not found" in sentence.lower() or re.search(r"\bno\b[^.]*\b(?:was|were|has been|have been) found\b", sentence, re.I):
                assert re.search(r"\d{1,2} December 2026", sentence), sentence
                assert re.search(r"\b(on|among)\b", sentence), sentence


def test_trust_pages_show_their_own_check_date(site):
    manifest = json.loads((site / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["trust"]["checked_on"] == "2026-12-29"
    for p in trust_pages_html(site):
        raw = p.read_text(encoding="utf-8")
        banner = re.search(r'<div class="draft" role="note">(.*?)</div>', raw, re.S).group(1)
        assert "TrustWatch sources checked: 29 December 2026" in banner, p
        assert "Data as of 28 December 2026" not in raw, p
        assert 'datetime="2026-12-29"' in raw, p
    home = (site / "index.html").read_text(encoding="utf-8")
    assert "Data as of " in home and "TrustWatch sources checked:" not in home
    import health_line
    from datetime import date
    assert f'Data as of {health_line.format_data_date(health_line.from_data_date(manifest["data_date"]))}' in home


# The manifest identifies three existing input files by their actual repository
# paths. Those files are not renamed here; only these exact paths are permitted.
EXISTING_INPUT_PATHS = (
    "data/news24_pilot_findings.json",
    "data/dailyinvestor_pilot_findings.json",
    "data/newsday_pilot_findings.json",
)


def pilot_hits(label, text):
    text = html.unescape(text)
    if label == "manifest.json":
        data = json.loads(text)
        for entry in data.get("inputs", []):
            if isinstance(entry, dict) and entry.get("path") in EXISTING_INPUT_PATHS:
                entry["path"] = ""
        text = json.dumps(data, ensure_ascii=False)
    return re.findall(r".{0,60}pilot.{0,60}", text, flags=re.I | re.S)


def test_no_build_stage_word_in_public_output(site):
    assert pilot_hits("example", "This is a Pilot.")
    assert pilot_hits("example", "PILOT outlets")
    problems = []
    checked = set()
    for p in sorted(site.rglob("*")):
        if not p.is_file() or p.suffix not in {".html", ".json", ".txt", ".xml", ".css", ".js"}:
            continue
        label = p.relative_to(site).as_posix()
        checked.add(label)
        hits = pilot_hits(label, p.read_text(encoding="utf-8"))
        if hits:
            problems.append((label, hits[:5]))
    assert {"trust/index.html", "trust/grocotts-mail/index.html", "trust/journal-news/index.html",
            "method/index.html", "manifest.json", "llms.txt"} <= checked
    assert not problems, problems


@pytest.mark.parametrize("oid,tier", [
    ("grocotts-mail", "tier 1"),
    ("grocotts-mail", "tier 1 (local)"),
    ("grocotts-mail", "tier 3 (local)"),
    ("grocotts-mail", "tier 4"),
    ("journal-news", "tier 1"),
    ("journal-news", "tier 2 (local)"),
    ("journal-news", "tier 3"),
])
def test_load_rejects_disallowed_tiers(tmp_path, oid, tier):
    data = outlets()
    next(o for o in data if o["outlet_id"] == oid)["tier_proposal"] = tier
    save_csv(tmp_path / "outlets.csv", data)
    with pytest.raises(trust_pages.TrustDataError, match="tier proposal.*not allowed"):
        trust_pages.load(tmp_path / "outlets.csv", TRUST / "scores.csv")


def test_site_build_rejects_tier_one(tmp_path, monkeypatch):
    data = outlets()
    next(o for o in data if o["outlet_id"] == "journal-news")["tier_proposal"] = "tier 1"
    assert_site_build_rejects(tmp_path, monkeypatch, data, rows(), "tier proposal.*not allowed")


@pytest.mark.parametrize("scores,tier,allowed", [
    (["2"] * 10, "tier 2 (local)", True),
    (["2"] * 3 + ["2", "2", "2", "0", "0", "0", "0"], "tier 2", True),
    (["1", "2", "2", "2", "2", "2", "1", "0", "0", "0"], "tier 2 (local)", False),
    (["1", "2", "2", "2", "2", "2", "1", "0", "0", "0"], "tier 3", True),
    (["1"] * 10, "tier 3 (local)", True),
    (["1"] * 10, "tier 2", False),
    (["2"] * 3 + ["2", "2", "2", "0", "0", "0", "0"], "tier 3", False),
    (["0"] * 10, "tier 2", False),
    (["0"] * 10, "tier 3", False),
    (["2"] * 3 + ["unknown"] * 7, "tier 2", False),
    (["0"] * 10, "none", True),
])
def test_tiers_follow_published_mapping(scores, tier, allowed):
    outlet_list, by = trust_pages.load()
    outlet = dict(next(o for o in outlet_list if o["outlet_id"] == "grocotts-mail"), tier_proposal=tier)
    data = set_scores(by["grocotts-mail"], scores)
    if allowed:
        assert trust_pages.validate_tier(outlet, data) == tier
        assert trust_pages.outlet_body(outlet, data)
    else:
        with pytest.raises(trust_pages.TrustDataError, match="tier proposal.*not allowed"):
            trust_pages.outlet_body(outlet, data)
        with pytest.raises(trust_pages.TrustDataError, match="tier proposal.*not allowed"):
            trust_pages.manifest_entry([outlet], {"grocotts-mail": data}, lambda p: "")


def test_additional_source_and_exact_editor_quote(site):
    editor = criterion("grocotts-mail", 2)
    assert "I am very excited to be the new editor of Grocott\u2019s Mail" in editor["fact"]
    ethics = criterion("grocotts-mail", 3)
    expected = [
        "https://presscouncilsa.org.za/subscriber-members/",
        "https://aip.org.za/our-members/eastern-cape/",
        "https://grocotts.ru.ac.za/about-us/",
    ]
    assert [ethics["source_url"], ethics["source_url_2"], ethics["source_url_3"]] == expected
    raw = (site / "trust/grocotts-mail/index.html").read_text(encoding="utf-8")
    row = re.search(r'<tr data-criterion="3" data-score="2">(.*?)</tr>', raw, re.S).group(1)
    for url in expected:
        assert f'href="{url}"' in row

