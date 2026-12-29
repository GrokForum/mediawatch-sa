"""CHG-MW-039: every pending change stays off until its own flag is approved."""
import csv
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import build_site  # noqa: E402
import collect  # noqa: E402
import fetch_draw  # noqa: E402
import method_flags  # noqa: E402
import sample_neutral_random as sampler  # noqa: E402

DATA = ROOT / "data"
FLAGS = (
    "coverage_gate_retired",
    "status_split",
    "new_register_entries_active",
    "collector_expansion_active",
    "free_portion_sampling_active",
)
ORIGINAL = {"news24", "daily_investor", "newsday", "daily_maverick", "groundup", "citizen"}
EXPANSION = {"iol", "mail_guardian", "ewn", "maroela", "sowetan", "biznews", "moneyweb", "politicsweb"}
FREE = {"timeslive", "sunday_times", "business_day", "netwerk24", "rapport"}
NEW_REGISTER = {
    "the_south_african": "The South African",
    "briefly_news": "Briefly News",
    "daily_dispatch": "Daily Dispatch",
    "politicsweb": "Politicsweb",
}


def _write_flags(data, **on):
    doc = {name: False for name in FLAGS}
    doc.update(on)
    (data / "method_flags.json").write_text(json.dumps(doc), encoding="utf-8")


def _copy(tmp_path, **on):
    data = tmp_path / "data"
    shutil.copytree(DATA, data, ignore=shutil.ignore_patterns("fetched_articles"))
    _write_flags(data, **on)
    return data


def _synthetic_thresholds(data):
    """Daily Maverick n=5 for one actor; a Citizen writer n=5 for one actor."""
    fn = data / build_site.FINDINGS_FILES["daily_maverick"]
    doc = json.loads(fn.read_text(encoding="utf-8"))
    base = next(f for f in doc["findings"] if f["actor"] == "Trump / US government")
    have = sum(1 for f in doc["findings"] if f["actor"] == "Trump / US government")
    for i in range(5 - have):
        f = dict(base)
        f["id"] = f"F-DM-FLAG-TEST-{i}"
        doc["findings"].append(f)
    fn.write_text(json.dumps(doc), encoding="utf-8")

    fn = data / build_site.FINDINGS_FILES["citizen"]
    doc = json.loads(fn.read_text(encoding="utf-8"))
    base = next(f for f in doc["findings"] if f["id"] == "F-CIT-NRV1-02")
    base["person_id"] = "cit_kyle_zeeman"
    for i in range(4):
        f = dict(base)
        f["id"] = f"F-CIT-FLAG-TEST-{i}"
        doc["findings"].append(f)
    fn.write_text(json.dumps(doc), encoding="utf-8")


def _build(tmp_path, monkeypatch, data, name="_site"):
    monkeypatch.setattr(build_site, "DATA", data)
    out = tmp_path / name
    build_site.build(out)
    return out


def _statuses(out):
    text = (out / "index.html").read_text(encoding="utf-8")
    result = {}
    for attrs, body in re.findall(r"<tr([^>]*)>(.*?)</tr>", text, re.S):
        oid = re.search(r'data-outlet="([^"]+)"', attrs)
        st = re.search(r'data-status="([^"]+)"', body)
        if oid and st:
            result[oid.group(1)] = st.group(1)
    return result


def _scores(path, level, n):
    raw = path.read_text(encoding="utf-8")
    rows = [dict(re.findall(r'data-([a-z]+)="([^"]*)"', m))
            for m in re.findall(r'<tr class="score-row"([^>]*)>', raw)]
    return [r for r in rows if r.get("level") == level and r.get("n") == str(n)]


def test_flag_config_has_five_separate_boolean_flags_and_fails_safe(tmp_path):
    doc = json.loads((DATA / "method_flags.json").read_text(encoding="utf-8"))
    assert set(doc) - {"note"} == set(FLAGS)
    assert all(isinstance(doc[name], bool) for name in FLAGS)
    assert "explicit approval" in doc["note"]
    assert method_flags.load_flags(tmp_path) == {name: False for name in FLAGS}
    (tmp_path / "method_flags.json").write_text(json.dumps({"coverage_gate_retired": "true"}), encoding="utf-8")
    with pytest.raises(ValueError):
        method_flags.load_flags(tmp_path)
    (tmp_path / "method_flags.json").write_text(json.dumps({"unknown_flag": True}), encoding="utf-8")
    with pytest.raises(ValueError):
        method_flags.load_flags(tmp_path)


def test_all_flags_false_withholds_scores_like_main(tmp_path, monkeypatch):
    data = _copy(tmp_path)
    _synthetic_thresholds(data)
    out = _build(tmp_path, monkeypatch, data)
    st = _statuses(out)
    for pid in ("daily_maverick", "citizen", "groundup"):
        assert st[pid] == "Scores held by the coverage gate"
        page = (out / "p" / pid / "index.html").read_text(encoding="utf-8")
        assert "<h2>Scores not published</h2>" in page
        assert "Second sample (not yet past the coverage gate)" in page
        assert "Scorecard by named actor" not in page
        assert 'class="score-row"' not in page
    dm = (out / "p" / "daily_maverick" / "index.html").read_text(encoding="utf-8")
    assert "F-DM-FLAG-TEST-0" in dm  # findings remain listed
    writer = (out / "w" / "cit_kyle_zeeman" / "index.html").read_text(encoding="utf-8")
    assert "<h2>Scores not published</h2>" in writer
    assert "This writer" in writer and "are not yet past the coverage gate" in writer
    assert 'class="score-row"' not in writer

    assert st["news24"] == "Scored"
    assert st["newsday"] == "Scored"
    assert st["daily_investor"] == "Scored"  # provisional outlet under the earlier single label
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["counts"]["registered_publications"] == 22
    assert manifest["counts"]["collector_outlets"] == 5  # The Citizen is paused (CHG-MW-042)
    assert manifest["counts"]["phase2_publications"] == 3
    for path in out.rglob("*"):
        if path.is_file() and path.suffix in (".html", ".txt", ".json", ".xml"):
            text = path.read_text(encoding="utf-8", errors="ignore").lower()
            assert "coverage gate has been retired" not in text, path
            assert "coverage gate is retired" not in text, path


@pytest.mark.parametrize("enabled", [False, True])
def test_coverage_gate_flag(tmp_path, monkeypatch, enabled):
    data = _copy(tmp_path, coverage_gate_retired=enabled, status_split=True)
    _synthetic_thresholds(data)
    out = _build(tmp_path, monkeypatch, data)
    st = _statuses(out)
    dm = out / "p" / "daily_maverick" / "index.html"
    writer = out / "w" / "cit_kyle_zeeman" / "index.html"
    coverage = (out / "coverage" / "index.html").read_text(encoding="utf-8")
    method = (out / "method" / "index.html").read_text(encoding="utf-8")
    home = (out / "index.html").read_text(encoding="utf-8")
    if enabled:
        assert st["daily_maverick"] == "Scored (provisional)"
        for path, level in ((dm, "publication"), (writer, "person")):
            rows = _scores(path, level, 5)
            assert rows and any(r["flag"] == "provisional" and r["score"] != "" for r in rows)
            assert "Scores not published" not in path.read_text(encoding="utf-8")
        assert "The earlier restriction on publishing scores for some outlets has ended" in coverage
        assert "ended on 29 Dec 2026" in method
        assert "Scores held by the coverage gate" not in home
    else:
        assert st["daily_maverick"] == "Scores held by the coverage gate"
        assert st["citizen"] == "Scores held by the coverage gate"
        assert _scores(dm, "publication", 5) == []
        assert _scores(writer, "person", 5) == []
        assert "coverage gate has been retired" not in coverage
        assert "coverage gate has been retired" not in method
        assert "Scores for Daily Maverick, GroundUp and The Citizen are still withheld" in coverage
        assert "restriction on publishing scores remains in force" in method
        assert "Scores held by the coverage gate" in home


@pytest.mark.parametrize("enabled", [False, True])
def test_status_split_flag(tmp_path, monkeypatch, enabled):
    data = _copy(tmp_path, status_split=enabled)
    out = _build(tmp_path, monkeypatch, data)
    st = _statuses(out)
    want = "Scored (provisional)" if enabled else "Scored"
    assert st["news24"] == "Scored"
    assert st["daily_investor"] == want
    assert f'data-status="{want}"' in (out / "p" / "daily_investor" / "index.html").read_text(encoding="utf-8")
    home = (out / "index.html").read_text(encoding="utf-8")
    coverage = (out / "coverage" / "index.html").read_text(encoding="utf-8")
    assert ("<strong>Scored (provisional):</strong>" in home) is enabled
    assert ("<strong>Scored (provisional)</strong>" in coverage) is enabled
    if not enabled:
        assert "Scored (provisional)" not in home
        assert "reaches the provisional threshold" in home
    # The status flag does not retire the separate coverage gate.
    assert st["daily_maverick"] == "Scores held by the coverage gate"


@pytest.mark.parametrize("enabled", [False, True])
def test_new_register_entries_flag(tmp_path, monkeypatch, enabled):
    data = _copy(tmp_path, new_register_entries_active=enabled)
    out = _build(tmp_path, monkeypatch, data)
    home = (out / "index.html").read_text(encoding="utf-8")
    coverage = (out / "coverage" / "index.html").read_text(encoding="utf-8")
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    for pid, name in NEW_REGISTER.items():
        assert (f'data-outlet="{pid}"' in home) is enabled, pid
        assert (name in coverage) is enabled, (pid, name)
    assert manifest["counts"]["registered_publications"] == (26 if enabled else 22)
    # The rows remain in the data file either way.
    with (data / "publications.csv").open(newline="", encoding="utf-8") as fh:
        assert set(NEW_REGISTER) <= {r["id"] for r in csv.DictReader(fh)}


def _run_collector(tmp_path, monkeypatch, data, extra=()):
    monkeypatch.setattr(collect, "DATA", data)
    # Skip the locked-v1 coverage check; this test only checks which outlets are collected.
    (data / "sampling" / "neutral_random_v1.json").unlink(missing_ok=True)
    collected = []

    def fake_collect(self, outlet_id, window_start=None, window_end=None):
        collected.append(outlet_id)
        return []

    monkeypatch.setattr(collect.Collector, "collect_outlet", fake_collect)
    monkeypatch.setattr(collect.Collector, "fetch_bytes", lambda self, url, outlet_id="": b"")
    rc = collect.main([
        "--config", str(data / "collectors.json"),
        "--out", str(tmp_path / "candidates.csv"),
        "--errors", str(tmp_path / "errors.csv"),
        "--delay", "0", *extra,
    ])
    assert rc == 0
    return set(collected)


def _draw(monkeypatch, data):
    monkeypatch.setattr(sampler, "DATA", data)
    candidates = []
    for oid in sorted(ORIGINAL | EXPANSION | FREE):
        candidates.append({
            "outlet_id": oid,
            "url": f"https://example.org/{oid}/story-2026-06-01/",
            "title": "t",
            "published_at": "2026-06-01T09:00:00+0200",
            "date_source": "rss_pubDate",
            "source_url": "https://example.org/feed/",
            "source_kind": "rss",
        })
    rule = json.loads((DATA / "sampling" / "neutral_random_v1.json").read_text(encoding="utf-8"))
    drawn, _ = sampler.draw(
        candidates, rule, set(), names_path=ROOT / "tests" / "fixtures" / "synthetic_private_names.txt")
    return {r["outlet_id"] for r in drawn}


def _check_coverage(tmp_path, monkeypatch, data):
    out = _build(tmp_path, monkeypatch, data)
    return (
        (out / "coverage" / "index.html").read_text(encoding="utf-8"),
        _statuses(out),
        json.loads((out / "manifest.json").read_text(encoding="utf-8"))["counts"],
        (out / "index.html").read_text(encoding="utf-8"),
    )


@pytest.mark.parametrize("enabled", [False, True])
def test_collector_expansion_flag(tmp_path, monkeypatch, enabled):
    data = _copy(tmp_path, collector_expansion_active=enabled, new_register_entries_active=True)
    want = (ORIGINAL - {"citizen"}) | ((EXPANSION - {"biznews", "moneyweb", "iol", "sowetan"}) if enabled else set())
    assert _run_collector(tmp_path, monkeypatch, data) == want
    explicit = _run_collector(tmp_path, monkeypatch, data, ("--outlets", "news24,maroela"))
    assert explicit == ({"news24", "maroela"} if enabled else {"news24"})
    assert _draw(monkeypatch, data) == want
    coverage, st, counts, _ = _check_coverage(tmp_path, monkeypatch, data)
    assert counts["collector_outlets"] == len(want)
    assert st["maroela"] == ("Registered, not yet collected" if enabled else "Not yet collected")
    assert ("are enabled in the weekly collector for future draws" in coverage) is enabled
    if not enabled:
        assert "to the weekly collector awaits owner approval" in coverage
    cfg = json.loads((data / "collectors.json").read_text(encoding="utf-8"))["outlets"]
    assert ORIGINAL | EXPANSION | FREE <= set(cfg)  # inactive outlets stay configured


@pytest.mark.parametrize("enabled", [False, True])
def test_free_portion_sampling_flag_keeps_fetch_guard(tmp_path, monkeypatch, enabled):
    import test_collectors as collector_tests

    data = _copy(tmp_path, free_portion_sampling_active=enabled)
    want = ORIGINAL - {"citizen"}  # all free-portion-only outlets are inactive (CHG-MW-042)
    assert _run_collector(tmp_path, monkeypatch, data) == want
    assert _draw(monkeypatch, data) == want
    coverage, st, counts, home = _check_coverage(tmp_path, monkeypatch, data)
    assert counts["collector_outlets"] == len(want)
    assert st["timeslive"] == "Not automatically collected (publisher robots/terms)"
    assert ("free-portion sampling currently covers no active outlet" in coverage) is enabled
    assert ("The proposed sampling of mostly paywalled outlets on their free portion is not active." in home) is (not enabled)

    # Enforce the safety guard even if a caller applies it with sampling disabled.
    html = collector_tests.FREE_PORTION_FIXTURE.read_text(encoding="utf-8")
    result = {"access": "full_text_curl", "status": "fetched", "headline": "h",
              "body": "FULLBODYMARKER", "body_chars": 14, "html": html, "fetch_error": ""}
    guarded = fetch_draw.enforce_outlet_scope(result, html, "free_portion", detected_access="full_text_curl")
    assert guarded["visible_scope"] == "free_portion"
    assert "FULLBODYMARKER" not in guarded["body"]
    assert guarded["html"] == ""

    run_dir = tmp_path / "fetch"
    run_dir.mkdir()
    if not enabled:
        _fetch_subset(run_dir, monkeypatch, collector_tests, html)
    else:
        fd, rows = collector_tests._run_fetch_draw(run_dir, monkeypatch, {"timeslive": html})
        assert rows["timeslive"]["visible_scope"] == "free_portion"
        text = (fd / rows["timeslive"]["text_relpath"]).read_text(encoding="utf-8")
        assert "FULLBODYMARKER" not in text


def _fetch_subset(run_dir, monkeypatch, collector_tests, html):
    """Run the real fetcher with all flags off; TimesLIVE must not be requested."""
    data = run_dir / "data"
    data.mkdir()
    (data / "collectors.json").write_bytes((DATA / "collectors.json").read_bytes())
    (data / "method_flags.json").write_bytes(json.dumps({name: False for name in FLAGS}).encode())
    monkeypatch.setattr(fetch_draw, "DATA", data)
    rule = run_dir / "rule.json"
    rule.write_bytes((DATA / "sampling" / "neutral_random_v1.json").read_bytes())
    fields = ["outlet_id", "iso_week", "draw_index", "url", "published_at"]
    draw = run_dir / "draw.csv"
    with draw.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for i, oid in enumerate(("timeslive", "newsday"), 1):
            w.writerow({"outlet_id": oid, "iso_week": "2026-W23", "draw_index": i,
                        "url": f"https://example.org/{oid}/story-2026-06-01/",
                        "published_at": "2026-06-01T09:00:00+0200"})
    candidates = run_dir / "candidates.csv"
    with candidates.open("w", newline="", encoding="utf-8") as fh:
        csv.DictWriter(fh, fieldnames=fields).writeheader()
    calls = []

    def fake(self, url, outlet_id=""):
        calls.append(outlet_id)
        return html.encode("utf-8")

    monkeypatch.setattr(collect.Collector, "fetch_bytes", fake)
    out = run_dir / "test_fetch_status.csv"
    rc = fetch_draw.main([
        "--rule", str(rule), "--candidates", str(candidates), "--draw", str(draw),
        "--out", str(out), "--outlets", "timeslive,newsday",
        "--errors", str(run_dir / "errors.csv"), "--delay", "0",
    ])
    assert rc == 0
    assert calls == ["newsday"]
    assert not (data / "fetched_articles" / "neutral_random_v1" / "timeslive").exists()
    return ({"iol": True}, calls)
