"""CHG-MW-042: owner decisions on publisher terms. All requests are offline."""
import copy
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402
import collect  # noqa: E402
import fetch_draw  # noqa: E402
import method_flags  # noqa: E402
import sample_neutral_random as sampler  # noqa: E402

DATA = ROOT / "data"
NAMES = ROOT / "tests" / "fixtures" / "synthetic_private_names.txt"
CONTINUING = {
    "mail_guardian", "politicsweb", "iol", "timeslive",
    "sunday_times", "business_day", "sowetan", "ewn",
}
BASIS = "continue: non-commercial, short excerpts for criticism only (owner decision 29 Dec 2026)"
NOTE = "News24 is no longer automatically collected. New articles are added by manual reading."
FIELDS = "outlet_id,iso_week,draw_index,url,published_at,title\n"


def _config(data=DATA):
    return json.loads((data / "collectors.json").read_text(encoding="utf-8"))


@pytest.fixture(params=[False, True], ids=["flags-off", "flags-on"])
def data(request, tmp_path, monkeypatch):
    d = tmp_path / "data"
    d.mkdir()
    for name in ("collectors.json", "method_flags.json"):
        shutil.copyfile(DATA / name, d / name)
    flags = {name: request.param for name in method_flags.FLAGS}
    (d / "method_flags.json").write_text(json.dumps(flags), encoding="utf-8")
    for module in (collect, fetch_draw, sampler):
        monkeypatch.setattr(module, "DATA", d)
    return d


def _rows(path, outlets):
    lines = [FIELDS]
    for i, oid in enumerate(outlets, 1):
        lines.append(f"{oid},2026-W51,{i},https://example.org/news/{oid},2026-12-20T09:00:00+0200,Example\n")
    path.write_text("".join(lines), encoding="utf-8")
    return path


def test_news24_records_terms_and_manual_reading_decision():
    news = _config()["outlets"]["news24"]
    terms = news["terms_checked"]
    assert news["collector_enabled"] is False
    assert terms["checked_on"] == "2026-12-29"
    assert terms["automated_collection"] == "forbidden"
    assert terms["owner_decision"] == "paused; manual reading only"
    assert {terms["url"], *terms["additional_urls"]} == {
        "https://www.news24.com/about/terms-of-use/",
        "https://www.media24.com/terms-and-conditions/",
        "https://www.24.com/terms-and-conditions/",
    }
    config = _config()
    flags = method_flags.load_flags(DATA)
    assert method_flags.outlet_active("news24", flags, config) is False
    # The terms record alone is enough to keep an original outlet inactive.
    del config["outlets"]["news24"]["collector_enabled"]
    assert method_flags.outlet_active("news24", flags, config) is False


@pytest.mark.parametrize("requested", ["", "news24", "news24,newsday"])
def test_collector_never_collects_news24(tmp_path, monkeypatch, data, requested):
    calls = []

    def fake(self, url, outlet_id=""):
        calls.append((url, outlet_id))
        return None

    monkeypatch.setattr(collect.Collector, "fetch_bytes", fake)
    rc = collect.main([
        "--config", str(data / "collectors.json"),
        "--from", "2026-12-20", "--to", "2026-12-20",
        "--outlets", requested,
        "--out", str(tmp_path / "candidates.csv"),
        "--errors", str(tmp_path / "errors.csv"),
        "--delay", "0",
    ])
    assert rc == 0
    assert all(oid != "news24" and "news24" not in url for url, oid in calls)
    if requested != "news24":
        assert "newsday" in {oid for _, oid in calls}
    else:
        assert all(
            oid != "news24" and any(w["url"] == url for w in _config(data).get("tls_watch", []))
            for url, oid in calls
        )


def test_sampler_never_draws_news24(data):
    rule = {"algorithm_id": "neutral_random_v7", "seed": 1, "k_per_outlet_week": 5,
            "window_start": "2026-12-01", "window_end": "2026-12-29"}
    news = {"outlet_id": "news24", "url": "https://www.news24.com/politics/example-20261220",
            "published_at": "2026-12-20T09:00:00+0200", "title": "Example"}
    only, _ = sampler.draw([news], rule, set(), names_path=NAMES)
    assert only == []
    outlets = _config(data)["outlets"]
    candidates = [
        {"outlet_id": oid, "url": f"https://example.org/news/{oid}",
         "published_at": "2026-12-20T09:00:00+0200", "title": "Example"}
        for oid in outlets
    ]
    drawn, excluded = sampler.draw(candidates, rule, {"https://example.org/news/news24"}, names_path=NAMES)
    assert "news24" not in {r["outlet_id"] for r in drawn + excluded}


@pytest.mark.parametrize("mode", ["free_portion", "replace"])
@pytest.mark.parametrize("requested", ["news24", "news24,newsday"])
def test_fetcher_never_fetches_news24_even_when_passed_directly(tmp_path, monkeypatch, data, mode, requested):
    calls = []

    def fake(self, url, outlet_id=""):
        calls.append((url, outlet_id))
        return None

    monkeypatch.setattr(collect.Collector, "fetch_bytes", fake)
    monkeypatch.setattr(sampler, "load_private_name_terms", lambda path=None: ["ZZZSYNTHETICPRIVATEAAA"])
    draw = _rows(tmp_path / "draw.csv", ["news24", "newsday"])
    candidates = tmp_path / "candidates.csv"
    candidates.write_text(
        FIELDS + "news24,2026-W51,2,https://example.org/news/news24-replacement,2026-12-23T09:00:00+0200,Example\n",
        encoding="utf-8",
    )
    out = tmp_path / "status.csv"
    rc = fetch_draw.main([
        "--rule", str(DATA / "sampling" / "neutral_random_v6.json"),
        "--candidates", str(candidates), "--draw", str(draw), "--out", str(out),
        "--outlets", requested, "--paywall-mode", mode,
        "--errors", str(tmp_path / "errors.csv"), "--delay", "0",
    ])
    assert rc == 0
    assert all(oid != "news24" and "news24" not in url for url, oid in calls)
    assert "news24" not in out.read_text(encoding="utf-8")
    assert not list((data / "fetched_articles").rglob("*news24*"))
    assert {oid for _, oid in calls} == ({"newsday"} if "newsday" in requested else set())


def test_eight_continuing_outlets_stay_active(tmp_path):
    config = _config()
    flags = method_flags.load_flags(DATA)
    for oid in CONTINUING:
        assert method_flags.outlet_active(oid, flags, config) is True, oid
        assert config["outlets"][oid]["terms_checked"]["owner_decision"] == BASIS, oid
    rule = {"algorithm_id": "neutral_random_v7", "seed": 1, "k_per_outlet_week": 2,
            "window_start": "2026-12-01", "window_end": "2026-12-29"}
    candidates = [
        {"outlet_id": oid, "url": f"https://example.org/news/{oid}",
         "published_at": "2026-12-20T09:00:00+0200", "title": "Example"}
        for oid in sorted(CONTINUING)
    ]
    drawn, _ = sampler.draw(candidates, rule, set(), names_path=NAMES)
    assert {r["outlet_id"] for r in drawn} == CONTINUING
    active = set(method_flags.active_collector_config(config, flags)["outlets"])
    assert len(active) == 14
    assert not active & {"news24", "biznews", "moneyweb", "netwerk24", "rapport"}


def _score_rows(out):
    rows = {}
    for path in sorted(out.rglob("*.html")):
        text = path.read_text(encoding="utf-8")
        found = re.findall(r'<tr class="score-row".*?</tr>', text, re.S)
        if found:
            rows[str(path.relative_to(out))] = found
    return rows


def test_news24_scores_and_findings_remain_unchanged(tmp_path, monkeypatch):
    current = tmp_path / "current"
    build_site.build(current)

    data = tmp_path / "previous-data"
    shutil.copytree(DATA, data, ignore=shutil.ignore_patterns("fetched_articles"))
    config = _config(data)
    previous = copy.deepcopy(config)
    previous["outlets"]["news24"].pop("collector_enabled")
    previous["outlets"]["news24"].pop("terms_checked")
    (data / "collectors.json").write_text(json.dumps(previous), encoding="utf-8")
    monkeypatch.setattr(build_site, "DATA", data)
    before = tmp_path / "before"
    build_site.build(before)

    assert _score_rows(current) == _score_rows(before)
    page = (current / "p" / "news24" / "index.html").read_text(encoding="utf-8")
    if all(method_flags.load_flags(DATA).values()):
        values = {
            row.get("actor"): (row.get("n"), row.get("score"))
            for row in (
                dict(re.findall(r'data-([a-z]+)="([^"]*)"', m))
                for m in re.findall(r'<tr class="score-row"([^>]*)>', page)
            )
        }
        assert values["AfriForum"] == ("10", "-1.15")
        assert values["ANC"] == ("8", "-1.06")
        assert values["Solidarity"] == ("5", "-1.10")

    old_page = (before / "p" / "news24" / "index.html").read_text(encoding="utf-8")
    for marker in ("<h2>Writers and editors</h2>",):
        assert page.split(marker, 1)[1].split("</main>", 1)[0] == old_page.split(marker, 1)[1].split("</main>", 1)[0]

    assert f"<dt>Collection</dt><dd>{NOTE}" in page
    assert '<dd data-status="Scored">Scored</dd>' in page
    home = (current / "index.html").read_text(encoding="utf-8")
    row = re.search(r'<tr data-outlet="news24">(.*?)</tr>', home, re.S).group(1)
    assert NOTE in row
    coverage = (current / "coverage" / "index.html").read_text(encoding="utf-8")
    section = coverage.split("<h2>Outlets not automatically collected</h2>", 1)[1].split("</ul>", 1)[0]
    for name in ("News24", "BizNews", "Moneyweb", "Netwerk24", "Rapport"):
        assert f"<li>{name}: publisher terms." in section
    manifest = json.loads((current / "manifest.json").read_text(encoding="utf-8"))
    news = next(p for p in manifest["register"] if p["id"] == "news24")
    assert news["in_collector"] is False and news["coded"] is True


def test_methodology_records_publisher_terms():
    text = (ROOT / "docs" / "METHODOLOGY.md").read_text(encoding="utf-8")
    section = text.split("## Publisher terms", 1)[1].split("\n## ", 1)[0]
    for phrase in (
        "forbid automated collection",
        "News24 is read manually only",
        "short excerpts for criticism and review",
        "non-commercial",
        "EWN findings quote the minimum needed",
    ):
        assert phrase in section
