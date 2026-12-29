"""CHG-MW-036: the neutral_random_v5 sample (15-22 Dec 2026) is complete and matches the locked draw."""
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
EXPECTED_SLOTS = {
    "news24": 4,
    "daily_investor": 4,
    "newsday": 4,
    "daily_maverick": 4,
    "groundup": 2,  # 2 in 2026-W51; 0 articles published in 2026-W52 (21-22 Dec holiday break)
    "citizen": 4,
}
ALLOWED_LABELS = {"Proven", "Established", "Alleged", "Disputed", "Not established"}


def _docs():
    return {pid: json.loads((DATA / fn).read_text(encoding="utf-8")) for pid, fn in FILES.items()}


def test_v5_rule_pins_the_public_draw():
    rule = json.loads((DATA / "sampling" / "neutral_random_v5.json").read_text(encoding="utf-8"))
    assert rule["algorithm_id"] == "neutral_random_v5" and rule["window_start"] == "2026-12-15" and rule["window_end"] == "2026-12-22"
    got = hashlib.sha256((DATA / "sampling" / "neutral_random_draw_v5.csv").read_bytes()).hexdigest()
    assert got == rule["draw_sha256"]


def test_v5_articles_match_fetch_status():
    rows = list(csv.DictReader(open(DATA / "sampling" / "neutral_random_v5_fetch_status.csv", encoding="utf-8")))
    assert len(rows) == 22 and all(r["headline"] == "" for r in rows)
    want = {(r["outlet_id"], r["url"]) for r in rows}
    got = set()
    for pid, doc in _docs().items():
        v5 = [a for a in doc["articles"] if a.get("v5_draw")]
        assert len(v5) == EXPECTED_SLOTS[pid], pid
        for a in v5:
            assert a["algorithm_id"] == "neutral_random_v5" and a["sample_frame"] == "neutral_random"
            assert a["visible_scope"] in ("full_text", "free_portion")
            assert (a["access"] == "free_portion") == (a["visible_scope"] == "free_portion")
            got.add((pid, a["url"]))
    assert got == want


def test_v5_every_article_is_coded_clean_or_has_a_finding():
    for pid, doc in _docs().items():
        clean = {c["article_id"] for c in doc["balanced_controls"] if c.get("algorithm_id") == "neutral_random_v5"}
        found = {f.get("article_id") for f in doc["findings"]}
        for a in doc["articles"]:
            if a.get("v5_draw"):
                assert (a["id"] in clean) != (a["id"] in found), a["id"]


def test_v5_findings_follow_method():
    n = 0
    seen_ids = set()
    for pid, doc in _docs().items():
        arts = {a["id"]: a for a in doc["articles"]}
        for f in doc["findings"]:
            if f.get("coder") != "mediawatch-sa-036":
                continue
            n += 1
            seen_ids.add(f["id"])
            assert f["fact_label"] in ALLOWED_LABELS and f["direction"] in ("FOR", "AGAINST")
            assert f["steelman_for"].strip() and f["steelman_against"].strip()
            assert abs(f["signed_score"]) == f["weight"]
            assert not f.get("public_post_id") and arts[f["article_id"]].get("v5_draw") and f["url"] == arts[f["article_id"]]["url"]
    assert n == 2 and seen_ids == {"F-DM-NRV5-01", "F-ND-NRV5-01"}
