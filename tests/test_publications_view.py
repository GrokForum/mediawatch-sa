"""CHG-MW-038 / CHG-MW-039: Publications page counts, statuses, §5a.5 separation and dynamic samples.

Each expected count is recomputed here from data/*.json independently of the builder.
"""
import csv
import json
import re
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402

DATA = ROOT / "data"
KEYS = (
    "articles_coded_free_text",
    "articles_coded_free_portion",
    "coded_clean",
    "findings_shown_free_text",
    "findings_shown_free_portion",
    "excluded_paywalled",
)


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("pubs") / "_site"
    build_site.build(out)
    return out


def _excluded_ids():
    return set(build_site.load()[3])


def _sample(article, pid):
    if pid in ("iol", "ewn"):
        return "error_watch"
    algo = article.get("algorithm_id") or ""
    if algo.startswith("neutral_random_"):
        return algo
    for k, v in article.items():
        if v and re.fullmatch(r"v\d+_draw", k):
            return f"neutral_random_{k[:-5]}"
    return "earlier"


def _is_excluded_paywalled(article, has_shown):
    if has_shown or article.get("visible_scope") == "free_portion":
        return False
    acc = (article.get("access") or "").strip()
    if acc in build_site.FREE_ACCESS:
        return False
    if not acc:
        note = ((article.get("access_note") or "") + " " + (article.get("note") or "")).lower()
        return ("paywall" in note) or ("wayback" in note)
    return True


def expected_counts():
    excluded = _excluded_ids()
    result = {}
    for pid, fn in build_site.FINDINGS_FILES.items():
        doc = json.loads((DATA / fn).read_text(encoding="utf-8"))
        arts = {a["id"]: a for a in doc.get("articles", [])}
        f_by_art = defaultdict(list)
        for f in doc["findings"]:
            if f.get("article_id"):
                f_by_art[f["article_id"]].append(f["id"])
        per = defaultdict(Counter)
        seen_urls = set()
        for a in arts.values():
            s = _sample(a, pid)
            ids = f_by_art.get(a["id"], [])
            shown = [i for i in ids if i not in excluded]
            if _is_excluded_paywalled(a, bool(shown)):
                continue
            url = (a.get("url") or "").strip()
            if url and url in seen_urls and not shown:
                continue
            if url:
                seen_urls.add(url)
            if a.get("visible_scope") == "free_portion":
                per[s]["articles_coded_free_portion"] += 1
            else:
                per[s]["articles_coded_free_text"] += 1
            if not ids:
                per[s]["coded_clean"] += 1
        for f in doc["findings"]:
            a = arts.get(f.get("article_id"))
            s = _sample(a, pid) if a is not None else ("public_posts" if f.get("public_post_id") else "earlier")
            if f["id"] in excluded:
                per[s]["excluded_paywalled"] += 1
            elif f.get("visible_scope") == "free_portion":
                per[s]["findings_shown_free_portion"] += 1
            else:
                per[s]["findings_shown_free_text"] += 1
        result[pid] = {k: dict(v) for k, v in per.items() if any(v.get(c, 0) > 0 for c in KEYS)}
    return result


def _rows(html_text, table_id):
    m = re.search(r'<table id="' + table_id + r'">(.*?)</table>', html_text, re.S)
    assert m, table_id
    rows = []
    for tr in re.findall(r"<tr([^>]*)>(.*?)</tr>", m.group(1), re.S):
        attrs, body = tr
        if "data-outlet" not in attrs:
            continue
        row = {"outlet": re.search(r'data-outlet="([^"]+)"', attrs).group(1)}
        sm = re.search(r'data-sample="([^"]+)"', attrs)
        if sm:
            row["sample"] = sm.group(1)
        for k, v in re.findall(r'data-count="([^"]+)">(?:<strong>)?(\d+)', body):
            row[k] = int(v)
        st = re.search(r'data-status="([^"]+)"', body)
        if st:
            row["status"] = st.group(1)
        row["html"] = body
        rows.append(row)
    return rows


def test_cumulative_counts_match_data_and_separate_free_portion(built):
    exp = expected_counts()
    rows = {r["outlet"]: r for r in _rows((built / "index.html").read_text(encoding="utf-8"), "outlets-coded")}
    assert set(exp) <= set(rows)
    grand = Counter()
    for pid, per in exp.items():
        tot = Counter()
        for c in per.values():
            tot.update(c)
        for k in KEYS:
            assert rows[pid].get(k, 0) == tot[k], (pid, k, rows[pid], tot)
        grand.update(tot)
    for k in KEYS:
        assert rows["__total__"][k] == grand[k], k
    # METHODOLOGY 5a.5: News24 free-text and free-portion counts stay separate (never blended).
    assert rows["news24"]["articles_coded_free_text"] == 84
    assert rows["news24"]["articles_coded_free_portion"] == 52
    assert rows["news24"]["findings_shown_free_text"] == 46
    assert rows["news24"]["findings_shown_free_portion"] == 3


def test_breakdown_counts_match_data(built):
    exp = expected_counts()
    rows = _rows((built / "index.html").read_text(encoding="utf-8"), "outlets-by-sample")
    got = {(r["outlet"], r["sample"]): r for r in rows}
    want = {(pid, s) for pid, per in exp.items() for s in per}
    assert set(got) == want
    for (pid, s), r in got.items():
        for k in KEYS:
            assert r.get(k, 0) == exp[pid][s].get(k, 0), (pid, s, k)


def test_breakdown_sums_to_cumulative(built):
    text = (built / "index.html").read_text(encoding="utf-8")
    cum = {r["outlet"]: r for r in _rows(text, "outlets-coded")}
    sums = defaultdict(Counter)
    for r in _rows(text, "outlets-by-sample"):
        for k in KEYS:
            sums[r["outlet"]][k] += r.get(k, 0)
    for pid, c in sums.items():
        for k in KEYS:
            assert cum[pid].get(k, 0) == c[k], (pid, k)


def test_every_registered_outlet_is_listed_once(built):
    text = (built / "index.html").read_text(encoding="utf-8")
    pubs = {r["id"] for r in csv.DictReader((DATA / "publications.csv").open(encoding="utf-8"))}
    coded = [r["outlet"] for r in _rows(text, "outlets-coded") if r["outlet"] != "__total__"]
    other = [r["outlet"] for r in _rows(text, "outlets-not-coded")]
    assert len(coded) == len(set(coded)) and len(other) == len(set(other))
    assert not set(coded) & set(other)
    assert set(coded) | set(other) == pubs


def test_status_split_and_retired_gate_on_home_and_publication_pages(built):
    text = (built / "index.html").read_text(encoding="utf-8")
    rows = {r["outlet"]: r for r in _rows(text, "outlets-coded")}
    expected_status = {
        "news24": build_site.STATUS_SCORED,
        "newsday": build_site.STATUS_SCORED,
        "daily_investor": build_site.STATUS_SCORED_PROVISIONAL,
        "daily_maverick": build_site.STATUS_BELOW,
        "citizen": build_site.STATUS_BELOW,
        "groundup": build_site.STATUS_BELOW,
        "iol": build_site.STATUS_BELOW,
        "ewn": build_site.STATUS_BELOW,
    }
    for pid, want in expected_status.items():
        assert rows[pid]["status"] == want, (pid, rows[pid]["status"], want)
        page = (built / "p" / pid / "index.html").read_text(encoding="utf-8")
        assert f'data-status="{want}"' in page, (pid, want)
        assert "Scorecard by named actor" in page
        assert "Scores not published" not in page

    other = {r["outlet"]: r for r in _rows(text, "outlets-not-coded")}
    collectors = json.loads((DATA / "collectors.json").read_text(encoding="utf-8"))["outlets"]
    for pid, r in other.items():
        if pid == "city_press":
            assert r["status"] == build_site.STATUS_CLOSED
        elif pid in collectors:
            assert r["status"] == build_site.STATUS_COLLECTED
            if collectors[pid].get("visible_scope") == "free_portion":
                assert "Yes (free portion)" in r["html"]
        else:
            assert r["status"] == build_site.STATUS_NOT_COLLECTED


def test_pilot_framing_removed_and_table_note_explains_counts(built):
    text = (built / "index.html").read_text(encoding="utf-8")
    visible = re.sub(r"<[^>]+>", " ", text)
    for phrase in ("Pilot publications", "Phase 2 (not yet past the coverage gate)",
                   "Error watch (outside the pilot sample)", "register (pilot)",
                   "scored three-outlet pilot", "scored pilot covers three outlets",
                   "Scores held by the coverage gate"):
        assert phrase not in visible, phrase
    assert "Data as of" in visible
    assert "one article can carry several findings" in visible
    assert "counts findings (not articles)" in visible
    assert "separate columns and never blended" in visible


def test_dynamic_v7_sample_and_counts_change_when_data_changes(tmp_path, monkeypatch):
    """Adding a coded-clean v7 article changes the count AND adds a neutral_random_v7 row dynamically."""
    data_copy = tmp_path / "data"
    shutil.copytree(DATA, data_copy)
    fn = data_copy / build_site.FINDINGS_FILES["groundup"]
    doc = json.loads(fn.read_text(encoding="utf-8"))
    base = dict(doc["articles"][-1])
    base["id"] = "A-TEST-V7-EXTRA-CLEAN"
    base["url"] = base["url"] + "#test-v7-extra"
    base["algorithm_id"] = "neutral_random_v7"
    base.pop("v1_draw", None)
    doc["articles"].append(base)
    fn.write_text(json.dumps(doc), encoding="utf-8")
    monkeypatch.setattr(build_site, "DATA", data_copy)
    out = tmp_path / "_site"
    build_site.build(out)
    html_text = (out / "index.html").read_text(encoding="utf-8")
    rows = {r["outlet"]: r for r in _rows(html_text, "outlets-coded")}
    real = {r["outlet"]: r for r in _rows(Path(_real_index(tmp_path)).read_text(encoding="utf-8"), "outlets-coded")}
    assert rows["groundup"]["articles_coded_free_text"] == real["groundup"]["articles_coded_free_text"] + 1
    assert rows["groundup"]["coded_clean"] == real["groundup"]["coded_clean"] + 1
    b_rows = _rows(html_text, "outlets-by-sample")
    assert any(r["outlet"] == "groundup" and r["sample"] == "neutral_random_v7" for r in b_rows)


def test_outlet_with_zero_coded_rows_moves_to_not_coded_table(tmp_path, monkeypatch):
    """Outlets enter the coded table by count, not by whether a findings file exists."""
    data_copy = tmp_path / "data"
    shutil.copytree(DATA, data_copy)
    fn = data_copy / build_site.FINDINGS_FILES["groundup"]
    doc = json.loads(fn.read_text(encoding="utf-8"))
    doc["articles"] = []
    doc["findings"] = []
    fn.write_text(json.dumps(doc), encoding="utf-8")
    monkeypatch.setattr(build_site, "DATA", data_copy)
    out = tmp_path / "_site"
    build_site.build(out)
    html_text = (out / "index.html").read_text(encoding="utf-8")
    coded = {r["outlet"] for r in _rows(html_text, "outlets-coded")}
    other = {r["outlet"] for r in _rows(html_text, "outlets-not-coded")}
    assert "groundup" not in coded
    assert "groundup" in other


def _real_index(tmp_path):
    out = tmp_path / "_real"
    saved = build_site.DATA
    try:
        build_site.DATA = DATA
        build_site.build(out)
    finally:
        build_site.DATA = saved
    return str(out / "index.html")


def test_indexing_stays_off(built):
    assert (built / "robots.txt").read_text(encoding="utf-8") == "User-agent: *\nDisallow: /\n"
    page = (built / "index.html").read_text(encoding="utf-8")
    assert re.search(r'<meta name="robots" content="noindex, ?nofollow"', page)
