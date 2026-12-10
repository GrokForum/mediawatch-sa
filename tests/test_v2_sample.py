"""CHG-MW-030: the neutral_random_v2 sample (20 Nov-10 Dec 2026) is complete and matches the locked draw."""
import csv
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


def test_v2_articles_match_fetch_status():
    rows = list(csv.DictReader(open(DATA / "sampling" / "neutral_random_v2_fetch_status.csv", encoding="utf-8")))
    assert len(rows) == 48
    want = {(r["outlet_id"], r["url"]) for r in rows}
    got = set()
    for pid, doc in _docs().items():
        v2 = [a for a in doc["articles"] if a.get("v2_draw")]
        assert len(v2) == 8, pid
        for a in v2:
            assert a["algorithm_id"] == "neutral_random_v2"
            assert a["sample_frame"] in ("neutral_random", "replacement_after_locked")
            assert not a.get("v1_draw")
            assert a["access"] == "full_text_curl"
            got.add((pid, a["url"]))
    assert got == want


def test_v2_every_article_is_coded_clean_or_has_a_finding():
    for pid, doc in _docs().items():
        clean = {c["article_id"] for c in doc["balanced_controls"] if c.get("algorithm_id") == "neutral_random_v2"}
        found = {f.get("article_id") for f in doc["findings"]}
        for a in doc["articles"]:
            if a.get("v2_draw"):
                assert (a["id"] in clean) != (a["id"] in found), a["id"]


def test_chg_030_findings_follow_method():
    n = 0
    for pid, doc in _docs().items():
        posts = {p["id"]: p for p in doc.get("public_posts", [])}
        arts = {a["id"]: a for a in doc["articles"]}
        for f in doc["findings"]:
            if f.get("coder") != "mediawatch-sa-030":
                continue
            n += 1
            assert f["fact_label"] in ALLOWED_LABELS
            assert f["direction"] in ("FOR", "AGAINST")
            assert f["steelman_for"].strip() and f["steelman_against"].strip()
            assert abs(f["signed_score"]) == f["weight"]
            if f.get("public_post_id"):
                assert f["quote"] in posts[f["public_post_id"]]["text"]
            else:
                a = arts[f["article_id"]]
                assert (a.get("v2_draw") or a.get("visible_scope") == "free_portion") and f["url"] == a["url"]
    assert n == 14  # 10 from the free-text run, 3 on the free portion of locked columns, 1 post amplifying one of them
