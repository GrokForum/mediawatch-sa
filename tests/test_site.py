"""Tests for the MediaWatch SA static site (RFC-CHG-MW-002).

Run: python -m pytest -q
"""
import csv
import hashlib
import html
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402

ALLOWED = {"Proven", "Established", "Alleged", "Disputed", "Not established"}


@pytest.fixture(scope="session")
def site(tmp_path_factory):
    out = tmp_path_factory.mktemp("site") / "_site"
    stats = build_site.build(out)
    return out, stats


@pytest.fixture(scope="module")
def approved_site(tmp_path_factory):
    out = tmp_path_factory.mktemp("site_approved") / "_site"
    real = build_site.current_flags
    build_site.current_flags = lambda: {name: True for name in build_site.method_flags.FLAGS}
    try:
        stats = build_site.build(out)
    finally:
        build_site.current_flags = real
    return out, stats


def pages(out):
    return sorted(out.rglob("*.html"))


def text_of(path):
    return path.read_text(encoding="utf-8")


def visible_text(h):
    h = re.sub(r"<[^>]+>", " ", h)
    return html.unescape(re.sub(r"\s+", " ", h))


def all_findings():
    out = {}
    for fn in build_site.FINDINGS_FILES.values():
        doc = json.loads((ROOT / "data" / fn).read_text(encoding="utf-8"))
        for f in doc["findings"]:
            out[f["id"]] = f
    return out


# ------------------------------------------------------------------ build
def test_build_succeeds(site):
    out, stats = site
    assert (out / "index.html").exists()
    assert (out / "robots.txt").exists()
    assert (out / "corrections" / "index.html").exists()
    assert (out / "method" / "index.html").exists()
    assert (out / "coverage" / "index.html").exists()
    assert (out / "privacy" / "index.html").exists()
    for pid in build_site.PILOT + build_site.PHASE2 + build_site.WATCH:
        assert (out / "p" / pid / "index.html").exists()
    assert stats["findings_rendered"] > 0
    assert len(list((out / "f").iterdir())) == stats["findings_rendered"]


def test_build_script_cli(tmp_path):
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_site.py"), "--out", str(tmp_path / "o")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert "WARNING" not in r.stderr


# ------------------------------------------------------------------ findings
def test_every_finding_page_has_quote_source_label_steelmen(site):
    out, _ = site
    data = all_findings()
    for d in (out / "f").iterdir():
        h = text_of(d / "index.html")
        fid = re.search(r'data-finding="([^"]+)"', h).group(1)
        f = data[fid]
        q = re.search(r'<blockquote class="quote finding-quote">(.*?)</blockquote>', h, re.S)
        assert q and html.unescape(q.group(1)) == f["quote"], fid
        link = re.search(r'<a class="source-link" href="([^"]+)"', h)
        assert link and html.unescape(link.group(1)) == f["url"], fid
        assert link.group(1).startswith("https://"), fid
        lab = re.search(r'<span class="badge fact-label">([^<]+)</span>', h)
        assert lab and lab.group(1) in ALLOWED, fid
        for cls in ("steelman-for", "steelman-against"):
            m = re.search(rf'<dd class="{cls}">([^<]+)</dd>', h)
            assert m and m.group(1).strip(), (fid, cls)


def test_only_allowed_fact_labels_anywhere(site):
    out, _ = site
    for p in pages(out):
        for lab in re.findall(r'<span class="badge fact-label">([^<]+)</span>', text_of(p)):
            assert lab in ALLOWED


def test_unofficial_drivers_marked_pending(site):
    out, _ = site
    official = build_site.official_drivers()
    data = all_findings()
    for d in (out / "f").iterdir():
        h = text_of(d / "index.html")
        fid = re.search(r'data-finding="([^"]+)"', h).group(1)
        pending = "unofficial driver name" in h
        assert pending == (data[fid]["driver"] not in official), fid


# ------------------------------------------------------------------ hidden secondary meter
LEAN_PATTERNS = re.compile(
    r"left[\s/-]*right|secondary view|lean[_ ](score|meter|rollup)|economic_axis|social_axis|"
    r"actor_axis|n_included|\blean\b", re.IGNORECASE)


def test_no_lean_meter_in_output(site):
    out, _ = site
    for p in out.rglob("*"):
        if p.is_file():
            t = p.read_text(encoding="utf-8")
            m = LEAN_PATTERNS.search(t)
            assert not m, f"{p.relative_to(out)}: {m.group(0)!r}"


def test_generator_does_not_read_lean_files():
    src = (ROOT / "scripts" / "build_site.py").read_text(encoding="utf-8")
    assert "lean_scores" not in src and "actor_axis_map" not in src


# ------------------------------------------------------------------ noindex
def test_noindex_everywhere(site):
    out, _ = site
    for p in pages(out):
        h = text_of(p)
        assert '<meta name="robots" content="noindex, nofollow">' in h, p
        assert "This site is an unfinished draft" in visible_text(h), p
    robots = (out / "robots.txt").read_text(encoding="utf-8")
    assert "User-agent: *" in robots and "Disallow: /" in robots


CSP_META = (
    """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; script-src 'self'; img-src 'self' https://grokforum.goatcounter.com; base-uri 'none'; form-action 'none'">"""
)


def test_csp_meta_on_every_page(site):
    """Every built HTML page has the CSP meta in <head> (RFC-CHG-MW-SEC-02)."""
    out, _ = site
    for p in pages(out):
        h = text_of(p)
        assert CSP_META in h, p
        head = h.split("<body", 1)[0]
        assert CSP_META in head, p
        assert '<meta name="robots" content="noindex, nofollow">' in h, p
    robots = (out / "robots.txt").read_text(encoding="utf-8")
    assert "User-agent: *" in robots and "Disallow: /" in robots


WATCH_DIRECTORY_HREF = "https://watch.grokforum.site/"
WATCH_DIRECTORY_LABEL = "Part of the Watch network — watch.grokforum.site"
WATCH_DIRECTORY_FOOTER = (
    f'<p><a href="{WATCH_DIRECTORY_HREF}" rel="noopener noreferrer">{WATCH_DIRECTORY_LABEL}</a></p>'
)


def test_watch_network_footer_on_every_page(site):
    """Every built HTML page has the plain Watch-directory footer link (RFC-CHG-MW-013)."""
    out, _ = site
    for p in pages(out):
        h = text_of(p)
        assert WATCH_DIRECTORY_FOOTER in h, p
        assert f'href="{WATCH_DIRECTORY_HREF}"' in h, p
        assert WATCH_DIRECTORY_LABEL in visible_text(h), p
        assert '<meta name="robots" content="noindex, nofollow">' in h, p
        assert "This site is an unfinished draft" in visible_text(h), p
        # No query, fragment or other href variant of the directory link.
        for href in re.findall(r'href="(https://watch\.grokforum\.site/[^"]*)"', h):
            assert href == WATCH_DIRECTORY_HREF, (p, href)
    robots = (out / "robots.txt").read_text(encoding="utf-8")
    assert "User-agent: *" in robots and "Disallow: /" in robots


def test_eoe_notice_on_every_page(site):
    """Every built HTML page has the E&OE footer notice (RFC-CHG-MW-014)."""
    out, _ = site
    method_page = (out / "method" / "index.html").resolve()
    assert method_page.is_file()
    for p in pages(out):
        h = text_of(p)
        vis = visible_text(h)
        assert '<abbr title="Errors and omissions excepted">E&amp;OE</abbr>' in h, p
        assert "E&OE" in vis, p
        assert "Software: AGPL-3.0. Data and text: CC BY-SA 4.0." in vis, p
        assert "<p>Software: AGPL-3.0. Data and text: CC BY-SA 4.0.</p>" in h, p
        assert "Findings are subject to the source data." in vis, p
        assert "Our methodology is published on the Method page." in vis, p
        assert "Report errors to privacy@grokforum.site" in vis, p
        assert "confirmed errors will be retracted." in vis, p
        assert '<a href="mailto:privacy@grokforum.site">privacy@grokforum.site</a>; confirmed errors will be retracted.' in h, p
        if p.relative_to(out).parts[0] == "trust":
            assert "TrustWatch ratings are re-checked every 6 months." in vis, p
            assert "updated weekly" not in vis.lower(), p
        else:
            assert "bias data is updated weekly, normally on monday mornings (sast)." in vis.lower(), p
        link = re.search(r'published on the <a href="((?:\.\./)*method/index.html)">Method</a> page', h)
        assert link, p
        target = (p.parent / link.group(1)).resolve()
        assert target.is_file(), (p, link.group(1))
        assert target == method_page, (p, target)
        assert '<meta name="robots" content="noindex, nofollow">' in h, p
        assert "This site is an unfinished draft" in vis, p
    robots = (out / "robots.txt").read_text(encoding="utf-8")
    assert "User-agent: *" in robots and "Disallow: /" in robots


GC_PIXEL = "https://grokforum.goatcounter.com/count?p=/mediawatch/"
GC_BADGE = "https://grokforum.goatcounter.com/counter//mediawatch/.svg?no_branding=1"
GC_ALLOWED_SRC = {GC_PIXEL, GC_BADGE}


def test_no_external_assets_or_scripts(site):
    out, _ = site
    home = (out / "index.html").resolve()
    for p in pages(out):
        h = text_of(p)
        assert h.lower().count("<script") == 1, p
        assert "health-line.js" in h, p
        assert 'class="health-line"' in h, p
        assert "count.js" not in h, p
        assert "gc.zgo.at" not in h, p
        for m in re.finditer(r'<(?:link|img|iframe)[^>]+(?:href|src)="([^"]+)"', h):
            src = m.group(1)
            if p.resolve() == home and src in GC_ALLOWED_SRC:
                continue
            assert not re.match(r"https?://|//", src), (p, src)
    css = (out / "assets" / "style.css").read_text(encoding="utf-8")
    assert "http" not in css and "@import" not in css


def test_goatcounter_pixel_and_badge_home_only(site):
    """RFC-CHG-MW-018: pixel and official SVG badge on the generated home page only."""
    out, _ = site
    home = text_of(out / "index.html")
    assert home.count(GC_PIXEL) == 1
    assert home.count(GC_BADGE) == 1
    assert f'src="{GC_PIXEL}"' in home
    assert f'src="{GC_BADGE}" alt="Views for this page"' in home
    assert "count.js" not in home
    assert "gc.zgo.at" not in home
    assert home.lower().count("<script") == 1
    assert "health-line.js" in home
    for p in pages(out):
        if p.resolve() == (out / "index.html").resolve():
            continue
        h = text_of(p)
        assert "goatcounter.com/count" not in h, p
        assert "goatcounter.com/counter" not in h, p
        assert "count.js" not in h, p


def test_privacy_page_describes_home_page_counter(site):
    out, _ = site
    h = text_of(out / "privacy" / "index.html")
    vis = visible_text(h)
    assert "no analytics" not in vis.lower()
    assert "no trackers" not in vis.lower()
    assert "The visible badge is fetched from GoatCounter on each home-page view" in vis
    assert "home page only" in vis
    assert "no cookies" in vis.lower()
    assert "one self-hosted script that only shows how fresh the page is; it makes no network calls and sets no cookies or storage; the date shows without it." in vis
    assert "without it.." not in vis
    assert "no scripts" not in vis.lower()
    assert "privacy@grokforum.site" in h
    assert '<meta name="robots" content="noindex, nofollow">' in h


def test_stub_home_has_pixel_without_generated_csp():
    """While the repo-root stub is the host home page, it carries the same path and no style-src 'self'."""
    stub = (ROOT / "index.html").read_text(encoding="utf-8")
    assert '<meta name="robots" content="noindex">' in stub
    assert "<style>" in stub
    assert "style-src 'self'" not in stub
    assert "Content-Security-Policy" not in stub
    assert stub.count(GC_PIXEL) == 1
    assert stub.count(GC_BADGE) == 1
    assert f'src="{GC_BADGE}" alt="Views for this page"' in stub
    assert "count.js" not in stub
    assert "gc.zgo.at" not in stub
    assert "<script" not in stub.lower()
    vis = visible_text(stub)
    assert "cookieless view-count pixel" in vis
    assert "GoatCounter" in vis
    assert "Views for this page" in vis
    assert "no scripts" in vis.lower()
    assert "no cookies" in vis.lower()
    assert "no personal tracking" in vis.lower()
    assert "privacy@grokforum.site" in stub
    # CNAME is the published host name; check the file directly (no git history required).
    assert (ROOT / "CNAME").read_bytes() == b"mediawatch.grokforum.site"


# ------------------------------------------------------------------ paywall exclusion
def test_paywall_exclusions_match_rule():
    pubs, people, docs, excluded, detected, listed = build_site.load()
    assert set(detected) == set(listed), sorted(set(detected) ^ set(listed))


def test_no_paywalled_items_rendered(site):
    out, stats = site
    excluded = set(stats["excluded"])
    assert excluded, "expected the known paywalled News24 findings to be excluded"
    data = all_findings()
    reg = {build_site.norm_url(r["url"]) for r in build_site.read_csv("paywall_register.csv")}
    blob = "\n".join(text_of(p) for p in pages(out))
    for fid in excluded:
        assert not (out / "f" / build_site.slug(fid)).exists(), fid
        assert f">{fid}<" not in blob, fid
        assert f'"{fid}"' not in blob, fid
    for p in pages(out):
        for href in re.findall(r'href="(https?://[^"]+)"', text_of(p)):
            u = build_site.norm_url(html.unescape(href))
            if "news24.com" in u:
                assert u not in reg, (p, u)
    # excluded findings never counted: the n on scorecards equals counted rendered findings
    for fid in excluded:
        assert fid in data


# ------------------------------------------------------------------ thresholds
def test_threshold_function():
    f = build_site.flag_for
    assert [f(n) for n in (0, 4, 5, 9, 10, 25)] == [
        "findings_only", "findings_only", "provisional", "provisional", "full", "full"]


def test_provisional_badge_text_is_locked():
    """The visible status labels are a closed set; do not reword without a change record."""
    assert build_site.badge("provisional") == '<span class="badge provisional">provisional</span>'
    assert build_site.badge("findings_only") == '<span class="badge findings_only">findings only</span>'
    assert build_site.badge("full") == '<span class="badge full">score</span>'
    note = (
        "Score shown only when n &ge; 10; 5&ndash;9 is provisional; under 5 shows findings only. "
        "Accountability-exempt findings are listed but not counted."
    )
    html = build_site.scorecard_table([
        {"actor": "ANC", "for": 0, "against": 6, "n": 6, "score": -1.0,
         "flag": "provisional", "suppressed": "", "pending_drivers": 0,
         "frames": {"keyword": 6}},
    ], "publication")
    assert note in html
    assert ">provisional</span>" in html


def test_thresholds_applied_on_scorecards(site):
    out, _ = site
    seen = 0
    for p in pages(out):
        for m in re.finditer(r'<tr class="score-row"([^>]*)>(.*?)</tr>', text_of(p), re.S):
            attrs = dict(re.findall(r'data-([a-z]+)="([^"]*)"', m.group(1)))
            n = int(attrs["n"])
            assert attrs["flag"] == build_site.flag_for(n)
            if n < 5 or attrs["suppressed"] == "1":
                assert attrs["score"] == "", (p, attrs)
                assert "&ndash;" in m.group(2)
            else:
                assert attrs["score"] != "", (p, attrs)
            if 5 <= n < 10:
                assert 'badge provisional' in m.group(2)
            seen += 1
    assert seen > 0


def test_publication_scores_recomputed_independently(approved_site):
    out, stats = approved_site
    excluded = set(stats["excluded"])
    for pid, fn in build_site.FINDINGS_FILES.items():
        doc = json.loads((ROOT / "data" / fn).read_text(encoding="utf-8"))
        h = text_of(out / "p" / pid / "index.html")
        # CHG-MW-039: phase-2 coverage gate retired; every coded outlet renders its scorecard.
        acc = defaultdict(list)
        for f in doc["findings"]:
            if f["id"] in excluded or f.get("accountability_status") == "accountability_exempt":
                continue
            if f.get("signed_score") is None:
                continue
            acc[f["actor"]].append(float(f["signed_score"]))
        rows = {html.unescape(a): (int(n), s) for a, n, s in
                re.findall(r'data-level="publication" data-actor="([^"]+)" data-n="(\d+)" data-flag="[^"]+" data-score="([^"]*)"', h)}
        for actor, vals in acc.items():
            n, s = rows[actor]
            assert n == len(vals)
            if n >= 5:
                assert abs(float(s) - round(sum(vals) / n, 2)) < 1e-9


# ------------------------------------------------------------------ POPIA / privacy
def _private_names():
    p = ROOT / "tests" / "private_names.local.txt"
    if not p.exists():
        return []
    return [l.strip().lower() for l in p.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.startswith("#")]


def test_no_private_citizen_names(site):
    out, _ = site
    names = _private_names()
    if not names:
        pytest.skip("tests/private_names.local.txt not present (local-only denylist)")
    for p in pages(out):
        t = visible_text(text_of(p)).lower()
        for n in names:
            assert not re.search(rf"\b{re.escape(n)}\b", t), p.relative_to(out)


def test_writer_pages_are_public_role_only(site):
    out, _ = site
    people = {r["id"]: r for r in build_site.read_csv("people.csv")}
    for d in (out / "w").iterdir():
        h = text_of(d / "index.html")
        # no contact or identity details beyond name, public role and verified public X handle
        # (the site footer carries the approved mailto:privacy@grokforum.site retraction contact)
        body_only = h.replace("mailto:privacy@grokforum.site", "")
        assert not re.search(r"mailto:|tel:|\+27|\b0\d{2}[ -]?\d{3}[ -]?\d{4}\b", body_only), d
        assert "x_user_id" not in h
        p = people.get(d.name)
        if p and p.get("x_user_id"):
            assert p["x_user_id"] not in h, d


def test_internal_fields_never_rendered(site):
    out, _ = site
    data = all_findings()
    blob = "\n".join(visible_text(text_of(p)) for p in pages(out))
    for f in data.values():
        note = (f.get("evidence_notes") or "").strip()
        if len(note) > 40:
            assert note[:40] not in blob, f["id"]
    for word in ("evidence_notes", "mediawatch-sa-pilot", "mediawatch-sa-foundation", "casebook"):
        assert word.lower() not in blob.lower(), word
    import public_wording
    selected = public_wording.local_agent_names()
    assert not public_wording.find_names(public_wording.normalize(blob), selected), "internal name on site"
    for page in pages(out):
        source = public_wording.normalize(text_of(page))
        variants = (
            public_wording.HTML_TAG.sub("", source),
            public_wording.HTML_TAG.sub(" ", source),
        )
        for variant in variants:
            assert not public_wording.find_names(variant, selected), page.relative_to(out).as_posix()


def test_no_seed_or_fetched_or_private_paths_in_output(site):
    out, _ = site
    bad = re.compile(r"seed/|fetched_articles|/workspace|agoa[-_ ]sa|owner-supplied|/home/", re.IGNORECASE)
    for p in out.rglob("*"):
        if p.is_file():
            m = bad.search(p.read_text(encoding="utf-8"))
            assert not m, (p, m.group(0))
    allowed_top = {"index.html", "robots.txt", "assets", "p", "w", "a", "x", "i", "f",
                   "method", "corrections", "coverage", "privacy", "trust", "manifest.json",
                   "sitemap.xml", "llms.txt"}
    assert {c.name for c in out.iterdir()} <= allowed_top


def test_no_fetched_article_text_in_output(site):
    out, _ = site
    fetched = ROOT / "data" / "fetched_articles"
    if not fetched.exists():
        pytest.skip("no local fetched_articles")
    blob = re.sub(r"\s+", " ", "\n".join(visible_text(text_of(p)) for p in pages(out)))
    for fp in fetched.rglob("*"):
        if not fp.is_file():
            continue
        t = re.sub(r"\s+", " ", fp.read_text(encoding="utf-8", errors="ignore"))
        # any 300-character run of a fetched body would be more than a short quote
        for i in range(0, max(0, len(t) - 300), 300):
            chunk = t[i:i + 300]
            assert chunk not in blob, fp.name


def test_gitignored_folders_not_tracked():
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    for f in files:
        assert not f.startswith(("seed/", "data/fetched_articles/", "_site/")), f
    assert "tests/private_names.local.txt" not in files


# ------------------------------------------------------------------ schema
def _schema_summary():
    jsonschema = pytest.importorskip("jsonschema")  # noqa: F841
    import validate_schema
    return validate_schema.summarise(validate_schema.validate())


def test_schema_news24_and_registers_pass():
    s = _schema_summary()
    for name in ("news24_pilot_findings.json", "iol_watch_findings.json",
                 "ewn_watch_findings.json", "people.csv", "publications.csv"):
        assert s[name]["errors"] == 0, (name, s[name])


@pytest.mark.parametrize("name", ["dailyinvestor_pilot_findings.json", "newsday_pilot_findings.json"])
def test_schema_di_newsday_drivers(name):
    s = _schema_summary()
    assert s[name]["errors"] == 0, s[name]


# ------------------------------------------------------------------ line endings
def test_crlf_preserved_on_data_csvs():
    for p in sorted((ROOT / "data").glob("*.csv")):
        raw = p.read_bytes()
        assert b"\r\n" in raw, p.name
        assert raw.count(b"\n") == raw.count(b"\r\n"), p.name


# ------------------------------------------------------------------ privacy (RFC-CHG-MW-005)
CONTACT_PLACEHOLDER = "[contact address to be confirmed by the owner before publication]"


def test_privacy_page_present_with_required_topics(site):
    out, _ = site
    path = out / "privacy" / "index.html"
    assert path.is_file()
    h = text_of(path)
    vis = visible_text(h).lower()
    assert "what is published" in vis
    assert "private" in vis
    # CHG-MW-033: the old "never named" sentence contradicted rules 2 and 5 and was replaced.
    assert ("private people who appear in a story are named only as the privacy rules below allow"
            in vis)
    assert "public" in vis and "role" in vis
    assert "correction" in vis and "removal" in vis
    assert '<meta name="robots" content="noindex, nofollow">' in h
    assert "This site is an unfinished draft" in h
    assert "MediaWatch SA (draft)" in text_of(path).split("<title>")[1].split("</title>")[0]
    # Information Regulator is a public body, linked as a right of complaint.
    assert "https://inforegulator.org.za/" in h
    # Responsible party named as the publisher, not a private person.
    assert "GrokForum" in h
    assert "taken off the published pages at the next build" in vis
    assert "repository history" in vis and "caches" in vis


def test_privacy_linked_from_every_footer(site):
    out, _ = site
    for p in pages(out):
        h = text_of(p)
        assert re.search(r'<a href="(?:(?:../)*)privacy/index.html">Privacy</a>', h), p


def test_contact_address_on_corrections_and_privacy(site):
    out, _ = site
    mailto = 'href="mailto:privacy@grokforum.site"'
    for rel in ("corrections/index.html", "privacy/index.html"):
        h = text_of(out / rel)
        assert "privacy@grokforum.site" in h, rel
        assert mailto in h, rel
        assert CONTACT_PLACEHOLDER not in h, rel
        assert "contact-placeholder" not in h, rel


def test_confirmed_privacy_address_in_output(site):
    out, _ = site
    blob = "\n".join(p.read_text(encoding="utf-8") for p in out.rglob("*") if p.is_file())
    assert "privacy@grokforum.site" in blob.lower()
    assert CONTACT_PLACEHOLDER not in blob


ALLOWED_EMAIL = "privacy@grokforum.site"
_AT_CODES = re.compile(r"&#0*64;|&#x0*40;|&commat;|%40", re.I)
_AT_WORDS = re.compile(r"\s*\[\s*at\s*\]\s*|\s*\(\s*at\s*\)\s*", re.I)
_EMAIL_RE = re.compile(r"[A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,}", re.I)
_MAILTO_RE = re.compile(r"mailto:([^\"\'\s<>]+)", re.I)


def decode_email_obfuscation(text: str) -> str:
    """Decode common email hide-outs before scanning (entities, %40, [at] / (at))."""
    s = text.replace("&commat;", "@").replace("&COMMAT;", "@")
    s = html.unescape(s)
    s = _AT_CODES.sub("@", s)
    s = unquote(s)
    s = _AT_WORDS.sub("@", s)
    return s


def foreign_emails(text: str) -> list[str]:
    """Email addresses and mailto targets in text other than the role address."""
    decoded = decode_email_obfuscation(text)
    found = []
    for match in _EMAIL_RE.finditer(decoded):
        addr = match.group(0).rstrip(".,;:").lower()
        if addr != ALLOWED_EMAIL:
            found.append(addr)
    for match in _MAILTO_RE.finditer(decoded):
        target = match.group(1).split("?", 1)[0].strip().lower()
        target = decode_email_obfuscation(target)
        if target.startswith("mailto:"):
            target = target[7:]
        if "@" in target and target != ALLOWED_EMAIL:
            found.append(target)
    unique = []
    for addr in found:
        if addr not in unique:
            unique.append(addr)
    return unique


def test_email_obfuscation_decoder_catches_variants():
    # Assemble the foreign address at runtime so this tracked file contains
    # no email literal other than the allowed role address.
    local, domain = "alert", "example.com"
    expected = f"{local}@{domain}"
    variants = {
        f"{local}&#64;{domain}": expected,
        f"{local}&#x40;{domain}": expected,
        f"{local}%40{domain}": expected,
        f"{local}&commat;{domain}": expected,
        f"{local} [at] {domain}": expected,
        f"{local}(at){domain}": expected,
    }
    for raw, expected in variants.items():
        decoded = decode_email_obfuscation(raw)
        assert expected in decoded, (raw, decoded)
        assert foreign_emails(raw) == [expected]
        assert foreign_emails(f"mailto:{raw}") == [expected]
    assert foreign_emails("Contact privacy@grokforum.site") == []
    assert foreign_emails('href="mailto:privacy@grokforum.site"') == []
    assert foreign_emails("privacy&#64;grokforum.site") == []
    assert foreign_emails("privacy [at] grokforum.site") == []


def test_only_allowed_email_in_built_site(site):
    """Walk the built site; any email or mailto other than the role address fails."""
    out, _ = site
    offenders = []
    for path in sorted(p for p in out.rglob("*") if p.is_file()):
        raw = path.read_text(encoding="utf-8", errors="replace")
        found = foreign_emails(raw)
        if found:
            offenders.append((str(path.relative_to(out)), found))
    assert offenders == [], offenders

# ------------------------------------------------------------------ manifest (RFC-CHG-MW-004)
def test_manifest_json_present_and_valid(site):
    out, stats = site
    path = out / "manifest.json"
    assert path.is_file()
    doc = json.loads(path.read_text(encoding="utf-8"))
    assert doc["schema"] == "mediawatch.manifest/v1"
    assert doc["kind"] == "manifest"
    sha = doc["build"]["git_sha"]
    # Full git object name from this repo; "unknown" or a short sha must not pass.
    assert isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{40}", sha), sha
    # local pytest has no GITHUB_RUN_ID unless the environment set one
    assert "run_id" in doc["build"]
    assert doc["built_at_sast"]
    expected_data_date = max(
        d for d in (
            build_site.to_sast_date(f.get("published_at_sast") or f.get("published_at"))
            for f in all_findings().values()
            if f["id"] not in stats["excluded"]
        ) if d
    )
    assert doc["data_date"] == expected_data_date
    # Newest rendered finding date (pilot window plus any later error-watch rows).
    assert expected_data_date >= "2026-10-27"
    assert doc["data_window"]["start"] == "2026-05-01"
    assert doc["data_window"]["end"] == expected_data_date
    counts = doc["counts"]
    assert counts["html_pages"] == stats["pages"] == len(pages(out))
    assert counts["findings_rendered"] == stats["findings_rendered"]
    assert counts["findings_excluded_paywalled"] == len(stats["excluded"])
    assert counts["items"] == stats["items"]
    assert counts["writers"] == stats["writers"]
    assert counts["publications"] == 8
    # CHG-MW-040: all five approved flags are on: 26 registered outlets,
    # 19 configured expansion-era collector outlets, 9 active after publisher-terms checks,
    # and no outlet behind the coverage gate.
    assert counts["registered_publications"] == 26
    assert counts["collector_outlets"] == 9
    assert counts["phase2_publications"] == 0
    assert set(doc["method_flags"]) == {
        "coverage_gate_retired", "status_split", "new_register_entries_active",
        "collector_expansion_active", "free_portion_sampling_active",
    }
    assert all(value is True for value in doc["method_flags"].values())
    assert len(doc["register"]) == counts["registered_publications"]
    assert {p["id"] for p in doc["register"]} >= {
        "the_south_african", "briefly_news", "daily_dispatch", "politicsweb",
    }
    assert sum(1 for p in doc["register"] if p["in_collector"]) == counts["collector_outlets"]
    paths = [i["path"] for i in doc["inputs"]]
    assert paths == list(build_site.MANIFEST_INPUTS)
    for item in doc["inputs"]:
        # Independent sha256: hashlib, not the site builder's helper.
        expected = hashlib.sha256((ROOT / item["path"]).read_bytes()).hexdigest()
        assert re.fullmatch(r"[0-9a-f]{64}", item["sha256"]), item
        assert item["sha256"] == expected


def test_health_line_uses_data_date_not_build_clock(site):
    import json
    out, _ = site
    man = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert man["data_refreshed_sast"].startswith(man["data_date"])
    assert man["data_cadence"] == "weekly"
    assert man["data_refreshed_sast"] != man["built_at_sast"]
    home = (out / "index.html").read_text(encoding="utf-8")
    assert f'data-refreshed="{man["data_refreshed_sast"]}"' in home
    assert 'data-cadence="weekly"' in home
    assert "Bias data is updated weekly, normally on Monday mornings (SAST)." in home
    from datetime import date as date_cls
    day = date_cls.fromisoformat(man["data_date"])
    display = f"{day.day} {day.strftime('%B %Y')}"
    assert f"Data date: {display}" in visible_text(home)
    assert "Data last refreshed" not in home
    assert f'<time datetime="{man["data_date"]}">' in home
    assert f"{display}, 00:00 SAST" not in home

def test_only_allowed_file_types_including_manifest(site):
    out, _ = site
    unexpected = []
    for p in out.rglob("*"):
        if p.is_dir():
            continue
        rel = p.relative_to(out)
        if p.suffix in {".html", ".css", ".js"} or str(rel) in {"robots.txt", "manifest.json", "sitemap.xml", "llms.txt"}:
            continue
        unexpected.append(str(rel))
    assert unexpected == []
    # exactly one json file, at the site root
    json_files = [p for p in out.rglob("*.json")]
    assert [p.relative_to(out).as_posix() for p in json_files] == ["manifest.json"]


def test_footer_build_stamp_and_manifest_link(site):
    out, _ = site
    for p in pages(out):
        h = text_of(p)
        assert 'class="build-stamp"' in h, p
        assert "Africa/Johannesburg" in h
        stamp_date = json.loads((out / "manifest.json").read_text(encoding="utf-8"))["data_date"]
        parts = p.relative_to(out).parts
        if parts[0] == "trust":
            import trust_pages as trust_mod
            trust_outlets, trust_scores = trust_mod.load()
            ids = None
            if len(parts) == 3:
                ids = {o["outlet_id"] for o in trust_outlets if o["slug"] == parts[1]}
            stamp_date = trust_mod.checked_date(trust_scores, ids)
        assert f'data date {stamp_date}' in h
        assert "manifest.json" in h
        assert '<meta name="robots" content="noindex, nofollow">' in h


def _workflow_allows(rel: str) -> bool:
    """Mirror the Pages workflow allowlist: html, css, robots.txt, manifest.json, assets/health-line.js, sitemap.xml, llms.txt."""
    if rel.endswith(".html") or rel.endswith(".css"):
        return True
    return rel in {"robots.txt", "manifest.json", "assets/health-line.js", "sitemap.xml", "llms.txt"}


def _pages_allowlist_find_cmd() -> str:
    """The find used by the Pages 'Check only allowed file types' step."""
    raw = (ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
    m = re.search(r"bad=\$\((find _site ! -type d .*)\)", raw)
    assert m, "Pages allowlist find command not found in pages.yml"
    return m.group(1)


def test_workflow_allows_exactly_manifest_json():
    raw = (ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
    assert "! -path '_site/manifest.json'" in raw
    assert "! -name '*.json'" not in raw
    assert "! -path '_site/assets/health-line.js'" in raw
    assert "! -path '_site/assets/*.js'" not in raw


def test_built_site_matches_pages_workflow_allowlist(site):
    raw = (ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
    assert "! -path '_site/assets/health-line.js'" in raw
    assert "! -path '_site/assets/*.js'" not in raw
    assert "! -path '_site/manifest.json'" in raw
    out, _ = site
    unexpected = [
        p.relative_to(out).as_posix()
        for p in out.rglob("*")
        if p.is_file() and not _workflow_allows(p.relative_to(out).as_posix())
    ]
    assert unexpected == []
    assert (out / "assets" / "health-line.js").is_file()
    assert _workflow_allows("assets/health-line.js")
    assert not _workflow_allows("health-line.js")
    assert not _workflow_allows("assets/nested/extra.js")
    assert not _workflow_allows("assets/.hid.js")
    assert not _workflow_allows("assets/other.js")


def test_pages_allowlist_find_rejects_nested_or_hidden_js(tmp_path):
    """The workflow find, not the Python mirror, must reject nested and hidden .js files."""
    cmd = _pages_allowlist_find_cmd()
    assert "! -path '_site/assets/health-line.js'" in cmd
    assert "*.js" not in cmd
    site = tmp_path / "_site"
    (site / "assets" / "n" / "m").mkdir(parents=True)
    (site / "index.html").write_text("<html></html>", encoding="utf-8")
    (site / "assets" / "style.css").write_text("/* ok */", encoding="utf-8")
    (site / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    (site / "manifest.json").write_text("{}", encoding="utf-8")
    (site / "assets" / "health-line.js").write_text("ok", encoding="utf-8")

    def run_find() -> str:
        proc = subprocess.run(
            ["bash", "-c", cmd],
            cwd=tmp_path,
            check=True,
            capture_output=True,
            text=True,
        )
        return proc.stdout.strip()

    assert run_find() == ""
    (site / "assets" / "n" / "m" / "y.js").write_text("bad", encoding="utf-8")
    (site / "assets" / ".hid.js").write_text("bad", encoding="utf-8")
    text = run_find()
    assert "_site/assets/n/m/y.js" in text
    assert "_site/assets/.hid.js" in text


# ------------------------------------------------------------------ source links (standing owner rule)
def test_every_published_finding_and_item_links_to_source(site):
    """Every register finding and item page links an https source. Owner rule of 10 Dec 2026: there are
    no attribution-only items any more; masked items keep the full href with 'Outlet, date' text."""
    out, _ = site
    for d in (out / "f").iterdir():
        h = text_of(d / "index.html")
        link = re.search(r'<a class="source-link" href="([^"]+)"', h)
        assert link and html.unescape(link.group(1)).startswith("https://"), d
    for folder in ("a", "x", "i"):
        root = out / folder
        if not root.exists():
            continue
        for d in root.iterdir():
            h = text_of(d / "index.html")
            assert re.search(r"<dt>Source</dt>\s*<dd><a href=\"https://", h), d


def test_publication_editor_https_sources_are_linked(site):
    out, _ = site
    pubs = {r["id"]: r for r in build_site.read_csv("publications.csv")}
    for pid in build_site.PILOT:
        h = text_of(out / "p" / pid / "index.html")
        pub = pubs[pid]
        for url in build_site.https_urls(pub.get("editor_source_url") or ""):
            assert f'class="source-link" href="{html.escape(url, quote=True)}"' in h, (pid, url)
        # Owner group is published but publications.csv has no owner source URL field.
        # That gap is reported in RFC-CHG-MW-004; this test only checks the group is shown.
        assert html.escape(pub["owner_group"]) in h

# ------------------------------------------------------------------ CHG-MW-007 official wording / Q2 murder figures
def test_method_page_has_official_wording_section(site):
    out, _ = site
    h = visible_text(text_of(out / "method" / "index.html")).lower()
    assert "official wording vs media wording" in h
    assert "what was charged" in h and "what happened" in h
    assert "factual error" in h
    assert "project's other registers" in h
    import public_wording
    selected = public_wording.local_agent_names()
    assert not public_wording.find_names(public_wording.normalize(h), selected), "internal name on method page"
    assert "crimewatch" not in h
    src_m = (ROOT / "docs" / "METHODOLOGY.md").read_text(encoding="utf-8")
    assert "CrimeWatch" not in src_m
    assert not public_wording.find_names(public_wording.normalize(src_m), selected), "internal name in methodology"
    src = (ROOT / "docs" / "METHODOLOGY.md").read_text(encoding="utf-8")
    assert src.split("**Version:**", 1)[1].lstrip().startswith("0.5-draft")
    assert "## 5b. Official wording vs media wording" in src


def test_q2_murder_stat_findings(site):
    """IOL and EWN 1,600-fewer-murders claims against official SAPS Q2 tables."""
    out, _ = site
    data = all_findings()
    saps_url = "https://www.saps.gov.za/services/downloads/2026/2026-2027_-_2nd_Quarter_WEB.pdf"
    cases = {
        "F-IOL-Q2-MURDER-1600": {
            "publication_id": "iol",
            "url_part": "sa-records-1600-fewer-murders",
            "quote_part": "a decline of more than 1,600 murders compared with the same period last year",
            "byline": "Se-Anne Rall",
        },
        "F-EWN-Q2-MURDER-1600": {
            "publication_id": "ewn",
            "url_part": "sa-continues-to-record-decline-in-murders-violent-crime-cachalia",
            "quote_part": "more than 1,600 fewer murders were recorded compared to the same period last year",
            "byline": "Tsholo Tsoku",
        },
    }
    for fid, exp in cases.items():
        f = data[fid]
        assert f["driver"] == "factual_error"
        assert f["actor"] == "SAPS"
        assert f["direction"] == "FOR"
        assert f["fact_label"] == "Not established"
        assert f["sample_frame"] == "purposive"
        assert f["methodology_version"] == "0.5-draft"
        assert exp["quote_part"] in f["quote"]
        assert exp["url_part"] in f["url"]
        assert f["url"].startswith("https://")
        assert f["byline"] == exp["byline"]
        notes = f["evidence_notes"]
        assert saps_url in notes
        assert "5,590" in notes and "5,794" in notes
        assert "-204" in notes or "204" in notes
        assert "3,5%" in notes or "3.5%" in notes
        assert "No correction" in notes or "no correction" in notes.lower()
        assert (out / "f" / fid / "index.html").is_file(), fid
    home = text_of(out / "index.html")
    assert "Error watch" in home
    assert (out / "p" / "iol" / "index.html").is_file()
    assert (out / "p" / "ewn" / "index.html").is_file()




# ------------------------------------------------------------------ CHG-MW-009 v1 sample
def test_data_window_covers_v1_draw(site):
    out, _ = site
    assert build_site.DATA_WINDOW_START == "2026-05-01"
    man = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    # CHG-MW-039: the window end is the data date, derived from the rendered findings.
    assert man["data_window"]["start"] == "2026-05-01"
    assert man["data_window"]["end"] == man["data_date"] >= "2026-11-20"
    assert man["data_window"]["label"].startswith("1 May")
    assert not hasattr(build_site, "DATA_WINDOW")


def test_v1_pilot_sample_is_fully_coded():
    """Every locked v1 pilot slot is a fetched article, coded as a finding or clean."""
    status_path = ROOT / "data" / "sampling" / "neutral_random_v1_fetch_status.csv"
    rows = [r for r in csv.DictReader(status_path.open(encoding="utf-8"))
            if r["outlet_id"] in build_site.PILOT]
    assert len(rows) == 172
    assert all(r["access"] == "full_text_curl" and r["status"] == "fetched" for r in rows)

    docs = {}
    for pid, fn in build_site.FINDINGS_FILES.items():
        if pid not in build_site.PILOT:
            continue
        docs[pid] = json.loads((ROOT / "data" / fn).read_text(encoding="utf-8"))

    by_url = {}
    for pid, doc in docs.items():
        for a in doc["articles"]:
            if a.get("v1_draw"):
                by_url[(pid, (a["url"] or "").rstrip("/").lower())] = a
    assert len(by_url) == 172

    for r in rows:
        art = by_url[(r["outlet_id"], r["url"].rstrip("/").lower())]
        assert art.get("algorithm_id") == "neutral_random_v1"
        assert art.get("access") == "full_text_curl"
        controls = {c["article_id"] for c in docs[r["outlet_id"]].get("balanced_controls", [])
                    if c.get("reason") == "coded_clean"}
        finding_aids = {f["article_id"] for f in docs[r["outlet_id"]]["findings"]}
        assert art["id"] in controls or art["id"] in finding_aids, art["id"]
        assert not (art["id"] in controls and art["id"] in finding_aids), art["id"]


def test_v1_new_finding_quotes_are_exact_and_labelled():
    allowed = ALLOWED
    expected = {
        "F-DI-NRV1-01",
        "F-ND-NRV1-01", "F-ND-NRV1-02", "F-ND-NRV1-03", "F-ND-NRV1-04",
        "F-ND-NRV1-05", "F-ND-NRV1-06", "F-ND-NRV1-07",
    }
    found = {}
    for pid, fn in build_site.FINDINGS_FILES.items():
        if pid not in build_site.PILOT:
            continue
        doc = json.loads((ROOT / "data" / fn).read_text(encoding="utf-8"))
        for f in doc["findings"]:
            if f["id"] in expected:
                found[f["id"]] = f
                assert f["quote"].strip()
                assert f["url"].startswith("https://")
                assert f["fact_label"] in allowed
                assert f["steelman_for"].strip() and f["steelman_against"].strip()
                assert f["methodology_version"] == "0.5-draft"
                assert f.get("accountability_status") == "bias"
    assert set(found) == expected


def test_home_and_publication_pages_show_v1_sample_size(site):
    out, _ = site
    home = visible_text(text_of(out / "index.html"))
    # CHG-MW-039: separate free-text and free-portion columns per METHODOLOGY 5a.5.
    assert "Free-text coded" in home
    assert "Free-portion coded" in home
    assert "Coded clean" in home
    # News24 60/60, Daily Investor 60/58, Newsday 52/46 appear in the home table
    for pid, coded, clean in (("news24", 60, 60), ("daily_investor", 60, 58), ("newsday", 52, 46)):
        h = visible_text(text_of(out / "p" / pid / "index.html"))
        assert f"{coded} articles coded" in h
        assert f"{clean} coded clean" in h
        assert "v1 sample size" in h
        assert "coded-and-clean" in h


def test_coded_clean_article_pages_exist(site):
    out, _ = site
    # A known clean News24 v1 article should have a page and the clean note
    doc = json.loads((ROOT / "data" / "news24_pilot_findings.json").read_text(encoding="utf-8"))
    finding_aids = {f["article_id"] for f in doc["findings"]}
    clean = next(a for a in doc["articles"] if a.get("v1_draw") and a["id"] not in finding_aids)
    path = out / "a" / clean["id"] / "index.html"
    assert path.is_file(), clean["id"]
    h = visible_text(text_of(path))
    assert "Coded clean" in h
    assert "sample denominator" in h


# ------------------------------------------------------------------ CHG-MW-010 phase-2 trio
def test_v1_phase2_sample_is_fully_coded():
    """Every locked v1 phase-2 slot is a fetched article, coded as a finding or clean."""
    status_path = ROOT / "data" / "sampling" / "neutral_random_v1_fetch_status_phase2.csv"
    rows = [r for r in csv.DictReader(status_path.open(encoding="utf-8"))
            if r["outlet_id"] in build_site.PHASE2]
    assert len(rows) == 180
    assert all(r["access"] == "full_text_curl" and r["status"] == "fetched" for r in rows)

    docs = {}
    for pid, fn in build_site.FINDINGS_FILES.items():
        if pid not in build_site.PHASE2:
            continue
        docs[pid] = json.loads((ROOT / "data" / fn).read_text(encoding="utf-8"))

    by_url = {}
    for pid, doc in docs.items():
        for a in doc["articles"]:
            if a.get("v1_draw"):
                by_url[(pid, (a["url"] or "").rstrip("/").lower())] = a
    assert len(by_url) == 180

    for r in rows:
        art = by_url[(r["outlet_id"], r["url"].rstrip("/").lower())]
        assert art.get("algorithm_id") == "neutral_random_v1"
        assert art.get("access") == "full_text_curl"
        controls = {c["article_id"] for c in docs[r["outlet_id"]].get("balanced_controls", [])
                    if c.get("reason") == "coded_clean"}
        finding_aids = {f["article_id"] for f in docs[r["outlet_id"]]["findings"]}
        assert art["id"] in controls or art["id"] in finding_aids, art["id"]
        assert not (art["id"] in controls and art["id"] in finding_aids), art["id"]


def test_v1_phase2_finding_quotes_are_exact_and_labelled():
    allowed = ALLOWED
    expected = {"F-CIT-NRV1-01", "F-CIT-NRV1-02"}
    found = {}
    for pid, fn in build_site.FINDINGS_FILES.items():
        if pid not in build_site.PHASE2:
            continue
        doc = json.loads((ROOT / "data" / fn).read_text(encoding="utf-8"))
        for f in doc["findings"]:
            if f["id"] in expected:
                found[f["id"]] = f
                assert f["quote"].strip()
                assert f["url"].startswith("https://")
                assert f["fact_label"] in allowed
                assert f["steelman_for"].strip() and f["steelman_against"].strip()
                assert f["methodology_version"] == "0.5-draft"
                assert f.get("accountability_status") == "bias"
                assert f.get("coder") == "mediawatch-sa-010"
    assert set(found) == expected
    # typographic punctuation from the fetched bodies must be preserved
    assert "–" in found["F-CIT-NRV1-01"]["quote"]
    assert "…" in found["F-CIT-NRV1-01"]["quote"]
    assert "won’t" in found["F-CIT-NRV1-02"]["quote"]


def test_phase2_coverage_gate_is_retired_and_normal_thresholds_apply(approved_site):
    """CHG-MW-039: the phase-2 coverage gate is retired; Daily Maverick, GroundUp and The Citizen
    render normal scorecards, and each score row and the outlet status follow the standard n
    thresholds (n >= 10 full, 5-9 provisional, under 5 findings only), whatever n is today."""
    out, _ = approved_site
    home = visible_text(text_of(out / "index.html"))
    assert "Scores held by the coverage gate" not in home
    assert "Phase 2 (not yet past the coverage gate)" not in home
    for name in ("Daily Maverick", "GroundUp", "The Citizen"):
        assert name in home
    for pid, coded, clean, nfind in (
        ("daily_maverick", 60, 60, 0),
        ("groundup", 60, 60, 0),
        ("citizen", 60, 58, 2),
    ):
        raw = text_of(out / "p" / pid / "index.html")
        h = visible_text(raw)
        assert "Phase 2 (not yet past the coverage gate)" not in h
        assert "Scores not published" not in h
        assert "Scorecard by named actor" in h
        status = re.search(r'data-status="([^"]+)"', raw)
        assert status, pid
        assert f"{coded} articles coded" in h
        assert f"{clean} coded clean" in h
        assert "v1 sample size" in h
        # Each score row follows the n thresholds.
        pub_ns = []
        for m in re.finditer(r'<tr class="score-row"([^>]*)>', raw):
            attrs = dict(re.findall(r'data-([a-z]+)="([^"]*)"', m.group(1)))
            n = int(attrs["n"])
            if n >= build_site.FULL_N:
                assert attrs["flag"] == "full" and attrs["score"] != ""
            elif n >= build_site.PROVISIONAL_N:
                assert attrs["flag"] == "provisional" and attrs["score"] != ""
            else:
                assert attrs["flag"] == "findings_only"
                assert attrs["score"] == ""
            if attrs.get("level") == "publication":
                pub_ns.append(n)
        top = max(pub_ns) if pub_ns else 0
        if top >= build_site.FULL_N:
            assert status.group(1) == "Scored"
        elif top >= build_site.PROVISIONAL_N:
            assert status.group(1) == "Scored (provisional)"
        else:
            assert status.group(1) == "Findings-only below threshold"
        if nfind:
            assert "F-CIT-NRV1-01" in raw
            assert "F-CIT-NRV1-02" in raw
    cov = visible_text(text_of(out / "coverage" / "index.html"))
    assert "The earlier restriction on publishing scores for some outlets has ended" in cov
    assert "SABC News" in cov and "TLS" in cov


def test_former_phase2_writer_gets_normal_scorecard_under_thresholds(tmp_path, monkeypatch):
    monkeypatch.setattr(build_site, "current_flags", lambda: {name: True for name in build_site.method_flags.FLAGS})
    """After retiring the coverage gate, a writer with findings from a former phase-2 outlet
    gets a normal person scorecard under the standard n thresholds."""
    real_load = build_site.load

    def load_with_person():
        pubs, people, docs, excluded, detected, listed = real_load()
        hit = False
        for f in docs["citizen"]["findings"]:
            if f["id"] == "F-CIT-NRV1-02":
                f["person_id"] = "cit_kyle_zeeman"
                hit = True
        assert hit, "F-CIT-NRV1-02 missing from citizen findings"
        return pubs, people, docs, excluded, detected, listed

    monkeypatch.setattr(build_site, "load", load_with_person)
    out = tmp_path / "_site"
    build_site.build(out)
    wpage = out / "w" / "cit_kyle_zeeman" / "index.html"
    assert wpage.is_file(), "expected a writer page once person_id is set"
    raw = text_of(wpage)
    h = visible_text(raw)
    assert "F-CIT-NRV1-02" in raw
    assert "Kyle Zeeman" in h
    assert "Scores not published" not in h
    assert "Scorecard by named actor" in raw
    assert 'data-level="person"' in raw
    assert 'data-flag="findings_only"' in raw


def test_finding_signed_score_is_the_finding_weight_not_a_mean(site):
    """The finding page Signed score is this finding's signed weight, not a mean."""
    out, _ = site
    page = out / "f" / "F-CIT-NRV1-02" / "index.html"
    assert page.is_file()
    raw = text_of(page)
    assert "<dt>Signed score</dt>" in raw
    assert "not a mean" in visible_text(raw)
    assert "signed weight" in visible_text(raw).lower()


def test_later_md_parks_next_outlets():
    text = (ROOT / "docs" / "LATER.md").read_text(encoding="utf-8")
    assert "Mail & Guardian" in text or "Mail &amp; Guardian" in text
    assert "IOL" in text
    assert "eNCA" in text and "SABC News" in text and "EWN" in text and "Newzroom Afrika" in text
    assert "mail_guardian" in text

def test_rfc_009_actor_counts_match_site_rollup():
    """RFC-CHG-MW-009 actor n/status must be generated from the same roll-up as the site."""
    rfc = (ROOT / "changes" / "RFC-CHG-MW-009.md").read_text(encoding="utf-8")
    _, _, docs, excluded, _, _ = build_site.load()
    for line in build_site.format_pilot_actor_rollup(docs, excluded):
        assert line in rfc, line
    # The recorded News24 counted figures must appear (paywalled findings excluded).
    assert "AfriForum n=10 scored" in rfc
    assert "Solidarity n=5 provisional" in rfc
    assert "DA n=3 findings-only" in rfc
    assert "Cyril Ramaphosa n=2 findings-only" in rfc


HEALTH_LINE_JS_SHA256 = "ba1cb11b73ed1d285520534cd0040ffcaf465cf7e31e70b2f980e3fc7f6d59a5"

LIMITED_JS_BAN = (
    "fetch(",
    "XMLHttpRequest",
    "WebSocket",
    "sendBeacon",
    "localStorage",
    "sessionStorage",
    "indexedDB",
    "document.cookie",
    "cookieStore",
    "import(",
)


def test_health_line_js_is_limited(site):
    """Exactly one self-hosted JS file; no network, cookies or storage; date visible with JS off."""
    out, _ = site
    js_files = sorted(p.relative_to(out).as_posix() for p in out.rglob("*.js") if p.is_file())
    assert js_files == ["assets/health-line.js"]
    js_bytes = (out / "assets" / "health-line.js").read_bytes()
    assert hashlib.sha256(js_bytes).hexdigest() == HEALTH_LINE_JS_SHA256
    js = js_bytes.decode("utf-8")
    for token in LIMITED_JS_BAN:
        assert token not in js, token
    assert "https://" not in js
    for path in pages(out):
        page = text_of(path)
        assert page.lower().count("<script") == 1, path
        assert "health-line.js" in page
        vis = visible_text(page)
        man = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
        from datetime import date as date_cls
        shown_date = man["data_date"]
        parts = path.relative_to(out).parts
        if parts and parts[0] == "trust":
            shown_date = man["trust"]["checked_on"]
            if len(parts) == 3:
                import trust_pages as trust_mod
                trust_outlets, trust_scores = trust_mod.load()
                oid = next(o["outlet_id"] for o in trust_outlets if o["slug"] == parts[1])
                shown_date = trust_mod.checked_date(trust_scores, {oid})
        day = date_cls.fromisoformat(shown_date)
        display = f"{day.day} {day.strftime('%B %Y')}"
        assert f"Data date: {display}" in vis, path
        assert "Data last refreshed" not in vis, path
        block = re.search(r'<p class="health-line"[^>]*>.*?</p>', page, flags=re.I | re.S)
        assert block, path
        time_tag = re.search(
            r'<time\b([^>]*)>(.*?)</time>', block.group(0), flags=re.I | re.S
        )
        assert time_tag, path
        attr = time_tag.group(1)
        dt = re.search(r'datetime="([^"]+)"', attr, flags=re.I)
        assert dt and re.fullmatch(r"\d{4}-\d{2}-\d{2}", dt.group(1)), (path, attr)
        assert dt.group(1) == shown_date, path
        stamp = html.unescape(re.sub(r"<[^>]+>", "", time_tag.group(2))).strip()
        assert stamp == display, (path, stamp)
        vis_block = visible_text(block.group(0))
        assert "00:00" not in vis_block
        assert "SAST" not in stamp
        assert f"{display}, 00:00 SAST" not in vis_block
        times = re.findall(r"<time\b[^>]*>(.*?)</time>", page, flags=re.I | re.S)
        assert times, path
        for other in times:
            other = html.unescape(re.sub(r"<[^>]+>", "", other)).strip()
            assert other, path
            if "SAST" in other:
                assert other in vis, (path, other)
    css = (out / "assets" / "style.css").read_text(encoding="utf-8")
    assert re.search(r"\.health-line\s*\{[^}]*display\s*:\s*none", css) is None


def test_method_page_states_weekly_monday_cadence(site):
    """Method page and banner state data-as-of date and weekly Monday morning SAST refresh (CHG-MW-037)."""
    import json
    from datetime import date as date_cls
    out, _ = site
    man = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert man["cadence_days"] == 7
    day = date_cls.fromisoformat(man["data_date"])
    display = f"{day.day} {day.strftime('%B %Y')}"
    method_vis = visible_text((out / "method" / "index.html").read_text(encoding="utf-8"))
    assert "Refresh cadence" in method_vis
    assert f"Data as of {display}." in method_vis
    assert "updated weekly, normally on Monday mornings (SAST)." in method_vis

def test_shared_draft_banner_element_on_every_page(site):
    out, _ = site
    for p in pages(out):
        h = text_of(p)
        banners = re.findall(r'<div class="draft" role="note">(.*?)</div>', h, flags=re.S)
        assert len(banners) == 1, p
        assert banners[0].startswith("<strong>DRAFT.</strong> This site is an unfinished draft and is not published. It is not indexed. Every fact carries a source and a label."), p
