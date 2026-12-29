"""Tests for the Wave 2 shared groundwork (CHG-MW-035).

Covers the builder-generated /sitemap.xml and /llms.txt, the RFC-WD-006 minimum manifest
keys, the reviewed exempt_optional geography note, and the indexing and privacy guardrails.

Run: python -m pytest -q
"""
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
import sys  # noqa: E402

sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402

SITE_URL = "https://mediawatch.grokforum.site"
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
NOINDEX = '<meta name="robots" content="noindex, nofollow">'
DRAFT_BANNER = '<p class="draft"><strong>Draft preview (DEV).</strong>'
STATUS_LINE = "Status: DRAFT (not indexed; robots.txt Disallow: /; noindex, nofollow)"
LICENCE_LINE = "Software: AGPL-3.0. Data and text: CC BY-SA 4.0."
CONTACT = "privacy@grokforum.site"
EMAIL_RE = re.compile(r"[A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,}", re.I)
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    out = tmp_path_factory.mktemp("wave2") / "_site"
    stats = build_site.build(out)
    return out, stats


def url_path(rel):
    rel = Path(rel).as_posix()
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel


# ------------------------------------------------------------------ sitemap.xml
def test_sitemap_exists_and_is_sitemap_09(site):
    out, _ = site
    path = out / "sitemap.xml"
    assert path.is_file()
    raw = path.read_text(encoding="utf-8")
    assert raw.startswith('<?xml version="1.0" encoding="UTF-8"?>\n')
    root = ET.fromstring(raw)
    assert root.tag == "{http://www.sitemaps.org/schemas/sitemap/0.9}urlset"


def test_sitemap_lists_every_public_html_page_with_loc_and_iso_lastmod(site):
    out, stats = site
    root = ET.parse(out / "sitemap.xml").getroot()
    urls = root.findall("sm:url", NS)
    locs = []
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    for u in urls:
        loc = u.find("sm:loc", NS)
        lastmod = u.find("sm:lastmod", NS)
        assert loc is not None and lastmod is not None
        assert loc.text.startswith(SITE_URL + "/")
        assert ISO_DATE.match(lastmod.text), lastmod.text
        assert lastmod.text == manifest["data_date"]
        locs.append(loc.text)
    html_pages = sorted(p.relative_to(out).as_posix() for p in out.rglob("*.html"))
    expected = [SITE_URL + url_path(rel) for rel in html_pages if Path(rel).name != "404.html"]
    assert sorted(locs) == sorted(expected)
    assert len(locs) == len(set(locs)) == len(html_pages) == stats["pages"]
    assert locs[0] == SITE_URL + "/"
    for section in ("/method/", "/privacy/", "/coverage/", "/corrections/"):
        assert SITE_URL + section in locs


def test_sitemap_excludes_404_changes_and_raw_data(site, tmp_path):
    out, _ = site
    text = (out / "sitemap.xml").read_text(encoding="utf-8")
    assert "404" not in text
    assert "/changes/" not in text
    assert "/data/" not in text
    assert ".json" not in text and ".csv" not in text
    # Exclusion rules hold even if such files are present in the output folder.
    fake = tmp_path / "fake_site"
    for rel in ("index.html", "method/index.html", "404.html", "changes/RFC-X.html",
                "data/page.html", "changes/RFC-X.md", "data/findings.json"):
        (fake / rel).parent.mkdir(parents=True, exist_ok=True)
        (fake / rel).write_text("x", encoding="utf-8")
    xml = build_site.sitemap_xml(fake, "2026-12-10")
    locs = re.findall(r"<loc>(.*?)</loc>", xml)
    assert locs == [SITE_URL + "/", SITE_URL + "/method/"]


def test_sitemap_is_deterministic(site, tmp_path):
    out, _ = site
    again = tmp_path / "_site2"
    build_site.build(again)
    assert (again / "sitemap.xml").read_bytes() == (out / "sitemap.xml").read_bytes()
    assert (again / "llms.txt").read_bytes() == (out / "llms.txt").read_bytes()


def test_sitemap_rejects_non_iso_lastmod(site):
    out, _ = site
    with pytest.raises(build_site.BuildError):
        build_site.sitemap_xml(out, "10 Dec 2026")


# ------------------------------------------------------------------ llms.txt
def test_llms_exists_with_title_and_draft_status(site):
    out, _ = site
    path = out / "llms.txt"
    assert path.is_file()
    text = path.read_text(encoding="utf-8")
    assert text.splitlines()[0] == "# MediaWatch SA"
    assert STATUS_LINE in text
    assert text.endswith("\n")


def test_llms_licence_and_sole_contact(site):
    out, _ = site
    text = (out / "llms.txt").read_text(encoding="utf-8")
    assert LICENCE_LINE in text
    assert "COMMERCIAL.md" in text
    assert "third-party source material remains under its own terms" in text
    assert f"Contact: {CONTACT}" in text
    assert set(a.lower() for a in EMAIL_RE.findall(text)) == {CONTACT}


@pytest.mark.parametrize("link", [
    "/method/", "/privacy/", "/sitemap.xml", "/manifest.json",
    "https://watch.grokforum.site/data/index.json",
])
def test_llms_links_key_pages_and_data(site, link):
    out, _ = site
    text = (out / "llms.txt").read_text(encoding="utf-8")
    target = link if link.startswith("http") else SITE_URL + link
    assert target in text, link


def test_llms_never_claims_indexed(site):
    out, _ = site
    text = (out / "llms.txt").read_text(encoding="utf-8").lower()
    assert "not indexed" in text
    stripped = text.replace("not indexed", "").replace("disallow: /", "")
    for claim in ("is indexed", "index, follow", "index,follow", "allow: /"):
        assert claim not in stripped, claim
    assert "draft" in text


def test_llms_data_date_matches_manifest(site):
    out, _ = site
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    text = (out / "llms.txt").read_text(encoding="utf-8")
    assert f"Data as of: {manifest['data_as_of']}" in text


# ------------------------------------------------------------------ manifest.json
def test_manifest_has_rfc_wd_006_minimum_keys(site):
    out, _ = site
    doc = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    for key in ("site_id", "data_as_of", "cadence_days", "indexable", "methodology_url"):
        assert key in doc, key
    assert doc["site_id"] == "mediawatch"
    assert ISO_DATE.match(doc["data_as_of"])
    assert doc["data_as_of"] == doc["data_date"]
    assert doc["indexable"] is False
    assert doc["methodology_url"] == SITE_URL + "/method/"
    # No agreed refresh cadence: null, never an invented number.
    assert doc["cadence_days"] is None or (isinstance(doc["cadence_days"], int) and doc["cadence_days"] > 0)
    if doc["cadence_days"] is None:
        assert doc["data_cadence"] == "unset"


def test_manifest_keeps_existing_keys(site):
    out, _ = site
    doc = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    for key in ("schema", "kind", "build", "built_at_sast", "data_date", "data_refreshed_sast",
                "data_cadence", "data_window", "counts", "inputs"):
        assert key in doc, key
    assert doc["schema"] == "mediawatch.manifest/v1"


def test_manifest_records_exempt_optional_geo(site):
    out, _ = site
    doc = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert doc["geo_key_status"] == "exempt_optional"
    assert "optional" in doc["geo_key_note"] and "RFC-WD-004" in doc["geo_key_note"]
    assert not (ROOT / "geo-ref.lock.json").exists()
    assert not list(out.rglob("geo-ref.lock.json"))


def test_manifest_points_to_sitemap_and_llms(site):
    out, _ = site
    doc = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert doc["sitemap_url"] == SITE_URL + "/sitemap.xml"
    assert doc["llms_url"] == SITE_URL + "/llms.txt"


# ------------------------------------------------------------------ guardrails
def test_robots_txt_disallow_all(site):
    out, _ = site
    assert (out / "robots.txt").read_text(encoding="utf-8") == "User-agent: *\nDisallow: /\n"
    assert (ROOT / "robots.txt").read_text(encoding="utf-8") == "User-agent: *\nDisallow: /\n"
    # The sitemap is not advertised from robots.txt while indexing is off.
    assert "sitemap" not in (out / "robots.txt").read_text(encoding="utf-8").lower()


def test_every_html_page_noindex_and_draft_banner(site):
    out, _ = site
    html_pages = list(out.rglob("*.html"))
    assert html_pages
    for p in html_pages:
        h = p.read_text(encoding="utf-8")
        assert NOINDEX in h, p
        assert DRAFT_BANNER in h, p


def test_changes_folder_preserved():
    assert (ROOT / "changes").is_dir()
    assert list((ROOT / "changes").glob("RFC-CHG-MW-*.md"))
    tracked = __import__("subprocess").run(
        ["git", "-C", str(ROOT), "ls-files", "changes/"], capture_output=True, text=True, check=True
    ).stdout.split()
    assert tracked


def test_sole_contact_email_everywhere_in_new_files(site):
    out, _ = site
    for name in ("sitemap.xml", "llms.txt", "manifest.json"):
        found = {a.lower() for a in EMAIL_RE.findall((out / name).read_text(encoding="utf-8"))}
        assert found <= {CONTACT}, (name, found)
    blob = "\n".join(p.read_text(encoding="utf-8", errors="replace")
                     for p in out.rglob("*") if p.is_file())
    assert {a.lower() for a in EMAIL_RE.findall(blob)} <= {CONTACT}


def test_new_root_files_carry_no_private_paths(site):
    out, _ = site
    bad = re.compile(r"seed/|fetched_articles|/workspace|/home/|owner-supplied", re.I)
    for name in ("sitemap.xml", "llms.txt", "manifest.json"):
        assert not bad.search((out / name).read_text(encoding="utf-8")), name


def test_pages_workflow_allows_sitemap_and_llms():
    raw = (ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
    assert "! -path '_site/sitemap.xml'" in raw
    assert "! -path '_site/llms.txt'" in raw
    assert "! -name '*.xml'" not in raw and "! -name '*.txt'" not in raw


def test_sitemap_xml_escapes_special_characters(tmp_path):
    """sitemap_xml escapes XML-special characters in URL paths (CHG-MW-037)."""
    import xml.etree.ElementTree as ET
    sys.path.insert(0, str(ROOT / "scripts"))
    import build_site

    (tmp_path / "index.html").write_text("<html></html>", encoding="utf-8")
    special = tmp_path / "p" / "a&b'c" / "index.html"
    special.parent.mkdir(parents=True)
    special.write_text("<html></html>", encoding="utf-8")

    xml_text = build_site.sitemap_xml(tmp_path, "2026-12-29")
    assert "&amp;" in xml_text
    root = ET.fromstring(xml_text)
    locs = [el.text for el in root.findall(f".//{{{build_site.SITEMAP_NS}}}loc")]
    assert f"{build_site.SITE_URL}/p/a&b'c/" in locs
