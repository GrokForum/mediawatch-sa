"""CHG-MW-030 r2: owner rule of 10 Dec 2026. Locked pieces are coded from the free portion a non-subscriber sees."""
import csv
import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402

FILES = sorted(build_site.FINDINGS_FILES.values())


def _docs():
    return {fn: json.loads((DATA / fn).read_text(encoding="utf-8")) for fn in FILES}


def _excluded_ids():
    return {r["finding_id"] for r in csv.DictReader(open(DATA / "paywall_exclusions.csv", encoding="utf-8"))}


def _visible(p):
    return " ".join([p["headline"], p["standfirst"], *p["captions"], *p["free_paragraphs"]])


def test_every_counted_finding_has_visible_scope():
    ex = _excluded_ids()
    n_full = n_free = 0
    for fn, doc in _docs().items():
        for f in doc["findings"]:
            if f["id"] in ex:
                assert "visible_scope" not in f, f["id"]  # old-rule rows are left as they were
                continue
            assert f.get("visible_scope") in ("full_text", "free_portion"), f["id"]
            n_full += f["visible_scope"] == "full_text"
            n_free += f["visible_scope"] == "free_portion"
    assert n_free == 3 and n_full > 100


def test_no_exclusion_row_was_removed():
    assert len(_excluded_ids()) == 20


def test_free_portion_findings_follow_the_rule():
    seen = 0
    for fn, doc in _docs().items():
        arts = {a["id"]: a for a in doc["articles"]}
        for f in doc["findings"]:
            if f.get("visible_scope") != "free_portion":
                continue
            seen += 1
            a = arts[f["article_id"]]
            assert a["visible_scope"] == "free_portion" and a["access"] == "free_portion"
            assert f["driver"] != "omission"  # the visible portion may omit; the article is not shown to
            assert not f.get("access_limit")
            assert f["quote"] in _visible(a["visible_portion"]), f["id"]  # visible text only
            assert "full article may differ" in f["steelman_for"], f["id"]
            assert "free_portion" in f["evidence_notes"]
            assert f["steelman_against"].strip()
            assert hashlib.sha256(json.dumps(a["visible_portion"], ensure_ascii=False, sort_keys=True).encode()).hexdigest() == a["visible_text_sha256"]
    assert seen == 3


def test_locked_news24_pages_are_all_accounted_for():
    doc = json.loads((DATA / "news24_pilot_findings.json").read_text(encoding="utf-8"))
    locked = [a for a in doc["articles"] if a.get("v2_locked_try")]
    assert len(locked) == 40
    assert sum(1 for a in locked if a["slot_role"] == "original_draw") == 7  # 8th original draw was free
    purposive = [a for a in doc["articles"] if a["id"].startswith("A-N24-PUR2-")]
    assert len(purposive) == 2
    clean = {c["article_id"] for c in doc["balanced_controls"]}
    found = {f.get("article_id") for f in doc["findings"]}
    for a in locked + purposive:
        assert a["visible_scope"] == "free_portion"
        assert (a["id"] in clean) != (a["id"] in found), a["id"]
    # the 8 free News24 articles keep full_text and carry no paywall-limited marker
    free = [a for a in doc["articles"] if a.get("v2_draw")]
    assert len(free) == 8 and all(a["visible_scope"] == "full_text" for a in free)
    assert not any("paywall-limited" in json.dumps(a).lower() for a in free)


def test_popia_items_carry_neutral_headings_and_no_stored_text():
    doc = json.loads((DATA / "news24_pilot_findings.json").read_text(encoding="utf-8"))
    anon = [a for a in doc["articles"] if a.get("v2_locked_try") and a.get("anonymised")]
    assert len(anon) == 8
    for a in anon:
        assert "visible_portion" not in a
        assert a["headline"].startswith(("A ", "An "))
    assert not any(a.get("child_identifying_slug") for a in anon)


def test_free_portion_pages_say_so(tmp_path):
    out = tmp_path / "_site"
    build_site.build(out)
    for fid in ("F-N24-V2L-01", "F-N24-V2L-02", "F-N24-V2L-03"):
        page = (out / "f" / build_site.slug(fid) / "index.html").read_text(encoding="utf-8")
        assert "Free portion only" in page and "full article may differ" in page
    # a post finding is full_text and carries no free-portion notice
    page = (out / "f" / build_site.slug("F-N24-V2X-PDT-06") / "index.html").read_text(encoding="utf-8")
    assert "Free portion only" not in page
    # the old-rule exclusions stay out of the site
    for fid in _excluded_ids():
        assert not (out / "f" / build_site.slug(fid)).exists()


def test_schema_declares_visible_scope():
    s = json.loads((DATA / "schema.json").read_text(encoding="utf-8"))
    assert s["properties"]["findings"]["items"]["properties"]["visible_scope"]["enum"] == ["full_text", "free_portion"]


def _fp_doc(register_hit=False, access="free_portion", access_note=None):
    art = {"id": "A-X", "url": "https://example.test/locked-piece", "access": access}
    if access_note:
        art["access_note"] = access_note
    doc = {
        "articles": [art],
        "findings": [{"id": "F-X", "article_id": "A-X", "url": art["url"], "visible_scope": "free_portion"}],
    }
    reg = {build_site.norm_url(art["url"])} if register_hit else set()
    return doc, reg


def test_free_portion_finding_is_in_scope_but_still_checked_against_the_register():
    doc, reg = _fp_doc()
    assert build_site.detect_paywalled(doc, reg) == {}  # owner rule: free portion is in scope


def test_free_portion_finding_listed_in_paywall_register_fails_loudly():
    doc, reg = _fp_doc(register_hit=True)
    with pytest.raises(build_site.BuildError, match="paywall_register"):
        build_site.detect_paywalled(doc, reg)


def test_free_portion_finding_with_paywall_note_is_still_detected():
    doc, reg = _fp_doc(access_note="paywalled body")
    assert "F-X" in build_site.detect_paywalled(doc, reg)
