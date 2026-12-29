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
    "coded_clean_free_text",
    "coded_clean_free_portion",
    "findings_shown_free_text",
    "findings_shown_free_portion",
    "excluded_paywalled",
)


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("pubs") / "_site"
    build_site.build(out)
    return out


@pytest.fixture
def all_flags_on(monkeypatch):
    """Existing tests of the proposed behaviour run with every approval flag on."""
    monkeypatch.setattr(build_site, "current_flags", lambda: {name: True for name in build_site.method_flags.FLAGS})


@pytest.fixture(scope="module")
def approved_built(tmp_path_factory):
    out = tmp_path_factory.mktemp("pubs_approved") / "_site"
    real = build_site.current_flags
    build_site.current_flags = lambda: {name: True for name in build_site.method_flags.FLAGS}
    try:
        build_site.build(out)
    finally:
        build_site.current_flags = real
    return out

def _excluded_ids():
    return set(build_site.load()[3])


def _sample(article, pid):
    if pid in ("iol", "ewn"):
        return "error_watch"
    algo = (article.get("algorithm_id") or "").strip()
    if re.fullmatch(r"neutral_random_v\d+", algo):
        return algo
    if algo:
        return algo
    for k, v in article.items():
        if v and re.fullmatch(r"v\d+_draw", k):
            return f"neutral_random_{k[:-5]}"
    return "earlier"


def _is_excluded_paywalled(article, has_shown):
    if has_shown:
        return False
    acc = (article.get("access") or "").strip()
    if article.get("visible_scope") == "free_portion":
        return bool(re.search(r"wayback|archive|cache", acc, re.I))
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
        groups = {}
        for a in arts.values():
            ids = f_by_art.get(a["id"], [])
            shown = [i for i in ids if i not in excluded]
            if _is_excluded_paywalled(a, bool(shown)):
                continue
            key = build_site.norm_url(a.get("url")) or ("id:" + a["id"])
            groups.setdefault(key, []).append(a)
        for rows_ in groups.values():
            a = rows_[0]
            s = _sample(a, pid)
            fp = any(r.get("visible_scope") == "free_portion" for r in rows_)
            per[s]["articles_coded_free_portion" if fp else "articles_coded_free_text"] += 1
            if not any(f_by_art.get(r["id"]) for r in rows_):
                per[s]["coded_clean_free_portion" if fp else "coded_clean_free_text"] += 1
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
    assert rows["news24"]["coded_clean_free_text"] == 80
    assert rows["news24"]["coded_clean_free_portion"] == 49
    head = (built / "index.html").read_text(encoding="utf-8")
    assert "Coded clean (free text)" in head and "Coded clean (free portion)" in head
    assert '<th class="num">Coded clean</th>' not in head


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


def test_every_registered_outlet_is_listed_once_approved(approved_built):
    built = approved_built
    text = (built / "index.html").read_text(encoding="utf-8")
    pubs = {r["id"] for r in csv.DictReader((DATA / "publications.csv").open(encoding="utf-8"))}
    coded = [r["outlet"] for r in _rows(text, "outlets-coded") if r["outlet"] != "__total__"]
    other = [r["outlet"] for r in _rows(text, "outlets-not-coded")]
    assert len(coded) == len(set(coded)) and len(other) == len(set(other))
    assert not set(coded) & set(other)
    assert set(coded) | set(other) == pubs


def test_status_split_and_retired_gate_on_home_and_publication_pages(approved_built):
    built = approved_built
    text = (built / "index.html").read_text(encoding="utf-8")
    rows = {r["outlet"]: r for r in _rows(text, "outlets-coded")}
    # Literal labels, so swapping the "Scored" and "Scored (provisional)" constants fails here.
    # The rule, not today's per-outlet state: the expected label follows from the largest
    # publication-level n on the outlet's own scorecard (n >= 10 Scored, 5-9 provisional,
    # under 5 findings only). Labels are literals so a swapped constant fails here.
    def rule_label(pid):
        page = (built / "p" / pid / "index.html").read_text(encoding="utf-8")
        ns = [int(n) for n in re.findall(
            r'data-level="publication" data-actor="[^"]+" data-n="(\d+)"', page)]
        top = max(ns) if ns else 0
        if top >= 10:
            return "Scored"
        if top >= 5:
            return "Scored (provisional)"
        return "Findings-only below threshold"

    expected_status = {pid: rule_label(pid) for pid in rows if (built / 'p' / pid / 'index.html').is_file()}
    # Literal anchors for the current data, so the label strings themselves are pinned.
    assert expected_status["news24"] == "Scored"
    assert expected_status["daily_investor"] == "Scored (provisional)"
    assert build_site.STATUS_SCORED == "Scored"
    assert build_site.STATUS_SCORED_PROVISIONAL == "Scored (provisional)"
    assert build_site.STATUS_BELOW == "Findings-only below threshold"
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
        elif pid in {"timeslive", "sunday_times", "business_day", "sowetan", "iol", "citizen"}:
            assert r["status"] == "Not automatically collected (publisher robots/terms)", pid
        elif pid in collectors and collectors[pid].get("collector_enabled") is False:
            assert r["status"] == build_site.STATUS_NOT_COLLECTED, pid
        elif pid in collectors:
            # Configured in the collector is not the same as collected: until a draw or
            # fetch-status row exists for the outlet, it is registered, not yet collected.
            if pid in _drawn_outlets():
                assert r["status"] == "Collected, not yet coded"
            else:
                assert r["status"] == "Registered, not yet collected"
            if collectors[pid].get("visible_scope") == "free_portion":
                assert "Yes (free portion)" in r["html"]
        else:
            assert r["status"] == build_site.STATUS_NOT_COLLECTED


def test_pilot_framing_removed_and_table_note_explains_counts(approved_built):
    built = approved_built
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
    assert rows["groundup"]["coded_clean_free_text"] == real["groundup"]["coded_clean_free_text"] + 1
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


def _drawn_outlets():
    drawn = set()
    for path in sorted((DATA / "sampling").glob("*.csv")):
        if "draw" not in path.name and "fetch_status" not in path.name:
            continue
        with path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if (row.get("outlet_id") or "").strip():
                    drawn.add(row["outlet_id"].strip())
    return drawn


def _copy_data(tmp_path):
    data_copy = tmp_path / "data"
    shutil.copytree(DATA, data_copy)
    return data_copy


def _home_rows(out):
    return {r["outlet"]: r for r in _rows((out / "index.html").read_text(encoding="utf-8"), "outlets-coded")}


def test_former_phase2_outlet_at_five_findings_gets_provisional_score(all_flags_on, tmp_path, monkeypatch):
    """A former phase-2 outlet with n >= 5 for one actor must show a provisional score and
    the literal status "Scored (provisional)" on the Publications page and its own page."""
    data_copy = _copy_data(tmp_path)
    fn = data_copy / build_site.FINDINGS_FILES["daily_maverick"]
    doc = json.loads(fn.read_text(encoding="utf-8"))
    base = next(f for f in doc["findings"] if f["actor"] == "Trump / US government")
    have = sum(1 for f in doc["findings"] if f["actor"] == "Trump / US government")
    for i in range(5 - have):
        f = dict(base)
        f["id"] = f"F-DM-TEST-PROV-{i}"
        doc["findings"].append(f)
    fn.write_text(json.dumps(doc), encoding="utf-8")
    monkeypatch.setattr(build_site, "DATA", data_copy)
    out = tmp_path / "_site"
    build_site.build(out)
    assert _home_rows(out)["daily_maverick"]["status"] == "Scored (provisional)"
    page = (out / "p" / "daily_maverick" / "index.html").read_text(encoding="utf-8")
    assert 'data-status="Scored (provisional)"' in page
    rows = [dict(re.findall(r'data-([a-z]+)="([^"]*)"', m)) for m in
            re.findall(r'<tr class="score-row"([^>]*)>', page)]
    trump = [r for r in rows if r.get("level") == "publication" and r.get("n") == "5"]
    assert trump and trump[0]["flag"] == "provisional" and trump[0]["score"] != ""


def test_former_phase2_writer_at_threshold_gets_provisional_person_score(all_flags_on, tmp_path, monkeypatch):
    """A writer whose findings are all from a former phase-2 outlet and reach n = 5 for an
    actor must get a provisional person score, not a withheld scorecard."""
    data_copy = _copy_data(tmp_path)
    fn = data_copy / build_site.FINDINGS_FILES["citizen"]
    doc = json.loads(fn.read_text(encoding="utf-8"))
    base = next(f for f in doc["findings"] if f["id"] == "F-CIT-NRV1-02")
    base["person_id"] = "cit_kyle_zeeman"
    for i in range(4):
        f = dict(base)
        f["id"] = f"F-CIT-TEST-WRITER-{i}"
        doc["findings"].append(f)
    fn.write_text(json.dumps(doc), encoding="utf-8")
    monkeypatch.setattr(build_site, "DATA", data_copy)
    out = tmp_path / "_site"
    build_site.build(out)
    raw = (out / "w" / "cit_kyle_zeeman" / "index.html").read_text(encoding="utf-8")
    assert "Scorecard by named actor" in raw
    assert "Scores not published" not in raw
    rows = [dict(re.findall(r'data-([a-z]+)="([^"]*)"', m)) for m in
            re.findall(r'<tr class="score-row"([^>]*)>', raw)]
    person = [r for r in rows if r.get("level") == "person"]
    assert person, "no person score rows"
    assert any(r["n"] == "5" and r["flag"] == "provisional" and r["score"] != "" for r in person), person


def test_unknown_sample_name_is_shown_under_its_own_name(tmp_path, monkeypatch):
    """An algorithm_id that is not neutral_random_vN appears as its own breakdown row."""
    data_copy = _copy_data(tmp_path)
    fn = data_copy / build_site.FINDINGS_FILES["groundup"]
    doc = json.loads(fn.read_text(encoding="utf-8"))
    base = dict(doc["articles"][-1])
    base["id"] = "A-TEST-UNKNOWN-SAMPLE"
    base["url"] = base["url"] + "#test-unknown-sample"
    base["algorithm_id"] = "special_panel_sample"
    base.pop("v1_draw", None)
    doc["articles"].append(base)
    fn.write_text(json.dumps(doc), encoding="utf-8")
    monkeypatch.setattr(build_site, "DATA", data_copy)
    out = tmp_path / "_site"
    build_site.build(out)
    b_rows = _rows((out / "index.html").read_text(encoding="utf-8"), "outlets-by-sample")
    hit = [r for r in b_rows if r["outlet"] == "groundup" and r["sample"] == "special_panel_sample"]
    assert hit and hit[0]["articles_coded_free_text"] == 1
    earlier = [r for r in b_rows if r["outlet"] == "groundup" and r["sample"] == "earlier"]
    assert not earlier


def test_dedup_uses_norm_url_even_when_both_rows_have_findings(tmp_path, monkeypatch):
    data_copy = _copy_data(tmp_path)
    fn = data_copy / build_site.FINDINGS_FILES["daily_maverick"]
    doc = json.loads(fn.read_text(encoding="utf-8"))
    src = next(f for f in doc["findings"] if f["id"] == "F-DM-NRV6-02")
    art = next(a for a in doc["articles"] if a["id"] == src["article_id"])
    dup = dict(art)
    dup["id"] = art["id"] + "-DUP"
    dup["url"] = art["url"].rstrip("/").upper().replace("HTTPS://", "https://") + "/"
    doc["articles"].append(dup)
    f2 = dict(src)
    f2["id"] = "F-DM-TEST-DUP"
    f2["article_id"] = dup["id"]
    doc["findings"].append(f2)
    fn.write_text(json.dumps(doc), encoding="utf-8")
    before = _home_rows(Path(_real_index(tmp_path)).parent)["daily_maverick"]["articles_coded_free_text"]
    monkeypatch.setattr(build_site, "DATA", data_copy)
    out = tmp_path / "_site"
    build_site.build(out)
    assert _home_rows(out)["daily_maverick"]["articles_coded_free_text"] == before


def test_free_portion_row_from_archive_is_not_counted(tmp_path, monkeypatch):
    data_copy = _copy_data(tmp_path)
    fn = data_copy / build_site.FINDINGS_FILES["groundup"]
    doc = json.loads(fn.read_text(encoding="utf-8"))
    base = dict(doc["articles"][-1])
    base["id"] = "A-TEST-ARCHIVE-FP"
    base["url"] = base["url"] + "#test-archive-fp"
    base["visible_scope"] = "free_portion"
    base["access"] = "partial_wayback_og"
    doc["articles"].append(base)
    fn.write_text(json.dumps(doc), encoding="utf-8")
    real = _home_rows(Path(_real_index(tmp_path)).parent)["groundup"]
    monkeypatch.setattr(build_site, "DATA", data_copy)
    out = tmp_path / "_site"
    build_site.build(out)
    got = _home_rows(out)["groundup"]
    assert got["articles_coded_free_portion"] == real.get("articles_coded_free_portion", 0)
    assert got["articles_coded_free_text"] == real["articles_coded_free_text"]


def test_former_phase2_outlet_at_ten_findings_gets_full_score(all_flags_on, tmp_path, monkeypatch):
    """Synthetic data: a former phase-2 outlet with n = 10 for one actor renders a full score
    and the literal status "Scored"."""
    data_copy = _copy_data(tmp_path)
    fn = data_copy / build_site.FINDINGS_FILES["groundup"]
    doc = json.loads(fn.read_text(encoding="utf-8"))
    donor = json.loads((data_copy / build_site.FINDINGS_FILES["daily_maverick"]).read_text(encoding="utf-8"))
    base = next(f for f in donor["findings"] if f["actor"] == "Trump / US government")
    art = dict(doc["articles"][-1])
    art["id"] = "A-GU-TEST-FULL"
    art["url"] = art["url"] + "#test-full-score"
    doc["articles"].append(art)
    for i in range(10):
        f = dict(base)
        f["id"] = f"F-GU-TEST-FULL-{i}"
        f["publication_id"] = "groundup"
        f["article_id"] = art["id"]
        f.pop("person_id", None)
        doc["findings"].append(f)
    fn.write_text(json.dumps(doc), encoding="utf-8")
    monkeypatch.setattr(build_site, "DATA", data_copy)
    out = tmp_path / "_site"
    build_site.build(out)
    assert _home_rows(out)["groundup"]["status"] == "Scored"
    page = (out / "p" / "groundup" / "index.html").read_text(encoding="utf-8")
    assert 'data-status="Scored"' in page
    rows = [dict(re.findall(r'data-([a-z]+)="([^"]*)"', m)) for m in
            re.findall(r'<tr class="score-row"([^>]*)>', page)]
    full = [r for r in rows if r.get("level") == "publication" and r.get("n") == "10"]
    assert full and full[0]["flag"] == "full" and full[0]["score"] != "", rows


def test_collector_outlet_without_a_draw_is_registered_not_collected(all_flags_on, approved_built, tmp_path, monkeypatch):
    built = approved_built
    other = {r["outlet"]: r for r in _rows((built / "index.html").read_text(encoding="utf-8"), "outlets-not-coded")}
    collectors = json.loads((DATA / "collectors.json").read_text(encoding="utf-8"))["outlets"]
    drawn = _drawn_outlets()
    disabled = [pid for pid in other if pid in collectors and collectors[pid].get("collector_enabled") is False]
    assert set(disabled) >= {"biznews", "moneyweb", "netwerk24", "rapport"} - drawn
    for pid in disabled:
        if pid in {"timeslive", "sunday_times", "business_day", "sowetan", "iol", "citizen"}:
            assert other[pid]["status"] == "Not automatically collected (publisher robots/terms)", pid
        else:
            assert other[pid]["status"] == build_site.STATUS_NOT_COLLECTED, pid
    pending = [pid for pid in other if pid in collectors and pid not in drawn and pid not in disabled]
    assert pending, "expected collector outlets with no draw yet"
    for pid in pending:
        assert other[pid]["status"] == "Registered, not yet collected", pid
        assert other[pid]["status"] != "Collected, not yet coded"

    # Once a draw row exists for one of them, that outlet becomes "Collected, not yet coded".
    data_copy = _copy_data(tmp_path)
    target = pending[0]
    draw = data_copy / "sampling" / "neutral_random_draw_v6.csv"
    with draw.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        fields = reader.fieldnames
        rows = list(reader)
    row = dict(rows[0])
    row["outlet_id"] = target
    rows.append(row)
    with draw.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    monkeypatch.setattr(build_site, "DATA", data_copy)
    out = tmp_path / "_site"
    build_site.build(out)
    after = {r["outlet"]: r for r in _rows((out / "index.html").read_text(encoding="utf-8"), "outlets-not-coded")}
    assert after[target]["status"] == "Collected, not yet coded"


def _dup_row(aid, sample, scope="full_text"):
    return {
        "id": aid,
        "url": "https://example.org/news/same-article" + ("/" if aid.endswith("2") else ""),
        "access": "free_portion" if scope == "free_portion" else "full_text_curl",
        "visible_scope": scope,
        "algorithm_id": sample,
    }


def test_duplicate_url_across_samples_uses_earliest_draw_then_sample_name(tmp_path, monkeypatch):
    import itertools
    data = tmp_path / "data"
    (data / "sampling").mkdir(parents=True)
    # The registered dates deliberately do not follow the version numbers: v7 is earlier than v4.
    for name, day in (
        ("neutral_random_v7", "2026-11-01"),
        ("neutral_random_v4", "2026-12-01"),
        ("neutral_random_v8", "2026-12-01"),
        ("alpha_sample", "2026-12-01"),
    ):
        (data / "sampling" / f"{name}.json").write_text(
            json.dumps({"algorithm_id": name, "registered_at_sast": day}), encoding="utf-8")
    monkeypatch.setattr(build_site, "DATA", data)

    def check(samples, want):
        for perm in itertools.permutations(samples):
            rows = [_dup_row(f"A-{i}", s) for i, s in enumerate(perm)]
            counts = build_site.outlet_sample_counts(
                "groundup", {"articles": rows, "findings": []}, set())
            active = {k: c for k, c in counts.items() if any(c.values())}
            assert set(active) == {want}, (perm, counts)
            assert active[want]["articles_coded_free_text"] == 1
            assert active[want]["coded_clean_free_text"] == 1
            assert active[want]["duplicate_urls_skipped"] == len(samples) - 1

    check(["neutral_random_v4", "neutral_random_v7", "neutral_random_v8"], "neutral_random_v7")
    # Same draw date: alphabetical sample name decides.
    check(["neutral_random_v8", "neutral_random_v4", "alpha_sample"], "alpha_sample")
    check(["neutral_random_v8", "neutral_random_v4"], "neutral_random_v4")
    # Samples with no recorded draw date come after dated samples.
    check(["zeta_unknown", "aaa_unknown", "neutral_random_v4"], "neutral_random_v4")
    check(["zeta_unknown", "aaa_unknown"], "aaa_unknown")
    # Earlier coding predates the locked draws.
    check(["neutral_random_v7", ""], "earlier")
