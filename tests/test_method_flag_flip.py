"""CHG-MW-040: approved flag state and fail-closed safeguards."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import build_site  # noqa: E402
import collect  # noqa: E402
import method_flags  # noqa: E402
import sample_neutral_random as sampler  # noqa: E402
import test_collectors as collector_tests  # noqa: E402
from test_method_flags import DATA, EXPANSION, FLAGS, FREE, NEW_REGISTER, ORIGINAL, _copy, _write_flags  # noqa: E402

ALL_ON = {name: True for name in FLAGS}


def test_committed_flags_record_the_five_approved_items():
    assert method_flags.load_flags(DATA) == ALL_ON


@pytest.mark.parametrize("enabled", [False, True])
@pytest.mark.parametrize("settings", [{}, {"visible_scope": "full"}, {"visible_scope": "free_text"}])
def test_unknown_outlet_is_inactive_by_default(enabled, settings):
    flags = {name: enabled for name in FLAGS}
    config = {
        "outlets": {
            "unlisted_outlet": dict(settings),
            "unlisted_free_portion": {"visible_scope": "free_portion"},
            "news24": {},
        },
        "tls_watch": [
            {"outlet_id": "unlisted_outlet", "url": "https://example.org/"},
            {"outlet_id": "saps", "url": "https://example.org/saps"},
            {"outlet_id": "sabc_news", "url": "https://example.org/sabc"},
        ],
    }
    assert method_flags.outlet_active("unlisted_outlet", flags, config) is False
    assert method_flags.outlet_active("unlisted_outlet", flags) is False
    assert method_flags.outlet_active("", flags, config) is False
    assert method_flags.outlet_active("the_south_african", flags, config) is False
    active = method_flags.active_collector_config(config, flags)
    expected = {"news24"} | ({"unlisted_free_portion"} if enabled else set())
    assert set(active["outlets"]) == expected
    watched = {w["outlet_id"] for w in active["tls_watch"]}
    assert "unlisted_outlet" not in watched
    assert "saps" in watched
    assert ("sabc_news" in watched) is enabled
    assert "unlisted_outlet" in config["outlets"]  # the source configuration is unchanged


@pytest.mark.parametrize("enabled", [False, True])
def test_unknown_outlet_is_neither_drawn_nor_fetched(tmp_path, monkeypatch, enabled):
    data = tmp_path / "draw-data"
    data.mkdir()
    _write_flags(data, **{name: enabled for name in FLAGS})
    config = json.loads((DATA / "collectors.json").read_text(encoding="utf-8"))
    config["outlets"]["unlisted_outlet"] = dict(config["outlets"]["news24"])
    (data / "collectors.json").write_text(json.dumps(config), encoding="utf-8")
    monkeypatch.setattr(sampler, "DATA", data)
    rule = {"algorithm_id": "neutral_random_v7", "seed": 1, "k_per_outlet_week": 2,
            "window_start": "2026-12-01", "window_end": "2026-12-29"}
    candidates = [
        {"outlet_id": oid, "url": f"https://example.org/news/{oid}-2026-12-20",
         "published_at": "2026-12-20T09:00:00+0200", "title": "Example"}
        for oid in ("news24", "unlisted_outlet")
    ]
    drawn, unused = sampler.draw(candidates, rule, set(), names_path=ROOT / "tests" / "fixtures" / "synthetic_private_names.txt")
    assert {r["outlet_id"] for r in drawn} == {"news24"}
    assert all(r["outlet_id"] != "unlisted_outlet" for r in unused)

    run = tmp_path / "fetch"
    run.mkdir()
    calls = []
    def never(*args, **kwargs):
        calls.append(args)
        raise AssertionError("inactive outlet was fetched")

    monkeypatch.setattr(collect.Collector, "fetch_bytes", never)
    config_data = run / "data"
    config_data.mkdir()
    (config_data / "collectors.json").write_text(json.dumps(config), encoding="utf-8")
    _write_flags(config_data, **{name: enabled for name in FLAGS})
    fd = collector_tests.fetch_draw
    monkeypatch.setattr(fd, "DATA", config_data)
    rc = fd.main([
        "--rule", str(DATA / "sampling" / "neutral_random_v6.json"),
        "--candidates", str(_empty_csv(run / "candidates.csv")),
        "--draw", str(_draw_csv(run / "draw.csv")),
        "--out", str(run / "status.csv"),
        "--outlets", "unlisted_outlet",
        "--errors", str(run / "errors.csv"),
        "--delay", "0",
    ])
    assert calls == []
    assert rc == 0  # inactive outlets are skipped with a message, not fetched
    assert "unlisted_outlet" not in (run / "status.csv").read_text(encoding="utf-8")
    assert not [p for p in (config_data / "fetched_articles").rglob("*") if p.is_file()]


FIELDS = "outlet_id,iso_week,draw_index,url,published_at\n"


def _empty_csv(path):
    path.write_text(FIELDS, encoding="utf-8")
    return path


def _draw_csv(path):
    path.write_text(FIELDS + "unlisted_outlet,2026-W51,1,https://example.org/news/unlisted,2026-12-20T09:00:00+0200\n",
                    encoding="utf-8")
    return path


@pytest.mark.parametrize("raw", [
    '{"status_split": false, "status_split": true}',
    '{"status_split": true, "status_split": true}',
    '{"note": "first", "note": "second"}',
    '{"coverage_gate_retired": false, "coverage_gate_\\u0072etired": true}',
])
def test_duplicate_flag_keys_are_rejected(tmp_path, monkeypatch, raw):
    data = _copy(tmp_path)
    (data / "method_flags.json").write_text(raw, encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate key"):
        method_flags.load_flags(data)
    monkeypatch.setattr(build_site, "DATA", data)
    with pytest.raises(build_site.BuildError, match="duplicate key"):
        build_site.build(tmp_path / "site")


@pytest.mark.parametrize("register", [False, None])
def test_expansion_without_new_register_entries_fails_build(tmp_path, monkeypatch, capsys, register):
    data = _copy(tmp_path)
    doc = dict(ALL_ON)
    if register is None:
        del doc["new_register_entries_active"]
    else:
        doc["new_register_entries_active"] = register
    (data / "method_flags.json").write_text(json.dumps(doc), encoding="utf-8")
    match = "collector_expansion_active=true requires new_register_entries_active=true"
    with pytest.raises(ValueError, match=match):
        method_flags.load_flags(data)
    monkeypatch.setattr(build_site, "DATA", data)
    out = tmp_path / "site"
    with pytest.raises(build_site.BuildError, match=match):
        build_site.build(out)
    assert not (out / "index.html").exists()

    assert build_site.main(["--out", str(out)]) == 1
    assert "BUILD FAILED" in capsys.readouterr().err


@pytest.mark.parametrize("expansion,register", [(False, False), (False, True), (True, True)])
def test_allowed_expansion_and_register_combinations(tmp_path, expansion, register):
    _write_flags(tmp_path, collector_expansion_active=expansion, new_register_entries_active=register)
    flags = method_flags.load_flags(tmp_path)
    assert flags["collector_expansion_active"] is expansion
    assert flags["new_register_entries_active"] is register


def test_committed_state_lists_the_approved_register_and_collector(tmp_path):
    out = tmp_path / "site"
    build_site.build(out)
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["method_flags"] == ALL_ON
    register = {p["id"]: p for p in manifest["register"]}
    assert len(register) == 26
    assert set(NEW_REGISTER) <= set(register)
    assert {pid for pid, p in register.items() if p["in_collector"]} == (ORIGINAL | EXPANSION | FREE) - {"biznews", "moneyweb", "netwerk24", "rapport"} - {"timeslive", "sunday_times", "business_day", "sowetan", "iol", "citizen"}

    coverage = (out / "coverage" / "index.html").read_text(encoding="utf-8")
    assert ("The owner approved the retirement of the coverage gate, the status split, "
            "the expanded register, the expanded collector and free-portion sampling on 29 Dec 2026.") in coverage
    assert "The earlier restriction on publishing scores for some outlets has ended" in coverage
    assert "These thresholds are unchanged." in coverage
    assert "The register lists 26 outlets, and 9 outlets are enabled in the collector." in coverage
    assert "a draft transcript and clip rule awaits owner approval" in coverage
    assert (out / "robots.txt").read_text(encoding="utf-8").count("Disallow: /") >= 1
    assert "noindex" in coverage


def test_committed_flags_keep_free_portion_fetcher_guard(tmp_path, monkeypatch):
    html = collector_tests.FREE_PORTION_FIXTURE.read_text(encoding="utf-8")
    data, rows = collector_tests._run_fetch_draw(
        tmp_path, monkeypatch, {oid: html for oid in sorted(FREE)}
    )
    assert method_flags.load_flags(data) == ALL_ON
    assert set(rows) == FREE
    for oid, row in rows.items():
        text, suffixes, folder = collector_tests._stored(data, row)
        for p in folder.rglob("*"):
            if p.is_file():
                assert p.suffix != ".html", oid
                assert "FULLBODYMARKER" not in p.read_text(encoding="utf-8", errors="ignore"), oid
        assert "FULLBODYMARKER" not in text
