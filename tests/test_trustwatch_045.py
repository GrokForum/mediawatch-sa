"""Tests for TrustWatch band labels, replies and rating presentation (CHG-MW-045)."""
from __future__ import annotations

import csv
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402
import trust_pages  # noqa: E402


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    out = tmp_path_factory.mktemp("trust045") / "_site"
    build_site.build(out)
    return out


def normalise(text: str) -> str:
    text = html.unescape(text)
    text = re.sub(r"<[^>]*>", " ", text)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


OLD = re.compile(
    r"(?:high|low)[\s_\-]+trust|generally[\s_\-]+trustworthy|mixed,?[\s_\-]+use[\s_\-]+with[\s_\-]+corroboration",
    re.I,
)


def old_labels(raw: str) -> list[str]:
    raw = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), raw)
    raw = html.unescape(raw)
    raw = re.sub("[\u200b\u200c\u200d\ufeff]", "", raw)
    variants = (raw, re.sub(r"<[^>]*>", " ", raw), re.sub(r"<[^>]*>", "", raw))
    return [m.group(0) for v in variants for m in OLD.finditer(v)]


def test_new_band_labels_on_trust_pages(site):
    index = (site / "trust/index.html").read_text(encoding="utf-8")
    table = re.search(r'<table id="trust-bands">(.*?)</table>', index, re.S).group(1)
    rows = re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", table)
    assert rows[:4] == [
        ("80–100%", "met most criteria checked (provisional)"),
        ("60–79%", "met many criteria checked (provisional)"),
        ("40–59%", "met some criteria checked (provisional)"),
        ("under 40%", "met few criteria checked (provisional)"),
    ]
    expected = "Provisional band: met most criteria checked."
    outlet = (site / "trust/grocotts-mail/index.html").read_text(encoding="utf-8")
    assert expected in normalise(index)
    assert expected in normalise(outlet)
    journal = normalise((site / "trust/journal-news/index.html").read_text(encoding="utf-8"))
    assert "Provisional band: insufficient evidence" in journal

    manifest = {o["id"]: o for o in json.loads((site / "manifest.json").read_text(encoding="utf-8"))["trust"]["outlets"]}
    g = manifest["grocotts-mail"]
    assert (g["possible_total_low"], g["possible_total_high"]) == (16, 20)
    assert g["band_provisional"] == "met most criteria checked"
    assert g["band_description"] == expected
    assert g["tier_proposal_advice_only"] == "tier 2 (local)"
    j = manifest["journal-news"]
    assert (j["possible_total_low"], j["possible_total_high"]) == (7, 17)
    assert j["band_provisional"] == "insufficient evidence"
    assert expected in (site / "llms.txt").read_text(encoding="utf-8")


@pytest.mark.parametrize("score,label", [
    ("2", "met most criteria checked"),
    ("1", "met some criteria checked"),
    ("0", "met few criteria checked"),
])
def test_each_outlet_band_is_rendered_as_provisional(score, label):
    outlets, by = trust_pages.load()
    outlet = dict(outlets[0], tier_proposal="none")
    rows = {c: dict(r, score=score) for c, r in by[outlet["outlet_id"]].items()}
    assert f"Provisional band: {label}." in normalise(trust_pages.outlet_body(outlet, rows))
    assert f"Provisional band: {label}." in normalise(trust_pages.index_body([outlet], {outlet["outlet_id"]: rows}))


def test_old_band_labels_absent_from_public_output(site):
    problems = []
    checked = set()
    for p in sorted(site.rglob("*")):
        if p.is_file() and p.suffix in {".html", ".json", ".txt", ".xml", ".css", ".js"}:
            rel = p.relative_to(site).as_posix()
            checked.add(rel)
            hits = old_labels(p.read_text(encoding="utf-8"))
            if hits:
                problems.append((rel, hits))
    assert {"trust/index.html", "trust/grocotts-mail/index.html", "trust/journal-news/index.html",
            "manifest.json", "llms.txt", "method/index.html"} <= checked
    assert not problems, problems


@pytest.mark.parametrize("sample", [
    "high trust", "LOW TRUST", "high&nbsp;trust", "high&#32;trust",
    "high <b>trust</b>", "lo<b>w</b> trust", "low_trust", "generally trustworthy",
    "mixed, use with corroboration",
])
def test_old_band_label_check_detects_variants(sample):
    assert old_labels(sample)


def test_corrections_page_has_trustwatch_reply_paragraph(site):
    raw = (site / "corrections/index.html").read_text(encoding="utf-8")
    bias, sep, trust = raw.partition('<h2 id="trustwatch">TrustWatch ratings</h2>')
    assert sep
    assert "<h2>Bias findings</h2>" in bias
    bias_text = normalise(bias)
    assert "Name the finding ID (for example <code>F-DI-01</code>) and say what is wrong." in bias
    assert "Link or attach the evidence you rely on." in bias_text
    assert "Say whether you want your reply published alongside the finding." in bias_text
    assert "Accepted corrections are recorded as a new, dated score run. Earlier scores are not silently rewritten. Replies to bias findings are never published automatically." in bias_text
    paragraph = re.search(r"<p>(.*?)</p>", trust, re.S).group(1)
    text = html.unescape(re.sub(r"<[^>]*>", "", paragraph))
    assert text == "For TrustWatch ratings, an outlet or anyone named on a TrustWatch page may respond or ask for a correction by writing to privacy@grokforum.site. If the outlet asks, we will publish its response alongside the score, and we will re-check any score the response affects. You can identify the rating by linking to the TrustWatch outlet page and naming the criterion; no finding ID is needed."
    assert '<a href="mailto:privacy@grokforum.site">privacy@grokforum.site</a>' in paragraph
    assert 'href="../trust/index.html"' in paragraph
    for p in (site / "trust").rglob("*.html"):
        assert "If the outlet asks, we will publish its response alongside the score, and we will re-check any score the response affects." in normalise(p.read_text(encoding="utf-8"))


def test_journal_news_ethics_row_links_its_sources(site):
    raw = (site / "trust/journal-news/index.html").read_text(encoding="utf-8")
    row = re.search(r'<tr data-criterion="3" data-score="unknown">(.*?)</tr>', raw, re.S).group(1)
    fact = re.search(r'<td class="trust-fact">(.*?)</td>', row, re.S).group(1)
    sources = re.search(r'<td class="trust-source">(.*?)</td>', row, re.S).group(1)
    assert 'href="https://presscouncilsa.org.za/subscriber-members/"' in fact
    assert "Press Council subscriber-member list" in normalise(fact)
    assert 'href="https://www.journalnews.co.za/contact"' in sources
    assert 'href="https://presscouncilsa.org.za/subscriber-members/"' in sources
    assert 'href="https://aip.org.za/our-members/free-state/"' in sources
    aip = "https://aip.org.za/our-members/gauteng/"
    assert f'href="{aip}"' in fact
    assert f'href="{aip}"' in sources
    assert "places The Journal Newspaper in Ekurhuleni, while Journal News is based in Bloemfontein." in normalise(fact)
    assert aip in (site / "llms.txt").read_text(encoding="utf-8")


def test_corrections_criterion_states_zero_and_unknown(site):
    raw = (site / "trust/index.html").read_text(encoding="utf-8")
    table = re.search(r'<table id="trust-criteria">(.*?)</table>', raw, re.S).group(1)
    row = re.search(r'<tr data-criterion="5">(.*?)</tr>', table, re.S).group(1)
    assert "A published corrections policy together with visible corrections scores 2; only one of the two scores 1; if the outlet confirms, or other evidence shows, that the outlet had no corrections policy and made no corrections as at the date checked, the score is 0; otherwise, if neither was found on the sources checked, the score is unknown." in normalise(row)
    assert trust_pages.CRITERIA[5][1] == "A published corrections policy together with visible corrections scores 2; only one of the two scores 1; if the outlet confirms, or other evidence shows, that the outlet had no corrections policy and made no corrections as at the date checked, the score is 0; otherwise, if neither was found on the sources checked, the score is unknown."


def test_refresh_cadence_and_trust_footer_dates(site):
    manifest = json.loads((site / "manifest.json").read_text(encoding="utf-8"))
    for p in (site / "trust").rglob("*.html"):
        raw = p.read_text(encoding="utf-8")
        stamp = re.search(r'<p class="build-stamp">(.*?)</p>', raw, re.S).group(1)
        assert "TrustWatch data date 2026-12-29" in normalise(stamp)
        assert "2026-12-28" not in stamp
        health = re.search(r'<p class="health-line".*?</p>', raw, re.S).group(0)
        assert 'data-cadence="six-monthly"' in health
        assert "TrustWatch ratings are re-checked every 6 months." in health
    home = (site / "index.html").read_text(encoding="utf-8")
    stamp = re.search(r'<p class="build-stamp">(.*?)</p>', home, re.S).group(1)
    assert f'data date {manifest["data_date"]}' in normalise(stamp)
    assert "TrustWatch data date" not in stamp
    assert 'data-cadence="weekly"' in home
    assert "Bias data is updated weekly, normally on Monday mornings (SAST)." in home


def test_six_month_refresh_deadline(site):
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not installed")
    script = r"""
const fs = require('fs');
const vm = require('vm');
const ctx = {};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(process.argv[1], 'utf8'), ctx);
const h = ctx.WatchHealthLine;
const d = (day, cadence) => h.deadline(new Date(day + 'T00:00:00+02:00'), cadence, 18, 0).toISOString();
console.log(JSON.stringify([
  d('2026-12-29', 'six-monthly'),
  d('2026-08-31', 'six-monthly'),
  d('2026-12-29', 'weekly')
]));
"""
    out = subprocess.run(
        [node, "-e", script, str(site / "assets/health-line.js")],
        check=True, capture_output=True, text=True,
    )
    assert json.loads(out.stdout) == [
        "2027-06-28T22:00:00.000Z",
        "2027-02-27T22:00:00.000Z",
        "2027-01-04T22:00:00.000Z",
    ]


def test_reader_facing_method_and_coverage_wording(site):
    for p in site.rglob("*"):
        if p.is_file() and p.suffix in {".html", ".json", ".txt", ".xml"}:
            raw = p.read_text(encoding="utf-8").lower()
            for phrase in ("chg-mw-008", "phase-2 coverage gate", "open " + "owner decision"):
                assert phrase not in raw, (p, phrase)



@pytest.mark.parametrize("line,slug", [(6, "grocotts-mail"), (16, "journal-news")])
def test_existing_unknown_corrections_rows_render_as_unknown(site, line, slug):
    with (ROOT / "data/trust/scores.csv").open(encoding="utf-8", newline="") as fh:
        data = list(csv.DictReader(fh))
    row = data[line - 2]
    assert (row["outlet_id"], row["criterion"], row["score"]) == (slug, "5", "unknown")
    raw = (site / "trust" / slug / "index.html").read_text(encoding="utf-8")
    rendered = re.search(r'<tr data-criterion="5" data-score="([^"]+)">(.*?)</tr>', raw, re.S)
    assert rendered and rendered.group(1) == "unknown"
    assert '<td class="trust-score">unknown</td>' in rendered.group(2)
    assert normalise(row["fact"]) in normalise(rendered.group(2))
    llms = (site / "llms.txt").read_text(encoding="utf-8")
    assert f"- 5. Corrections practice: unknown. {row['fact']}" in llms


@pytest.mark.parametrize("fact,allowed", [
    ("Unknown: the outlet had no corrections policy and made no corrections.", False),
    ("  unknown - see the website.", False),
    ("A corrections policy was not found on the website on 29 December 2026.", False),
    ("No corrections policy or correction notice was found on the website on 29 December 2026.", False),
    ("We found no corrections policy. We did not find any corrections.", False),
    ("The website was checked on 29 December 2026. No corrections were found.", False),
    ("The editor confirmed that the outlet had no corrections policy and made no corrections as at 29 December 2026.", True),
    ("The outlet's records show that it had no corrections policy and made no corrections as at 29 December 2026. No corrections notice was found on its website.", True),
])
def test_corrections_zero_requires_evidence_of_absence(tmp_path, fact, allowed):
    with (ROOT / "data/trust/scores.csv").open(encoding="utf-8", newline="") as fh:
        data = list(csv.DictReader(fh))
    row = next(r for r in data if r["outlet_id"] == "journal-news" and r["criterion"] == "5")
    row.update(score="0", fact=fact)
    path = tmp_path / "scores.csv"
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)
    outlets = ROOT / "data/trust/outlets.csv"
    if allowed:
        _, by = trust_pages.load(outlets, path)
        assert by["journal-news"][5]["score"] == "0"
    else:
        with pytest.raises(trust_pages.TrustDataError, match="criterion 5.*score 0"):
            trust_pages.load(outlets, path)


def test_corrections_zero_on_existing_facts_fails_site_build(tmp_path, monkeypatch):
    with (ROOT / "data/trust/scores.csv").open(encoding="utf-8", newline="") as fh:
        data = list(csv.DictReader(fh))
    row = next(r for r in data if r["outlet_id"] == "journal-news" and r["criterion"] == "5")
    row["score"] = "0"
    row["fact"] = row["fact"].removeprefix("Unknown: ")
    path = tmp_path / "scores.csv"
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)
    original = trust_pages.load
    monkeypatch.setattr(trust_pages, "load", lambda: original(ROOT / "data/trust/outlets.csv", path))
    with pytest.raises(build_site.BuildError, match="criterion 5.*score 0"):
        build_site.build(tmp_path / "site")


def test_removed_change_identifiers_are_absent_from_public_output(site):
    for p in site.rglob("*"):
        if p.is_file():
            raw = p.read_text(encoding="utf-8")
            assert "CHG-MW-030b" not in raw, p
            assert "RFC-CHG-MW-002" not in raw, p
    for rel in ("method/index.html", "p/news24/index.html"):
        assert "not a random pick; kept out of neutral_random" in normalise((site / rel).read_text(encoding="utf-8")), rel
