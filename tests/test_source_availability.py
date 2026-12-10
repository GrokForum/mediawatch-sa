"""CHG-MW-027: Basson X findings carry a 'no longer available' note; fact labels stay put.

Run: python -m pytest -q
"""
import csv
import hashlib
import html
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402

DATA = ROOT / "data"

# id -> (fact_label, url). Frozen: this change adds a note and must not move a label or a link.
EXPECTED = {
    "F-N24-AB-X-01": ("Proven", "https://x.com/AdriaanBasson/status/2103019855037468774"),
    "F-N24-AB-X-02": ("Alleged", "https://x.com/AdriaanBasson/status/2103019855037468774"),
    "F-N24-AB-X-03": ("Established", "https://x.com/AdriaanBasson/status/2103019855037468774"),
    "F-N24-AB-X-04": ("Proven", "https://x.com/AdriaanBasson/status/2104448504244654098"),
    "F-N24-AB-X-05": ("Proven", "https://x.com/AdriaanBasson/status/2104448504244654098"),
    "F-N24-AB-X-06": ("Established", "https://x.com/AdriaanBasson/status/2097230671034945922"),
    "F-N24-AB-X-07": ("Proven", "https://x.com/AdriaanBasson/status/2068487600944345149"),
    "F-N24-AB-X-08": ("Proven", "https://x.com/AdriaanBasson/status/2068487600944345149"),
    "F-N24-AB-X-09": ("Proven", "https://x.com/AdriaanBasson/status/2059346885954138284"),
    "F-N24-AB-X-10": ("Proven", "https://x.com/AdriaanBasson/status/2074032901520265325"),
    "F-N24-AB-X-11": ("Proven", "https://x.com/AdriaanBasson/status/2093221028050739275"),
    "F-N24-AB-X-12": ("Proven", "https://x.com/AdriaanBasson/status/2070944913068282244"),
    "F-N24-AB-X-13": ("Proven", "https://x.com/AdriaanBasson/status/2066069632398524420"),
    "F-N24-CTR-AB-X-01": ("Not established", "https://x.com/AdriaanBasson/status/2093221028050739275"),
    "F-N24-NEUT-AB-X-01": ("Established", "https://x.com/AdriaanBasson/status/2059884023493558530"),
    "F-N24-FAV-AB-X-CALLAND": ("Proven", "https://x.com/AdriaanBasson/status/2059348180932714926"),
    "F-2026-11-04-AB-01": ("Proven", "https://x.com/AdriaanBasson/status/2117849021675139317"),
    "F-2026-11-04-AB-02": ("Established", "https://x.com/AdriaanBasson/status/2117849021675139317"),
    "F-2026-11-04-AB-RT-01": ("Proven", "https://x.com/AdriaanBasson/status/2117904674011701623"),
    "F-2026-11-04-AB-RT-02": ("Proven", "https://x.com/AdriaanBasson/status/2117904674011701623"),
    "F-2026-11-04-AB-03": ("Proven", "https://x.com/AdriaanBasson/status/2118018275506532498"),
}
REPOSTS = {
    "2117904674011701623": ("Pieter du Toit", "https://x.com/PieterDuToit/status/2117876437977841977"),
    "2070944913068282244": ("News24", "https://x.com/News24/status/2070931064554459534"),
    "2068487600944345149": ("Max du Preez", "https://x.com/MaxduPreez/status/2068231997252628841"),
}


def _load(fn):
    return json.loads((DATA / fn).read_text(encoding="utf-8"))


def _docs():
    return {fn: _load(fn) for fn in ("news24_pilot_findings.json", "pilot_findings.json")}


def _vis(h):
    h = re.sub(r"(?s)<(script|style).*?</\1>", "", h)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)))


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    out = tmp_path_factory.mktemp("avail") / "_site"
    build_site.build(out)
    return out


def test_every_basson_x_finding_has_the_fields_and_labels_are_unchanged():
    seen = {}
    for doc in _docs().values():
        for f in doc["findings"]:
            if f.get("person_id") == "adriaan_basson" and f.get("public_post_id"):
                seen[f["id"]] = f
    assert set(seen) == set(EXPECTED)
    for fid, f in seen.items():
        label, url = EXPECTED[fid]
        assert f["fact_label"] == label, fid
        assert f["url"] == url, fid
        assert f["source_availability"] == "unavailable", fid
        assert f["source_availability_checked_on"] == "2026-12-09", fid
        assert f["source_record_on"] == "2026-11-05", fid


def test_no_other_finding_sets_the_field():
    for fn in build_site.FINDINGS_FILES.values():
        for f in _load(fn)["findings"]:
            if f["id"] not in EXPECTED:
                assert not f.get("source_availability"), f["id"]


def test_csv_mirror_matches_json_for_news24():
    rows = {r["id"]: r for r in csv.DictReader((DATA / "news24_pilot_findings.csv").open(encoding="utf-8", newline=""))}
    for fid, (label, _) in EXPECTED.items():
        if fid in rows:
            assert rows[fid]["source_availability"] == "unavailable", fid
            assert rows[fid]["fact_label"] == label, fid
            assert rows[fid]["source_availability_checked_on"] == "2026-12-09", fid
            assert rows[fid]["source_record_on"] == "2026-11-05", fid
    assert sum(1 for r in rows.values() if r.get("source_availability")) == 16


def test_finding_pages_show_the_note_and_keep_quote_link_and_label(site):
    doc = _load("news24_pilot_findings.json")
    posts = {p["id"]: p for p in doc["public_posts"]}
    checked = 0
    for f in doc["findings"]:
        if f["id"] not in EXPECTED:
            continue
        path = site / "f" / build_site.slug(f["id"]) / "index.html"
        if not path.exists():  # an excluded (paywalled) finding has no page
            continue
        raw = path.read_text(encoding="utf-8")
        v = _vis(raw)
        assert "Source no longer on X." in v, f["id"]
        assert ACCOUNT_STATUS_SENTENCE in v, f["id"]
        assert "5 Nov 2026" in v, f["id"]
        posted = (build_site.date_of(posts[f["public_post_id"]], "posted_at_sast", "posted_at")
                  or build_site.date_of(f, "published_at_sast", "published_at"))
        assert posted, f["id"]
        assert f"(posted {posted} SAST)" in v, f["id"]
        assert f'href="{f["url"]}"' in raw, f["id"]
        assert f["quote"] in v, f["id"]  # full quote, exact; pinned by hash below
        assert f["fact_label"] in v, f["id"]
        checked += 1
    assert checked == 16


def test_note_wording_for_an_own_post_and_a_repost(site):
    own = _vis((site / "f" / "F-N24-AB-X-01" / "index.html").read_text(encoding="utf-8"))
    assert ("Source no longer on X. " + ACCOUNT_STATUS_SENTENCE + " "
            "This quote is kept from MediaWatch SA\u2019s record of the post, read through the X API / public search on 5 Nov 2026 "
            "(posted 2026-09-24 09:13 SAST).") in own
    rep = _vis((site / "f" / "F-N24-AB-X-12" / "index.html").read_text(encoding="utf-8"))
    assert "The repost is kept from MediaWatch SA\u2019s record of 5 Nov 2026 (posted 2026-06-27 20:58 SAST)." in rep
    assert "The original post by News24 was still available on 9 Dec 2026:" in rep
    assert "https://x.com/News24/status/2070931064554459534" in rep


def test_repost_originals_are_recorded_with_url_and_fetch_date():
    posts = {}
    for doc in _docs().values():
        for p in doc["public_posts"]:
            posts[p["id"]] = p
    for pid, (author, url) in REPOSTS.items():
        p = posts[pid]
        assert p["original_post_url"] == url
        assert p["original_post_author"] == author
        assert p["original_post_read_on"] == "2026-12-09"
        assert "t.co/" not in p["original_post_text"]
        # the stored repost text is the original's opening, cut off by the platform
        stored = re.sub(r"^RT @\w+:\s*", "", p["text"]).rstrip("\u2026").strip()
        assert p["original_post_text"].startswith(stored[:-1]), pid
        assert len(p["original_post_text"]) >= len(stored), pid


def test_cut_off_reposts_are_completed_on_the_post_page(site):
    page = _vis((site / "x" / "2070944913068282244" / "index.html").read_text(encoding="utf-8"))
    assert "Original post By News24, read on 9 Dec 2026:" in page
    assert "lobbying by Tony Leon and the AfriMAGA mob." in page
    # the recorded finding quote is not rewritten
    doc = _load("news24_pilot_findings.json")
    q = next(f["quote"] for f in doc["findings"] if f["id"] == "F-N24-AB-X-12")
    assert q.endswith("AfriMAGA\u2026")


def test_item_page_for_unaffected_post_has_no_note(site):
    doc = _load("news24_pilot_findings.json")
    other = next(p for p in doc["public_posts"] if p.get("person_id") != "adriaan_basson")
    path = site / "x" / other["id"] / "index.html"
    if path.exists():
        assert "Source status" not in path.read_text(encoding="utf-8")
    # an article finding page never carries the note
    f = next(f for f in doc["findings"] if f.get("article_id"))
    p = site / "f" / build_site.slug(f["id"]) / "index.html"
    if p.exists():
        assert "Source status" not in p.read_text(encoding="utf-8")


def test_person_record_and_page_note():
    rows = {r["id"]: r for r in build_site.read_csv("people.csv")}
    b = rows["adriaan_basson"]
    assert b["x_availability"] == "unavailable"
    assert b["x_availability_checked_on"] == "2026-12-09"
    assert b["x_availability_reason"] == "Not established"
    assert b["x_handle"] == "AdriaanBasson" and b["x_handle_checked_on"] == "2026-11-05"
    assert [k for k, r in rows.items() if r["x_availability"]] == ["adriaan_basson"]


def test_person_page_shows_note_and_still_links_the_handle(site):
    raw = (site / "w" / "adriaan_basson" / "index.html").read_text(encoding="utf-8")
    v = _vis(raw)
    assert ACCOUNT_STATUS_SENTENCE in v
    assert 'href="https://x.com/AdriaanBasson"' in raw
    other = (site / "w" / "pieter_du_toit" / "index.html")
    if other.exists():
        assert "No longer available on X" not in other.read_text(encoding="utf-8")


ACCOUNT_STATUS_SENTENCE = ("The account @AdriaanBasson is no longer on X as of 9 Dec 2026. X shows it as not existing rather than suspended, which points to the account holder closing it (Established). Why it was closed is Not established.")

# The approved status sentence contrasts X's "does not exist" page with a suspension.
# Only that exact contrast phrase is exempt from the motive-word scan.
ALLOWED_CONTRAST = "rather than suspended"


QUOTE_SHA256_AT_BASE = {
    # sha256 of the exact quote text of each Basson X finding at base 02d99660 (origin/main).
    "F-2026-11-04-AB-01": "4e4f134c54aff5220d1c40cb747178299ebb476f47bb117b784cc14ca317607e",
    "F-2026-11-04-AB-02": "16b10580d04ad2ccd291d5f1b5639605fb259c46f4f82fd46634dc00f69fc703",
    "F-2026-11-04-AB-03": "5f6c266f4031aa9729cbf44403a9525a66f3a623d11233d10f0e7951a46726b0",
    "F-2026-11-04-AB-RT-01": "46712b740371b05b66e0cf82dabb89d820f190622c21eafc4f4a018d9a373f43",
    "F-2026-11-04-AB-RT-02": "46712b740371b05b66e0cf82dabb89d820f190622c21eafc4f4a018d9a373f43",
    "F-N24-AB-X-01": "9ec0b6cfd28656dfc18a4c24f2b7d6798945843598462908b19f1c17605d8a46",
    "F-N24-AB-X-02": "8f16f04eb6b3c6788ff47060fd8bb2a90c302c49eb9fe7a76a667297c1d09021",
    "F-N24-AB-X-03": "9ec0b6cfd28656dfc18a4c24f2b7d6798945843598462908b19f1c17605d8a46",
    "F-N24-AB-X-04": "190279c7bc51060679f234b617072daf4e05e07bb4ed45668fba94419da34310",
    "F-N24-AB-X-05": "0775ed243b3072a714015d32e3d7c3d1c153476869ec2ae894645db5c1e1cf62",
    "F-N24-AB-X-06": "f5b4316ff930d99e0655cabd9d1adfd7592f478c0535f4ed65720bdd3c1fa642",
    "F-N24-AB-X-07": "8488c4b2156cd0a3c9095c3e2dcabcba395f11bf197aaaa6105dac574c0289c6",
    "F-N24-AB-X-08": "8488c4b2156cd0a3c9095c3e2dcabcba395f11bf197aaaa6105dac574c0289c6",
    "F-N24-AB-X-09": "e0236fd5d211e634788f5e747f45924ae471355150d7f2edbfa45b84df45baf3",
    "F-N24-AB-X-10": "af3fbbcd50d80486094b25de81a4c761d8c6c1ab079874e658a8edbcb03f43c8",
    "F-N24-AB-X-11": "f5bcdbc6a003674296fb987129386c534f2af124356725781d98a1f0bfb6cb93",
    "F-N24-AB-X-12": "01dfd6fd7d63bfeb403a63685573917b0b786ddfd75234fcc2a262bf93b3144f",
    "F-N24-AB-X-13": "3989275e646b3b7d97ba360a984746c70ef872bdc2d18d871c341ab433409d28",
    "F-N24-CTR-AB-X-01": "2b2c54ec5300542c9da3706ee5f3ecb88d8f731da7c5ddf82104c6784314a975",
    "F-N24-FAV-AB-X-CALLAND": "30150456d94d1fa2893404674d8e504ad2b68db4e8d719ab4627ea0121b12cde",
    "F-N24-NEUT-AB-X-01": "98592e70a00702083c3c7ecb223bdb8158a60a15c6c13bc35c6093d722ce6b53",
}


def test_all_21_basson_quotes_are_byte_identical_to_base():
    seen = {}
    for doc in _docs().values():
        for f in doc["findings"]:
            if f.get("person_id") == "adriaan_basson" and f.get("public_post_id"):
                seen[f["id"]] = f["quote"]
    assert set(seen) == set(QUOTE_SHA256_AT_BASE) == set(EXPECTED)
    for fid, q in seen.items():
        assert hashlib.sha256(q.encode("utf-8")).hexdigest() == QUOTE_SHA256_AT_BASE[fid], fid
    rows = {r["id"]: r for r in csv.DictReader((DATA / "news24_pilot_findings.csv").open(encoding="utf-8", newline=""))}
    n = 0
    for fid, want in QUOTE_SHA256_AT_BASE.items():
        if fid in rows:
            assert hashlib.sha256(rows[fid]["quote"].encode("utf-8")).hexdigest() == want, fid
            n += 1
    assert n == 16


def _changed_pages(site):
    """Every built page this change touches: 16 finding pages, 11 X post pages, the person page."""
    fids, pids = set(), set()
    for doc in _docs().values():
        for f in doc["findings"]:
            if f.get("person_id") == "adriaan_basson" and f.get("public_post_id"):
                fids.add(f["id"])
                pids.add(f["public_post_id"])
    pages = [site / "f" / build_site.slug(i) / "index.html" for i in sorted(fids)]
    pages = [p for p in pages if p.exists()]
    posts = [site / "x" / i / "index.html" for i in sorted(pids)]
    posts = [p for p in posts if p.exists()]
    person = [site / "w" / "adriaan_basson" / "index.html"]
    return pages, posts, person


# Motive and cause wording. Checked only inside the generated "availability-note" elements, because
# the quoted posts themselves contain words such as "because" and "suspension".
MOTIVE_TERMS = (
    "deleted", "deletes", "deletion", "deactivated", "deactivation", "deactivate",
    "suspended", "suspension", "banned", "ban", "ran", "fled", "flee", "hid", "hiding",
    "scrubbed", "purge", "after the", "because", "due to", "in response", "following",
    "motive", "reason was", "reason is", "caused", "silenced", "as a result", "backlash",
    "to avoid", "quietly", "shutdown", "shut down", "locked", "withdrew",
)


def _note_texts(raw):
    notes = re.findall(r'class="[^"]*availability-note">(.*?)</(?:dd|span)>', raw, flags=re.S)
    return [_vis(n).strip() for n in notes]


def test_no_motive_wording_in_any_changed_note(site):
    pages, posts, person = _changed_pages(site)
    assert (len(pages), len(posts), len(person)) == (16, 11, 1)
    for p in pages + posts + person:
        notes = _note_texts(p.read_text(encoding="utf-8"))
        assert notes, p
        for n in notes:
            low = n.lower().replace(ALLOWED_CONTRAST, " ")
            for term in MOTIVE_TERMS:
                assert not re.search(r"\b" + re.escape(term) + r"\b", low), (p, term, n)


def test_person_note_reason_is_exactly_the_fact_label(site):
    notes = _note_texts((site / "w" / "adriaan_basson" / "index.html").read_text(encoding="utf-8"))
    assert notes == [ACCOUNT_STATUS_SENTENCE + " "
                     "Findings that cite its posts keep the quotes recorded earlier."]


def test_motive_check_catches_after_the_suspension():
    tampered = (ACCOUNT_STATUS_SENTENCE + " after the suspension. "
                "Findings that cite its posts keep the quotes recorded earlier.").lower()
    hits = [t for t in MOTIVE_TERMS if re.search(r"\b" + re.escape(t) + r"\b", tampered)]
    assert "after the" in hits and "suspension" in hits


def test_item_page_renders_every_distinct_note():
    base = {"id": "a", "source_availability": "unavailable", "source_availability_checked_on": "2026-12-09",
            "source_record_on": "2026-11-05"}
    other = dict(base, id="b", source_record_on="2026-11-06")
    it = {"kind": "post", "post": {"platform": "x", "posted_at_sast": "2026-01-01T00:00:00+02:00"},
          "person_id": "adriaan_basson", "date": "2026-01-01 00:00"}
    people = {"adriaan_basson": {"x_handle": "AdriaanBasson"}}
    notes = list(dict.fromkeys(build_site.availability_note_html(f, it, people) for f in (base, dict(base, id="c"), other)))
    assert len(notes) == 2


def test_post_time_prefers_record_created_at_in_sast(site):
    assert build_site.utc_to_sast_minute("2026-05-28T06:26:36.000Z") == "2026-05-28 08:26"
    assert build_site.utc_to_sast_minute("") == ""
    assert build_site.post_time_sast({"created_at": "2026-05-28T06:26:36.000Z"},
                                     {"published_at_sast": "2026-05-28T08:26:36+02:00"}) == "2026-05-28 08:26"
    # the record wins over the finding when they differ
    assert build_site.post_time_sast({"created_at": "2026-05-28T06:26:36.000Z"},
                                     {"published_at_sast": "2026-05-29T00:00:00+02:00"}) == "2026-05-28 08:26"
    assert build_site.post_time_sast({}, {"published_at_sast": "2026-05-28T08:26:36+02:00"}) == "2026-05-28 08:26"
    with pytest.raises(build_site.BuildError):
        build_site.utc_to_sast_minute("2026-05-28T06:26:36")  # no zone
    for bad in ("not a date", "2026-13-45T99:00:00Z", "yesterday"):
        with pytest.raises(build_site.BuildError):
            build_site.utc_to_sast_minute(bad)  # malformed: visible failure, no silent fallback
    with pytest.raises(build_site.BuildError):
        build_site.post_time_sast({"created_at": "garbage"}, {"published_at_sast": "2026-05-28T08:26:36+02:00"})
    page = _vis((site / "x" / "2059884023493558530" / "index.html").read_text(encoding="utf-8"))
    assert "Date (SAST) 2026-05-28 08:26" in page
    assert "(posted 2026-05-28 08:26 SAST)" in page


def test_unknown_values_fail_closed():
    f = {"id": "F-T", "source_availability": "gone", "source_availability_checked_on": "2026-12-09",
         "source_record_on": "2026-11-05"}
    it = {"kind": "post", "post": {"platform": "x"}, "person_id": "adriaan_basson", "date": "2026-01-01 00:00"}
    people = {"adriaan_basson": {"x_handle": "AdriaanBasson"}}
    with pytest.raises(build_site.BuildError):
        build_site.availability_note_html(f, it, people)
    f["source_availability"] = "unavailable"
    f["source_availability_checked_on"] = "9 Dec 2026"
    with pytest.raises(build_site.BuildError):
        build_site.availability_note_html(f, it, people)
    f["source_availability_checked_on"] = "2026-12-09"
    with pytest.raises(build_site.BuildError):
        build_site.availability_note_html(f, it, {})  # no handle: refuse rather than guess
    assert build_site.availability_note_html({"id": "F-N"}, it, people) == ""
    with pytest.raises(build_site.BuildError):
        build_site.x_availability_html({"id": "p", "x_availability": "unavailable",
                                        "x_availability_checked_on": "2026-12-09",
                                        "x_availability_reason": "Because"})
    with pytest.raises(build_site.BuildError):
        build_site.x_availability_html({"id": "p", "x_availability": "gone", "x_availability_reason": "Not established"})
    assert build_site.x_availability_html({"id": "p"}) == ""


def test_schema_declares_the_new_fields():
    s = json.loads((DATA / "schema.json").read_text(encoding="utf-8"))["properties"]
    for k in ("source_availability", "source_availability_checked_on", "source_record_on"):
        assert k in s["findings"]["items"]["properties"]
    for k in ("original_post_url", "original_post_author", "original_post_text", "original_post_read_on"):
        assert k in s["public_posts"]["items"]["properties"]
    for k in ("x_availability", "x_availability_checked_on", "x_availability_reason"):
        assert k in s["people"]["items"]["properties"]


def test_built_item_page_shows_each_distinct_note(site, tmp_path_factory, monkeypatch):
    """Two findings on one post with different record dates give two notes on the post page."""
    import shutil
    data_copy = tmp_path_factory.mktemp("data") / "data"
    shutil.copytree(DATA, data_copy)
    path = data_copy / "news24_pilot_findings.json"
    doc = json.loads(path.read_text(encoding="utf-8"))
    for f in doc["findings"]:
        if f["id"] == "F-N24-AB-X-02":
            f["source_record_on"] = "2026-11-06"
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    monkeypatch.setattr(build_site, "DATA", data_copy)
    out = tmp_path_factory.mktemp("multi") / "_site"
    build_site.build(out)
    raw = (out / "x" / "2103019855037468774" / "index.html").read_text(encoding="utf-8")
    notes = _note_texts(raw)
    assert len(notes) == 2, notes
    assert any("record of the post, read through the X API / public search on 5 Nov 2026" in n for n in notes)
    assert any("record of the post, read through the X API / public search on 6 Nov 2026" in n for n in notes)
    # the unmodified data still shows one note on that post page
    assert len(_note_texts((site / "x" / "2103019855037468774" / "index.html").read_text(encoding="utf-8"))) == 1


def test_approved_status_sentence_is_used_in_generator_constant():
    assert build_site.ACCOUNT_STATUS_TEXT.format(checked="9 Dec 2026", reason="Not established") == \
        ACCOUNT_STATUS_SENTENCE[len("The account @AdriaanBasson "):]


def test_status_sources_are_named_in_rfc_not_as_an_image():
    rfc = (ROOT / "changes" / "RFC-CHG-MW-027.md").read_text(encoding="utf-8")
    assert "https://x.com/ErnstRoets/status/2130624601445081330" in rfc
    assert "X API" in rfc
