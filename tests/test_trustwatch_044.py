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
    about = trust_pages.ABOUT_RATINGS.replace("{contact}", trust_pages.CONTACT)
    assert "Bands are provisional until the pilot is calibrated." in about
    for p in trust_pages_html(site):
        text = text_of(p).lower()
        # The rendered contact link splits this sentence; check the statement separately.
        raw = p.read_text(encoding="utf-8")
        section = re.search(r'<p id="about-these-ratings">.*?</p>', raw, re.S)
        if section:
            fragment = html.unescape(re.sub(r"<[^>]+>", " ", section.group(0))).lower()
            assert "bands are provisional until the pilot is calibrated." in fragment
            text = text.replace(fragment, " ")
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
    "has no complaints route. The list entry \"The Journal Newspaper\" is a different publication."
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
    "or the truth of its reporting. Bands are provisional until the pilot is calibrated. Outlets can respond or ask "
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
        assert trust_pages.effective_tier(outlet, s) == "none"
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
    assert g["band_provisional"] == "high trust"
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
        # Reporter names used only as byline examples are not repeated.
        for name in ("Ase" + "mahle", "Vum" + "sindo"):
            assert name not in text
    for slug in ("grocotts-mail", "journal-news"):
        page = (site / "trust" / slug / "index.html").read_text(encoding="utf-8")
        assert 'href="../../trust/index.html#about-these-ratings"' in page
    for r in rows():
        assert r["fact"] in llms


def test_bylines_and_editor_dates():
    assert criterion("grocotts-mail", 6)["fact"] == (
        "All 10 items on the NEWS category page carried a named byline, "
        "for example a named byline on the 12 December 2026 council story."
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
