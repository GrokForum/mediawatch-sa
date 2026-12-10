"""Semantic CI checks (CHG-MW-030c, second review of 48f2dc1, findings 3 and 8).

These run in CI with no local files. They read only tracked files: the findings documents,
the public v2 draw and the public v2 fetch-status table. The candidate and replacement-attempt
tables are private (owner option A) and are never read here.

Frame rule for a coded `neutral_random_v2` article (RFC-CHG-MW-030, second-review fix):
  * its URL is an original drawn pick (in `neutral_random_draw_v2.csv`)  -> `neutral_random`;
  * it is a replacement pick, and the slot's original drawn pick is also a coded article
    (a locked News24 draw slot coded from its free portion)              -> `replacement_after_locked`;
  * it is a replacement pick, and the original drawn pick was not an article, so the
    replacement fills the slot (v1 rule)                                  -> `neutral_random`.
A slot is (outlet, ISO week, draw index). For a `v2_draw` article the fetch-status table gives
the slot. For a `v2_locked_try` article the id suffix `-YYYYWww-<draw>-<try>` gives it.

A legitimate change to a pinned value must update the pin in the same commit and explain it
in its RFC.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SAMPLING = DATA / "sampling"

FINDINGS_FILES = [
    "news24_pilot_findings.json",
    "dailyinvestor_pilot_findings.json",
    "newsday_pilot_findings.json",
    "dailymaverick_phase2_findings.json",
    "groundup_phase2_findings.json",
    "citizen_phase2_findings.json",
]
LOCKED_ID = re.compile(r"-NRV2L-(\d{4}W\d\d)-(\d+)-(\d+)$")


def _json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _docs() -> dict:
    return {fn: _json(DATA / fn) for fn in FINDINGS_FILES}


def v2_slot_frames(docs: dict | None = None) -> dict:
    """Return {article_id: (actual_frame, expected_frame)} for every coded v2 article."""
    docs = docs or _docs()
    drawn = {r["url"] for r in _csv(SAMPLING / "neutral_random_draw_v2.csv")}
    slot_of_url = {}
    for r in _csv(SAMPLING / "neutral_random_v2_fetch_status.csv"):
        slot = (r["outlet_id"], r["iso_week"], r["draw_index"])
        for u in {r["url"], r["final_url"]} - {""}:
            slot_of_url[u] = slot

    rows = []  # (article, slot, is_original_draw)
    for fn, doc in docs.items():
        outlet = fn.split("_")[0]
        for a in doc.get("articles", []):
            if a.get("v2_draw"):
                rows.append((a, slot_of_url.get(a["url"]), a["url"] in drawn))
            elif a.get("v2_locked_try"):
                m = LOCKED_ID.search(a["id"])
                assert m, a["id"]
                week = f"{m.group(1)[:4]}-{m.group(1)[4:]}"
                rows.append((a, (outlet, week, m.group(2)), a["url"] in drawn))

    original_coded = defaultdict(bool)
    for a, slot, original in rows:
        assert slot is not None, a["id"]
        if original:
            original_coded[slot] = True

    out = {}
    for a, slot, original in rows:
        if original:
            expected = "neutral_random"
        elif original_coded[slot]:
            expected = "replacement_after_locked"
        else:
            expected = "neutral_random"
        out[a["id"]] = (a.get("sample_frame"), expected)
    return out


def test_v2_replacement_picks_carry_the_replacement_frame():
    frames = v2_slot_frames()
    assert len(frames) == 88  # 48 v2 draw-slot pages + 40 locked News24 tries
    bad = {aid: v for aid, v in frames.items() if v[0] != v[1]}
    assert not bad, f"v2 article frame does not match the draw/replacement rule: {bad}"


def test_v2_controls_and_findings_match_their_article_frame():
    frames = v2_slot_frames()
    bad = []
    for doc in _docs().values():
        for key in ("balanced_controls", "findings"):
            for row in doc.get(key, []):
                aid = row.get("article_id")
                if aid in frames and row.get("sample_frame") != frames[aid][0]:
                    bad.append((key, row.get("id") or aid, row.get("sample_frame"), frames[aid][0]))
    assert not bad, bad


def test_news24_v2_has_one_neutral_random_page_per_slot():
    doc = _json(DATA / "news24_pilot_findings.json")
    v2 = [a for a in doc["articles"] if a.get("v2_draw") or a.get("v2_locked_try")]
    frames = [a["sample_frame"] for a in v2]
    assert frames.count("neutral_random") == 8  # 8 slots: 1 free drawn + 7 locked drawn
    assert frames.count("replacement_after_locked") == 40  # 33 locked tries + 7 free replacement picks


def test_public_v2_draw_matches_its_committed_pin():
    rule = _json(SAMPLING / "neutral_random_v2.json")
    got = hashlib.sha256((SAMPLING / "neutral_random_draw_v2.csv").read_bytes()).hexdigest()
    assert got == rule["draw_sha256"], "neutral_random_draw_v2.csv differs from the pin in neutral_random_v2.json"


def _finding(fid: str) -> dict:
    for fn in sorted(DATA.glob("*findings*.json")):
        doc = _json(fn)
        if isinstance(doc, dict):
            for f in doc.get("findings", []):
                if f.get("id") == fid:
                    return f
    raise AssertionError(f"{fid} not found")


def test_pdt04_target_inferred_is_true():
    f = _finding("F-N24-V2X-PDT-04")
    assert f.get("target_inferred") is True
    assert (f.get("target_context_quote") or "").strip(), "PDT-04 needs its target_context_quote"


def test_quote_attribution_kept_on_the_basson_free_portion_findings():
    for fid in ("F-N24-V2L-01", "F-N24-V2L-02", "F-N24-V2L-03"):
        f = _finding(fid)
        assert "quote_attribution" in f, f"{fid}: quote_attribution removed"
        assert f["quote_attribution"] in ("writer", "outlet"), fid
        assert (f.get("quote_attribution_basis") or "").strip(), f"{fid}: quote_attribution_basis missing"
    assert _finding("F-N24-V2L-01")["quote_attribution"] == "writer"
