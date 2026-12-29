"""CHG-MW-040 review fixes: hidden free-portion content, publisher terms and RFC wording."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import fetch_draw  # noqa: E402
import method_flags  # noqa: E402
import test_collectors as collector_tests  # noqa: E402

DATA = ROOT / "data"
FIXTURE = ROOT / "tests" / "fixtures" / "free_portion_hidden_paywalled_paragraphs.html"
FIVE = ("timeslive", "sunday_times", "business_day", "netwerk24", "rapport")
FORBIDDEN = {"biznews", "moneyweb", "netwerk24", "rapport"}
NEW = set(method_flags.EXPANSION_COLLECTOR_OUTLETS) | set(method_flags.FREE_PORTION_COLLECTOR_OUTLETS)
ALL_ON = {name: True for name in method_flags.FLAGS}

TEASERS = [
    "TEASERONE The finance minister opened the budget debate on Tuesday morning.",
    "TEASERTWO Opposition parties responded to the spending plan. Debate will continue.",
    "TEASERTHREE The final visible paragraph before the subscription notice.",
]


@pytest.mark.parametrize("oid", FIVE)
def test_only_visible_teasers_are_stored_from_locked_pages(tmp_path, monkeypatch, oid):
    html = FIXTURE.read_text(encoding="utf-8")
    portion = fetch_draw.visible_portion(html)
    assert portion["free_paragraphs"] == TEASERS
    assert method_flags.load_flags(DATA)["free_portion_sampling_active"] is True

    data, rows = collector_tests._run_fetch_draw(tmp_path, monkeypatch, {oid: html})
    row = rows[oid]
    assert row["status"] == "free_portion"
    text, suffixes, folder = collector_tests._stored(data, row)
    assert suffixes == [".txt"]
    expected = [
        "Locked budget story",
        "A short public summary of the locked budget story that every reader can see.",
        "Visible caption of the budget debate.",
        *TEASERS,
    ]
    assert text.split("\n\n", 1)[1] == "\n".join(expected) + "\n"
    for p in list(folder.rglob("*")) + [tmp_path / "neutral_random_v7_fetch_status.csv"]:
        if p.is_file():
            assert "SECRET" not in p.read_text(encoding="utf-8", errors="ignore")


@pytest.mark.parametrize("opening,closing", [
    ("<div hidden>", "</div>"),
    ("<div aria-hidden='TRUE'>", "</div>"),
    ("<div style='display:none'>", "</div>"),
    ("<div style='display : none !important;'>", "</div>"),
    ("<div style='visibility:/**/hidden'>", "</div>"),
    ("<div class='article section paywalled-content'>", "</div>"),
    ("<div class='locked-content'>", "</div>"),
])
def test_hidden_ancestor_around_the_whole_article_drops_its_paragraphs(opening, closing):
    html = (
        "<html><body><h1>Headline</h1>" + opening
        + "<article class='b-article-body'></article>"
        + '<article class="b-article-body"><p>Secret text.</p></article>'
        + closing
        + '<article class="b-article-body"><p>Visible text.</p></article></body></html>'
    )
    assert fetch_draw.visible_portion(html)["free_paragraphs"] == ["Visible text."]


def test_hidden_paragraphs_themselves_and_unclosed_hidden_elements_are_dropped():
    html = (
        '<article class="b-article-body">'
        "<p hidden>One.</p><p>Visible.</p>"
        '<p hidden>Hidden unclosed paragraph.<p>Also visible.</p>'
        "<p>Visible <span aria-hidden='true'>inside</span> paragraph.</p>"
        "</article>"
    )
    assert fetch_draw.visible_portion(html)["free_paragraphs"] == [
        "Visible.", "Also visible.", "Visible paragraph."
    ]
    unclosed = (
        '<article class="b-article-body"><p>Visible.</p>'
        "<div hidden><p>Secret one.</p><p>Secret two.</p></article>"
    )
    assert "Secret" not in json.dumps(fetch_draw.visible_portion(unclosed))


def test_generic_classes_do_not_drop_visible_teasers():
    html = (
        '<article class="b-article-body premium">'
        '<p class="hidden md-note has-paywall">Visible in this responsive layout.</p>'
        '<p aria-hidden="false" style="display:block; visibility:visible">Visible text.</p>'
        "</article>"
    )
    assert fetch_draw.visible_portion(html)["free_paragraphs"] == [
        "Visible in this responsive layout.", "Visible text."
    ]


def _config():
    return json.loads((DATA / "collectors.json").read_text(encoding="utf-8"))


def _assert_terms(oid, outlet):
    terms = outlet.get("terms_checked")
    assert isinstance(terms, dict), oid
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", terms.get("checked_on", "")), oid
    assert isinstance(terms.get("note"), str) and len(terms["note"].strip()) >= 20, oid
    assert terms.get("automated_collection") in {"forbidden", "conditional", "not_addressed", "unknown"}, oid
    url = terms.get("url")
    if terms.get("terms_found") == "not_found":
        assert url is None, oid
    else:
        assert isinstance(url, str) and url.startswith("https://"), oid


def test_every_active_new_outlet_has_a_publisher_terms_note():
    config = _config()
    outlets = config["outlets"]
    flags = method_flags.load_flags(DATA)
    assert len(NEW) == 13
    for oid, outlet in outlets.items():
        if oid in NEW and method_flags.outlet_active(oid, flags, config):
            _assert_terms(oid, outlet)
            assert outlet["terms_checked"]["automated_collection"] != "forbidden", oid
    # Disabled new outlets retain the record explaining why they are inactive.
    for oid in NEW:
        _assert_terms(oid, outlets[oid])


def test_outlets_whose_terms_forbid_automated_collection_are_inactive(tmp_path, monkeypatch):
    config = _config()
    recorded = {
        oid for oid, o in config["outlets"].items()
        if (o.get("terms_checked") or {}).get("automated_collection") == "forbidden"
    }
    # News24's terms also forbid automated collection; the owner accepted that risk (CHG-MW-042).
    assert recorded == FORBIDDEN | {"news24"}
    assert method_flags.outlet_active("news24", ALL_ON, config) is True
    for oid in FORBIDDEN:
        assert config["outlets"][oid]["collector_enabled"] is False
        assert method_flags.outlet_active(oid, ALL_ON, config) is False
        # Either safeguard alone is enough to keep the outlet inactive.
        one = json.loads(json.dumps(config))
        one["outlets"][oid].pop("collector_enabled")
        assert method_flags.outlet_active(oid, ALL_ON, one) is False
        two = json.loads(json.dumps(config))
        two["outlets"][oid]["terms_checked"]["automated_collection"] = "unknown"
        assert method_flags.outlet_active(oid, ALL_ON, two) is False

    active = method_flags.active_collector_config(config, ALL_ON)
    assert not (FORBIDDEN & set(active["outlets"]))
    assert not (FORBIDDEN & {w.get("outlet_id") for w in active.get("tls_watch", [])})

    calls = []
    import test_method_flag_flip as flip

    data = tmp_path / "data"
    data.mkdir()
    (data / "collectors.json").write_bytes((DATA / "collectors.json").read_bytes())
    (data / "method_flags.json").write_bytes((DATA / "method_flags.json").read_bytes())
    monkeypatch.setattr(fetch_draw, "DATA", data)

    def fake_fetch(self, url, outlet_id=""):
        calls.append(outlet_id)
        return FIXTURE.read_bytes()

    monkeypatch.setattr(collector_tests.collect.Collector, "fetch_bytes", fake_fetch)
    draw = tmp_path / "draw.csv"
    lines = [flip.FIELDS]
    for i, oid in enumerate(sorted(FORBIDDEN), 1):
        lines.append(f"{oid},2026-W51,{i},https://example.org/news/{oid},2026-12-20T09:00:00+0200\n")
    draw.write_text("".join(lines), encoding="utf-8")
    out = tmp_path / "status.csv"
    rc = fetch_draw.main([
        "--rule", str(DATA / "sampling" / "neutral_random_v6.json"),
        "--candidates", str(flip._empty_csv(tmp_path / "candidates.csv")),
        "--draw", str(draw), "--out", str(out),
        "--outlets", ",".join(sorted(FORBIDDEN)),
        "--errors", str(tmp_path / "errors.csv"), "--delay", "0",
    ])
    assert rc == 0
    assert calls == []

    import sample_neutral_random as sampler
    monkeypatch.setattr(sampler, "DATA", data)
    rule = {"algorithm_id": "neutral_random_v7", "seed": 1, "k_per_outlet_week": 2,
            "window_start": "2026-12-01", "window_end": "2026-12-29"}
    candidates = [
        {"outlet_id": oid, "url": f"https://example.org/news/{oid}-2026-12-20",
         "published_at": "2026-12-20T09:00:00+0200", "title": "Example"}
        for oid in sorted(FORBIDDEN | {"news24"})
    ]
    drawn, _ = sampler.draw(candidates, rule, set(), names_path=ROOT / "tests" / "fixtures" / "synthetic_private_names.txt")
    assert {r["outlet_id"] for r in drawn} == {"news24"}


def test_rfc_040_supersedes_the_incorrect_scored_wording_of_rfc_039():
    rfc = (ROOT / "changes" / "RFC-CHG-MW-040.md").read_text(encoding="utf-8")
    section = rfc.split("## 2. Clarification of the CHG-MW-039 wording", 1)[1].split("\n## 3.", 1)[0]
    flat = " ".join(section.split())
    assert "RFC-CHG-MW-039 line 16" in flat
    assert '"are now scored"' in flat
    assert "That wording was inaccurate." in flat
    assert "It is superseded by this section" in flat
    assert "those three outlets, and their writers, are now subject to the same normal thresholds" in flat
    assert "provisional for 5–9, full for 10 or more" in flat
    assert "Below 5, only the findings are shown." in flat
