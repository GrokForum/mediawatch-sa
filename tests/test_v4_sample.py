"""CHG-MW-034: the neutral_random_v4 sample (10-15 Dec 2026) is complete and matches the locked draw."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
FILES = {
    "news24": "news24_pilot_findings.json",
    "daily_investor": "dailyinvestor_pilot_findings.json",
    "newsday": "newsday_pilot_findings.json",
    "daily_maverick": "dailymaverick_phase2_findings.json",
    "groundup": "groundup_phase2_findings.json",
    "citizen": "citizen_phase2_findings.json",
}
ALLOWED_LABELS = {"Proven", "Established", "Alleged", "Disputed", "Not established"}


def _docs():
    return {pid: json.loads((DATA / fn).read_text(encoding="utf-8")) for pid, fn in FILES.items()}


def test_v4_rule_pins_the_public_draw():
    rule = json.loads((DATA / "sampling" / "neutral_random_v4.json").read_text(encoding="utf-8"))
    assert rule["algorithm_id"] == "neutral_random_v4" and rule["window_start"] == "2026-12-10" and rule["window_end"] == "2026-12-15"
    got = hashlib.sha256((DATA / "sampling" / "neutral_random_draw_v4.csv").read_bytes()).hexdigest()
    assert got == rule["draw_sha256"]


def test_v4_articles_match_fetch_status():
    rows = list(csv.DictReader(open(DATA / "sampling" / "neutral_random_v4_fetch_status.csv", encoding="utf-8")))
    assert len(rows) == 24 and all(r["headline"] == "" for r in rows)
    want = {(r["outlet_id"], r["url"]) for r in rows}
    got = set()
    for pid, doc in _docs().items():
        v4 = [a for a in doc["articles"] if a.get("v4_draw")]
        assert len(v4) == 4, pid
        for a in v4:
            assert a["algorithm_id"] == "neutral_random_v4" and a["sample_frame"] == "neutral_random"
            assert a["visible_scope"] in ("full_text", "free_portion")
            assert (a["access"] == "free_portion") == (a["visible_scope"] == "free_portion")
            got.add((pid, a["url"]))
    assert got == want


def test_v4_every_article_is_coded_clean_or_has_a_finding():
    for pid, doc in _docs().items():
        clean = {c["article_id"] for c in doc["balanced_controls"] if c.get("algorithm_id") == "neutral_random_v4"}
        found = {f.get("article_id") for f in doc["findings"]}
        for a in doc["articles"]:
            if a.get("v4_draw"):
                assert (a["id"] in clean) != (a["id"] in found), a["id"]


def test_v4_run_has_no_finding():
    """CHG-MW-034: the one proposed finding was withdrawn after independent review; 24 pages coded, 0 findings."""
    for pid, doc in _docs().items():
        assert not [f for f in doc["findings"] if f.get("coder") == "mediawatch-sa-034"], pid


def test_v4_findings_follow_method():
    n = 0
    for pid, doc in _docs().items():
        posts = {p["id"]: p for p in doc.get("public_posts", [])}
        arts = {a["id"]: a for a in doc["articles"]}
        for f in doc["findings"]:
            if f.get("coder") != "mediawatch-sa-034":
                continue
            n += 1
            assert f["fact_label"] in ALLOWED_LABELS and f["direction"] in ("FOR", "AGAINST")
            assert f["steelman_for"].strip() and f["steelman_against"].strip()
            assert abs(f["signed_score"]) == f["weight"]
            assert not f.get("public_post_id") and arts[f["article_id"]].get("v4_draw") and f["url"] == arts[f["article_id"]]["url"]
    assert n == 0
