"""CHG-MW-038: the Publications page counts come from the data files, not hand-typed text.

Each expected count is recomputed here from data/*.json independently of the builder.
"""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402

DATA = ROOT / "data"


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("pubs") / "_site"
    build_site.build(out)
    return out


def _excluded_ids():
    # Same exclusion set the builder uses (paywall register detection plus the listed exclusions).
    return set(build_site.load()[3])


def _sample(article, pid):
    if pid in ("iol", "ewn"):
        return "error_watch"
    algo = article.get("algorithm_id") or ""
    if algo.startswith("neutral_random_"):
        return algo
    return "earlier"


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
        for a in arts.values():
            s = _sample(a, pid)
            ids = f_by_art.get(a["id"], [])
            if a.get("access") == "paywalled_meta_only" and all(i in excluded for i in ids):
                continue
            per[s]["articles_coded"] += 1
            if not ids:
                per[s]["coded_clean"] += 1
        for f in doc["findings"]:
            a = arts.get(f.get("article_id"))
            s = _sample(a, pid) if a is not None else ("public_posts" if f.get("public_post_id") else "earlier")
            per[s]["excluded_paywalled" if f["id"] in excluded else "findings_shown"] += 1
        result[pid] = {k: dict(v) for k, v in per.items()}
    return result


KEYS = ("articles_coded", "coded_clean", "findings_shown", "excluded_paywalled")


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
        rows.append(row)
    return rows


def test_cumulative_counts_match_data(built):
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


def test_status_follows_existing_rules(built):
    text = (built / "index.html").read_text(encoding="utf-8")
    rows = {r["outlet"]: r for r in _rows(text, "outlets-coded")}
    for pid in build_site.PHASE2:
        assert rows[pid]["status"] == build_site.STATUS_GATED
        page = (built / "p" / pid / "index.html").read_text(encoding="utf-8")
        assert "Scores not published" in page
        assert "Scorecard by named actor" not in page
    for pid in build_site.PILOT:
        assert rows[pid]["status"] == build_site.STATUS_SCORED
    for pid in build_site.WATCH:
        assert rows[pid]["status"] == build_site.STATUS_BELOW
    other = {r["outlet"]: r for r in _rows(text, "outlets-not-coded")}
    collectors = set(json.loads((DATA / "collectors.json").read_text(encoding="utf-8"))["outlets"])
    for pid, r in other.items():
        if pid == "city_press":
            assert r["status"] == build_site.STATUS_CLOSED
        elif pid in collectors:
            assert r["status"] == build_site.STATUS_COLLECTED
        else:
            assert r["status"] == build_site.STATUS_NOT_COLLECTED


def test_pilot_framing_removed_only_where_outdated(built):
    text = (built / "index.html").read_text(encoding="utf-8")
    visible = re.sub(r"<[^>]+>", " ", text)
    for phrase in ("Pilot publications", "Phase 2 (not yet past the coverage gate)",
                   "Error watch (outside the pilot sample)", "register (pilot)",
                   "scored three-outlet pilot", "scored pilot covers three outlets"):
        assert phrase not in visible, phrase
    assert "Data as of" in visible


def test_counts_change_when_data_changes(tmp_path, monkeypatch):
    """Adding a coded-clean article to a copy of the data must change the rendered count."""
    data_copy = tmp_path / "data"
    import shutil
    shutil.copytree(DATA, data_copy)
    fn = data_copy / build_site.FINDINGS_FILES["groundup"]
    doc = json.loads(fn.read_text(encoding="utf-8"))
    base = dict(doc["articles"][-1])
    base["id"] = "A-TEST-EXTRA-CLEAN"
    base["url"] = base["url"] + "#test-extra"
    doc["articles"].append(base)
    fn.write_text(json.dumps(doc), encoding="utf-8")
    monkeypatch.setattr(build_site, "DATA", data_copy)
    out = tmp_path / "_site"
    build_site.build(out)
    rows = {r["outlet"]: r for r in _rows((out / "index.html").read_text(encoding="utf-8"), "outlets-coded")}
    real = {r["outlet"]: r for r in _rows(Path(_real_index(tmp_path)).read_text(encoding="utf-8"), "outlets-coded")}
    assert rows["groundup"]["articles_coded"] == real["groundup"]["articles_coded"] + 1
    assert rows["groundup"]["coded_clean"] == real["groundup"]["coded_clean"] + 1


def _real_index(tmp_path):
    out = tmp_path / "_real"
    # Build from the real data directory.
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
