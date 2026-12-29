"""CHG-MW-042: final owner decisions on publisher robots and terms. All requests are offline."""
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
PAUSED = {"timeslive", "sunday_times", "business_day", "sowetan", "iol", "citizen"}
OTHERS = {"daily_maverick", "groundup", "mail_guardian", "politicsweb",
          "daily_investor", "newsday", "ewn", "maroela"}
EARLIER_INACTIVE = {"biznews", "moneyweb", "netwerk24", "rapport"}
BASIS = "non-commercial, short excerpts for criticism only"
LABEL = "Not automatically collected (publisher robots/terms)"
FIELDS = "outlet_id,iso_week,draw_index,url,published_at,title\n"
RULE = {"algorithm_id": "neutral_random_v7", "seed": 1, "k_per_outlet_week": 5,
        "window_start": "2026-12-01", "window_end": "2026-12-29"}

NUMERIC_SCORES = {
    ("p/daily_investor/index.html", "publication", "ANC", "5", "-1.35"),
    ("p/daily_investor/index.html", "publication", "Ramaphosa", "5", "0.00"),
    ("p/news24/index.html", "publication", "AfriForum", "10", "-1.15"),
    ("p/news24/index.html", "publication", "ANC", "8", "-1.06"),
    ("p/news24/index.html", "publication", "Solidarity", "5", "-1.10"),
    ("p/newsday/index.html", "publication", "ANC", "10", "-1.15"),
    ("p/newsday/index.html", "publication", "AfriForum", "5", "0.70"),
    ("p/newsday/index.html", "publication", "DA", "5", "0.05"),
    ("w/newsday_desk/index.html", "person", "ANC", "10", "-1.15"),
    ("w/newsday_desk/index.html", "person", "AfriForum", "5", "0.70"),
    ("w/newsday_desk/index.html", "person", "DA", "5", "0.05"),
    ("w/pieter_du_toit/index.html", "person", "ANC", "5", "-1.00"),
}


def _config(data=DATA):
    return json.loads((data / "collectors.json").read_text(encoding="utf-8"))


@pytest.fixture(params=[False, True], ids=["flags-off", "flags-on"])
def data(request, tmp_path, monkeypatch):
    d = tmp_path / "data"
    d.mkdir()
    shutil.copyfile(DATA / "collectors.json", d / "collectors.json")
    flags = {name: request.param for name in method_flags.FLAGS}
    (d / "method_flags.json").write_text(json.dumps(flags), encoding="utf-8")
    for module in (collect, fetch_draw, sampler):
        monkeypatch.setattr(module, "DATA", d)
    return d


def _candidates(outlets):
    return [
        {"outlet_id": oid, "url": f"https://example.org/news/{oid}",
         "published_at": "2026-12-23T09:00:00+0200", "title": "Example"}
        for oid in sorted(outlets)
    ]


def _csv(path, outlets):
    body = FIELDS
    for i, oid in enumerate(sorted(outlets), 1):
        body += f"{oid},2026-W52,{i},https://example.org/news/{oid},2026-12-23T09:00:00+0200,Example" + "\n"
    path.write_text(body, encoding="utf-8")
    return path


def _fetch(tmp_path, monkeypatch, outlets, mode="free_portion"):
    calls = []

    def fake(self, url, outlet_id=""):
        calls.append((url, outlet_id))
        return None

    monkeypatch.setattr(collect.Collector, "fetch_bytes", fake)
    monkeypatch.setattr(sampler, "load_private_name_terms", lambda path=None: ["ZZZSYNTHETICPRIVATEAAA"])
    draw = _csv(tmp_path / "draw.csv", set(_config()["outlets"]))
    candidates = _csv(tmp_path / "candidates.csv", set())
    out = tmp_path / "status.csv"
    rc = fetch_draw.main([
        "--rule", str(DATA / "sampling" / "neutral_random_v6.json"),
        "--candidates", str(candidates), "--draw", str(draw), "--out", str(out),
        "--outlets", ",".join(sorted(outlets)), "--paywall-mode", mode,
        "--errors", str(tmp_path / "errors.csv"), "--delay", "0",
    ])
    assert rc == 0
    return calls, out


def test_news24_is_active_collected_drawn_and_fetched(tmp_path, monkeypatch, data):
    config = _config(data)
    news = config["outlets"]["news24"]
    terms = news["terms_checked"]
    assert news.get("collector_enabled", True) is True
    assert method_flags.outlet_active("news24", method_flags.load_flags(data), config) is True
    assert terms["automated_collection"] == "forbidden"
    assert "24.com User Rules" in terms["note"]
    assert "robots.txt blocks named AI agents" in terms["note"]
    assert terms["owner_decision"] == "resume collection as before and accept the risk"
    assert terms["owner_decision_on"] == "2026-12-29"

    drawn, _ = sampler.draw(_candidates({"news24"}), RULE, set(), names_path=NAMES)
    assert [r["outlet_id"] for r in drawn] == ["news24"]

    calls = []

    def fake(self, url, outlet_id=""):
        calls.append((url, outlet_id))
        return None

    monkeypatch.setattr(collect.Collector, "fetch_bytes", fake)
    rc = collect.main([
        "--config", str(data / "collectors.json"),
        "--from", "2026-12-23", "--to", "2026-12-23",
        "--outlets", "news24",
        "--out", str(tmp_path / "collected.csv"),
        "--errors", str(tmp_path / "collect-errors.csv"), "--delay", "0",
    ])
    assert rc in (0, 1)  # the fake returns no content, which may be logged as an error
    assert any("news24.com" in url and "sitemap" in url for url, oid in calls if oid == "news24")
    assert any(url == "https://feeds.24.com/articles/news24/topstories/rss" for url, _ in calls)

    fetched, _ = _fetch(tmp_path, monkeypatch, {"news24"})
    assert [oid for _, oid in fetched] == ["news24"]


def test_news24_exception_does_not_extend_to_other_outlets():
    config = _config()
    flags = method_flags.load_flags(DATA)
    for oid in EARLIER_INACTIVE:
        config["outlets"][oid].pop("collector_enabled")
        config["outlets"][oid]["terms_checked"]["owner_decision"] = (
            "resume collection as before and accept the risk")
        assert method_flags.outlet_active(oid, flags, config) is False, oid
    config["outlets"]["news24"]["terms_checked"].pop("owner_decision")
    assert method_flags.outlet_active("news24", flags, config) is False


@pytest.mark.parametrize("oid", sorted(PAUSED))
def test_each_paused_outlet_is_never_drawn_or_fetched_when_passed_directly(tmp_path, monkeypatch, data, oid):
    config = _config(data)
    terms = config["outlets"][oid]["terms_checked"]
    assert config["outlets"][oid]["collector_enabled"] is False
    assert terms["owner_decision"] == "keep automated collection paused"
    assert terms["owner_decision_on"] == "2026-12-29"
    assert "AI assistant or retrieval agents" in terms["robots_note"]
    if oid == "citizen":
        assert terms["tdm_reservation"].endswith("/.well-known/tdmrep.json")

    flags = method_flags.load_flags(data)
    assert method_flags.outlet_active(oid, flags, config) is False
    only_terms = json.loads(json.dumps(config))
    only_terms["outlets"][oid].pop("collector_enabled")
    assert method_flags.outlet_active(oid, flags, only_terms) is False

    drawn, _ = sampler.draw(_candidates({oid}), RULE, set(), names_path=NAMES)
    assert drawn == []
    for mode in ("free_portion", "replace"):
        fetched, out = _fetch(tmp_path, monkeypatch, {oid}, mode)
        assert fetched == []
        assert oid not in out.read_text(encoding="utf-8")
    assert not [p for p in (data / "fetched_articles").rglob("*") if p.is_file()]


@pytest.mark.parametrize("requested", ["", ",".join(sorted(PAUSED))])
def test_collector_and_sampler_skip_all_six_paused_outlets(tmp_path, monkeypatch, data, requested):
    calls = []

    def fake(self, url, outlet_id=""):
        calls.append((url, outlet_id))
        return None

    monkeypatch.setattr(collect.Collector, "fetch_bytes", fake)
    rc = collect.main([
        "--config", str(data / "collectors.json"),
        "--from", "2026-12-23", "--to", "2026-12-23",
        "--outlets", requested,
        "--out", str(tmp_path / "collected.csv"),
        "--errors", str(tmp_path / "errors.csv"), "--delay", "0",
    ])
    assert rc == 0
    assert not ({oid for _, oid in calls} & (PAUSED | EARLIER_INACTIVE))
    if not requested:
        assert "news24" in {oid for _, oid in calls}

    drawn, _ = sampler.draw(_candidates(set(_config(data)["outlets"])), RULE, set(), names_path=NAMES)
    assert not ({r["outlet_id"] for r in drawn} & (PAUSED | EARLIER_INACTIVE))


def test_eight_other_outlets_stay_active(tmp_path, monkeypatch):
    config = _config()
    flags = method_flags.load_flags(DATA)
    for oid in OTHERS:
        assert method_flags.outlet_active(oid, flags, config) is True, oid
    for oid in OTHERS | {"news24"}:
        assert config["outlets"][oid]["collection_basis"] == BASIS, oid
    assert config["outlets"]["ewn"]["quotation_note"] == "EWN findings quote the minimum needed."
    active = set(method_flags.active_collector_config(config, flags)["outlets"])
    assert active == OTHERS | {"news24"}

    drawn, _ = sampler.draw(_candidates(OTHERS), RULE, set(), names_path=NAMES)
    assert {r["outlet_id"] for r in drawn} == OTHERS

    d = tmp_path / "data"
    d.mkdir()
    for name in ("collectors.json", "method_flags.json"):
        shutil.copyfile(DATA / name, d / name)
    monkeypatch.setattr(fetch_draw, "DATA", d)
    fetched, _ = _fetch(tmp_path, monkeypatch, OTHERS)
    assert {oid for _, oid in fetched} == OTHERS


def _score_rows(out):
    rows = {}
    for path in sorted(out.rglob("*.html")):
        found = re.findall(r'<tr class="score-row".*?</tr>', path.read_text(encoding="utf-8"), re.S)
        if found:
            rows[str(path.relative_to(out))] = found
    return rows


def test_existing_scores_and_counts_remain_and_site_shows_collection_status(tmp_path, monkeypatch):
    current = tmp_path / "current"
    build_site.build(current)
    manifest = json.loads((current / "manifest.json").read_text(encoding="utf-8"))

    numeric = set()
    for rel, rows in _score_rows(current).items():
        for row in rows:
            attrs = dict(re.findall(r'data-([a-z]+)="([^"]*)"', row.split(">", 1)[0]))
            if attrs.get("score"):
                numeric.add((rel, attrs["level"], attrs["actor"], attrs["n"], attrs["score"]))
    assert len(NUMERIC_SCORES) == 12
    assert numeric == NUMERIC_SCORES

    # Restore the CHG-MW-040 collector states in a temporary copy to compare existing content.
    before_data = tmp_path / "before-data"
    shutil.copytree(DATA, before_data, ignore=shutil.ignore_patterns("fetched_articles"))
    config = _config(before_data)
    config["outlets"]["news24"].pop("terms_checked")
    for oid in PAUSED:
        config["outlets"][oid].pop("collector_enabled")
        config["outlets"][oid]["terms_checked"].pop("owner_decision")
    (before_data / "collectors.json").write_text(json.dumps(config), encoding="utf-8")
    monkeypatch.setattr(build_site, "DATA", before_data)
    before = tmp_path / "before"
    build_site.build(before)
    assert _score_rows(current) == _score_rows(before)
    old_home = (before / "index.html").read_text(encoding="utf-8")

    home = (current / "index.html").read_text(encoding="utf-8")
    register = {p["id"]: p for p in manifest["register"]}
    for oid in PAUSED:
        assert register[oid]["in_collector"] is False, oid
        row = re.search(r'<tr data-outlet="' + oid + r'">(.*?)</tr>', home, re.S).group(1)
        old = re.search(r'<tr data-outlet="' + oid + r'">(.*?)</tr>', old_home, re.S).group(1)
        assert LABEL in row, oid
        assert re.findall(r'data-count="[^"]+">[^<]*', row) == re.findall(r'data-count="[^"]+">[^<]*', old)
        page = current / "p" / oid / "index.html"
        if page.is_file():
            assert f"<dt>Collection</dt><dd>{LABEL}</dd>" in page.read_text(encoding="utf-8")

    news = (current / "p" / "news24" / "index.html").read_text(encoding="utf-8")
    coverage = (current / "coverage" / "index.html").read_text(encoding="utf-8")
    assert register["news24"]["in_collector"] is True
    assert "no longer automatically collected" not in news
    assert "News24 is no longer automatically collected" not in coverage
    for page in (news, coverage):
        assert "manual reading" not in page
        assert "read manually only" not in page
    section = coverage.split("<h2>Outlets not automatically collected</h2>", 1)[1].split("</ul>", 1)[0]
    assert section.count("<li>") == len(PAUSED | EARLIER_INACTIVE)
    assert LABEL in section
    assert "free-portion sampling currently covers no active outlet" in coverage
    assert manifest["method_flags"] == method_flags.load_flags(DATA)
    assert all(manifest["method_flags"].values())


def test_methodology_records_publisher_terms():
    text = (ROOT / "docs" / "METHODOLOGY.md").read_text(encoding="utf-8")
    section = text.split("## Publisher terms", 1)[1].split(chr(10) + "## ", 1)[0]
    for phrase in (
        "TimesLIVE, Sunday Times, Business Day, Sowetan, IOL and The Citizen",
        "resume collection as before and accept the risk",
        "short excerpts for criticism and review",
        "non-commercial",
        "EWN findings quote the minimum needed",
    ):
        assert phrase in section


RUNTIME_ROBOTS_CLAIMS = [
    r"(?:each|every|all)\s+(?:access(?:es)?|requests?|fetches?|collections?)[^.]{0,100}robots",
    r"(?:check(?:s|ed|ing)?|read(?:s)?|consult(?:s|ed)?|verif(?:y|ies|ied)|respect(?:s|ed)?|obey(?:s|ed)?|enforc(?:e|es|ed))[^.]{0,60}robots(?:\.txt)?",
    r"robots(?:\.txt)?[^.]{0,80}(?:is|are|are\s+always)?\s*(?:checked|read|consulted|verified|respected|obeyed|enforced)",
    r"robots(?:\.txt)?[^.]{0,80}(?:before|prior to|at)\s+(?:each|every|fetch|access)",
]
NO_RUNTIME_ROBOTS = "there is no automatic robots.txt check at fetch time"


def _runtime_robots_claims(text):
    import html
    plain = html.unescape(re.sub(r"<[^>]+>", " ", text))
    plain = " ".join(plain.split()).lower().replace(NO_RUNTIME_ROBOTS, "")
    return [m.group(0) for pattern in RUNTIME_ROBOTS_CLAIMS for m in re.finditer(pattern, plain)]


def test_built_site_makes_no_claim_of_robots_check_at_access_time(tmp_path):
    out = tmp_path / "site"
    build_site.build(out)
    assert _runtime_robots_claims(
        "Each access is checked against robots.txt and uses public RSS or a sitemap, with TLS verification on."
    )
    for path in sorted(out.rglob("*")):
        if path.is_file():
            claims = _runtime_robots_claims(path.read_text(encoding="utf-8"))
            assert not claims, (str(path.relative_to(out)), claims)

    coverage = (out / "coverage" / "index.html").read_text(encoding="utf-8")
    assert (
        "Collection follows a per-outlet terms and robots review recorded in the collector configuration; "
        "there is no automatic robots.txt check at fetch time."
    ) in coverage
    assert (
        "Historical entries: The Citizen and IOL; their coded data is kept, "
        "but they are no longer automatically collected."
    ) in coverage

    method = (out / "method" / "index.html").read_text(encoding="utf-8")
    assert "draft, not-for-profit research site" in method
    assert "AGPL-3.0" in method and "CC BY-SA 4.0" in method
    assert "do not extend to official or third-party source material, including quoted excerpts" in method
    assert "criticism and review on a non-commercial site" not in method
