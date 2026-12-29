"""Headline privacy regression tests (RFC-CHG-MW-022).

Headlines that identify a private person or a minor are replaced at the source with a short
anonymous summary. These tests fail if a withheld headline reappears in the data or in the
built site, if source-link text repeats the headline, or if a new headline matches a risky
pattern without a recorded human review.

The withheld text is never committed. tests/headline_withheld.sha256 holds only the article id,
category, length and sha256 of the normalised text (html-unescape, casefold, a-z0-9 only).
Owner privacy rule of 10 Dec 2026 (RFC-CHG-MW-030): privacy applies to what this site shows in its
own words. Publisher URLs stay in full, in data URL cells and as source-link hrefs; the visible link
text of a masked item is "Outlet, date". A withheld item's URL slug may appear only in URL cells and
hrefs, never in our own text or in visible page text.
An optional gitignored tests/headline_withheld.local.txt (one raw headline per line) adds a
direct text check on the box where the redaction was made.

Run: python -m pytest -q tests/test_headline_privacy.py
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

REGISTER = ROOT / "tests" / "headline_withheld.sha256"
REVIEWED = ROOT / "tests" / "headline_reviewed_ids.txt"
LOCAL = ROOT / "tests" / "headline_withheld.local.txt"

RISKY = re.compile(
    r"\b(\d{1,2}[- ]year[- ]old|toddler|baby|babies|infant|schoolgirl|schoolboy|learners?|pupils?|"
    r"girls?|boys?|child|children|kids?|teens?|teenagers?|minors?|students?|Grade|school|"
    r"victims?|murder(ed|s)?|kill(s|ed|ing)?|rape[ds]?|strangled|stabb?ed|shot|beaten|"
    r"assault(ed)?|abduct\w*|kidnap\w*|bod(y|ies)|autopsy|mortuary|dead|death|dies|died|"
    r"crash|hospital|sexual|molest\w*|traffick\w*|abus(e|ed|ing|es)|"
    r"wife|husband|girlfriend|boyfriend|ex|son|daughter|mother|"
    r"father|family|families|widow|arrest(ed)?|suspects?|accused|charged|charges)\b", re.I)
HARD = re.compile(r"\b\d{13}\b|(?<!\d)(?:\+27|0)[1-9]\d{8}(?!\d)|[\w.+-]+@[\w-]+\.[\w.-]+")


def norm(s):
    return re.sub(r"[^a-z0-9]", "", html.unescape(s).casefold())


def register():
    rows = []
    for line in REGISTER.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            i, cat, n, h = line.split()
            rows.append((i, cat, int(n), h))
    return rows


def hits(text, rows):
    """Ids of withheld headlines found anywhere inside text (windowed sha256 of normalised text)."""
    t = norm(text)
    found = set()
    for i, _cat, n, h in rows:
        if len(t) >= n and any(hashlib.sha256(t[k:k + n].encode()).hexdigest() == h
                               for k in range(len(t) - n + 1)):
            found.add(i)
    return found


def without_source_urls(text, urls):
    """Drop publisher article URLs (href and link text) so a slug is not treated as headline text."""
    for url in urls:
        if not url:
            continue
        esc = html.escape(url, quote=True)
        text = text.replace(esc, "")
        text = text.replace(url, "")
    text = re.sub(r"https?://\S+", "", text)
    return text


def walk(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)
    elif isinstance(o, str):
        yield o


def data_values():
    """Every string value in data/, except URL cells and fetch-path cells (see RFC)."""
    for p in sorted((ROOT / "data").rglob("*")):
        if p.suffix == ".json":
            vals = walk(json.loads(p.read_text(encoding="utf-8")))
        elif p.suffix == ".csv" and p.name != "neutral_random_candidates_v1.csv":
            with p.open(newline="", encoding="utf-8") as fh:
                vals = [v for row in csv.reader(fh) for v in row]
        else:
            continue
        for v in vals:
            if not v:
                continue
            # Owner rule of 10 Dec 2026 (rule 2): a source URL is kept, so URLs inside a cell are
            # removed before the scan; text before or after a URL in the same cell is still scanned.
            v = strip_urls(v)
            if v.strip() and not is_stored_path(v) and len(v) < 3000:
                yield p.name, v


def articles():
    for fn in build_site.FINDINGS_FILES.values():
        doc = json.loads((ROOT / "data" / fn).read_text(encoding="utf-8"))
        for a in doc.get("articles", []):
            yield a


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    out = tmp_path_factory.mktemp("site") / "_site"
    build_site.build(out)
    return out


def test_register_is_well_formed():
    rows = register()
    assert len(rows) >= 1
    assert all(cat in ("minor", "victim", "other") and len(h) == 64 for _i, cat, _n, h in rows)


def test_withheld_articles_have_anonymous_summaries():
    ids = {i for i, *_ in register()}
    flagged = {a["id"] for a in articles() if a.get("anonymised")}
    assert flagged == ids
    seen = set()
    for a in articles():
        if a["id"] in ids:
            seen.add(a["id"])
            h = (a.get("headline") or "").strip()
            assert h and not h.startswith(build_site.WITHHELD_PREFIX), a["id"]
            assert a.get("anonymised") is True
    assert seen == ids


def test_withheld_text_absent_from_data():
    rows = register()
    bad = [(f, sorted(hits(v, rows))) for f, v in data_values() if hits(v, rows)]
    assert not bad, f"withheld headline text found in data: {bad}"


def test_withheld_text_absent_from_built_site(site):
    rows = register()
    ids = {i for i, *_ in register()}
    urls = [a["url"] for a in articles() if a["id"] in ids]
    bad = []
    for p in sorted(site.rglob("*")):
        if p.is_file() and p.suffix in (".html", ".json", ".txt", ".css"):
            found = hits(without_source_urls(p.read_text(encoding="utf-8"), urls), rows)
            if found:
                bad.append((str(p.relative_to(site)), sorted(found)))
    assert not bad, f"withheld headline text found in built output: {bad}"


def _source_dd(html_text):
    start = html_text.split("<dt>Source</dt>", 1)[1]
    return re.split(r"<dt>|</dl>", start, maxsplit=1)[0]


def test_withheld_item_pages_have_neutral_source_link(site):
    """Rendered withheld pages show 'Outlet, date' as link text and keep the full publisher href."""
    pubs = {r["id"]: r for r in build_site.read_csv("publications.csv")}
    by_id = {a["id"]: a for a in articles()}
    ids = [i for i, *_ in register()]
    rendered = []
    for i in ids:
        page = site / "a" / i / "index.html"
        if not page.exists():  # article not rendered (for example paywall-excluded)
            continue
        rendered.append(i)
        a = by_id[i]
        h = page.read_text(encoding="utf-8")
        assert build_site.WITHHELD_PREFIX not in h
        assert "Source link withheld" not in h
        h1 = html.unescape(re.search(r"<h1>(.*?)</h1>", h, re.S).group(1))
        assert h1 == a["headline"], i
        pub_name = pubs[a["publication_id"]]["name"]
        expected = build_site.outlet_date_label(pub_name, a.get("published_at_sast") or a.get("published_at"))
        src = _source_dd(h)
        url = a["url"]
        esc = html.escape(url, quote=True)
        m = re.search(
            r'<dd><a href="([^"]+)" rel="nofollow noopener">(.*?)</a></dd>',
            src, re.S,
        )
        assert m and m.group(1) == esc, i
        label = html.unescape(m.group(2))
        assert label == expected, (i, label, expected)
        assert url not in label and "http" not in label.lower()
    assert len(rendered) == 7, rendered


def test_every_page_noindex_and_robots(site):
    assert (site / "robots.txt").read_text() == "User-agent: *\nDisallow: /\n"
    for p in site.rglob("*.html"):
        assert '<meta name="robots" content="noindex, nofollow">' in p.read_text(encoding="utf-8"), p


def test_new_risky_headlines_need_review():
    reviewed = {l.strip() for l in REVIEWED.read_text(encoding="utf-8").splitlines()
                if l.strip() and not l.startswith("#")}
    bad = []
    for a in articles():
        h = html.unescape(a.get("headline") or a.get("title") or "")
        if a.get("anonymised") or h.startswith(build_site.WITHHELD_PREFIX):
            continue
        if HARD.search(h):
            bad.append((a["id"], "hard pattern"))
        elif RISKY.search(h) and a["id"] not in reviewed:
            bad.append((a["id"], "risky wording, not yet reviewed"))
    assert not bad, f"headlines need a privacy check by a person (withhold, or list the id in {REVIEWED.name}): {bad}"


@pytest.mark.skipif(not LOCAL.exists(), reason="local raw patterns file not present")
def test_raw_withheld_text_absent_from_tree_and_build(site):
    pats = [html.unescape(l.strip()).casefold() for l in LOCAL.read_text(encoding="utf-8").splitlines() if l.strip()]
    roots = [ROOT / d for d in ("data", "docs", "changes", "scripts", "site", "tests")] + [site]
    bad = []
    for r in roots:
        for p in r.rglob("*"):
            if not p.is_file() or p == LOCAL or p.suffix in (".pyc",) or p.name.startswith("neutral_random_candidates"):
                continue
            t = html.unescape(p.read_text(encoding="utf-8", errors="ignore")).casefold()
            bad += [(str(p), i) for i, pat in enumerate(pats) if pat in t]
    assert not bad, bad


def withheld_slugs():
    """Map article id -> last path segment of its outlet URL (the slug that spells the headline)."""
    from urllib.parse import urlparse
    out = {}
    ids = {i for i, *_ in register()}
    for a in articles():
        if a["id"] in ids:
            path = urlparse(a["url"]).path.rstrip("/")
            slug = path.split("/")[-1]
            if slug:
                out[a["id"]] = slug
    return out


def iter_field_strings(obj, field=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from iter_field_strings(v, k)
    elif isinstance(obj, list):
        for v in obj:
            yield from iter_field_strings(v, field)
    elif isinstance(obj, str) and obj:
        yield field, obj


def test_every_anonymised_article_has_a_register_row():
    """An anonymised article in the data or the frozen fixture must have a sha256 register row."""
    ids = {i for i, *_ in register()}
    missing = []
    for a in articles():
        if a.get("anonymised") and a["id"] not in ids:
            missing.append(("articles", a["id"]))
    frozen = json.loads((ROOT / "tests" / "frozen_articles_v008.json").read_text(encoding="utf-8"))
    for row in frozen:
        if row["id"] in ids or row.get("anonymised"):
            if row["id"] not in ids:
                missing.append(("frozen_articles_v008.json", row["id"]))
    assert not missing, f"anonymised article without a register row: {missing}"


URL_FIELDS = frozenset({"url", "source_url", "original_url", "final_url", "text_relpath"})
URL_IN_TEXT_RE = re.compile(r"https?://\S+")
STORED_PATH_RE = re.compile(r"fetched_articles/\S+")


def strip_urls(text):
    """Remove http(s) URLs so a slug inside a source URL is not treated as our own text (rule 2)."""
    return URL_IN_TEXT_RE.sub(" ", text)


def is_stored_path(value):
    return STORED_PATH_RE.fullmatch(value.strip()) is not None


def _is_locator(field, value):
    """URL cells and stored-text paths keep the full source (rule 2). Only a cell that is wholly a
    URL or path is a locator; a cell that starts with a URL and goes on is scanned after stripping."""
    v = value.strip()
    if STORED_PATH_RE.fullmatch(v) or URL_IN_TEXT_RE.fullmatch(v):
        return True
    return field in URL_FIELDS and not re.search(r"\s", v)


def test_withheld_slugs_only_in_url_cells_and_hrefs(site):
    """Owner rule of 10 Dec 2026: a withheld item's full URL is kept, so its slug may sit in a URL cell
    of data/ and in a source-link href on the site. It must not appear in our own text: any other data
    cell, any other tracked file (docs, RFCs, tests, scripts), or visible page text."""
    import subprocess
    slugs = withheld_slugs()
    assert slugs, "expected withheld articles with URLs"
    bad = []
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT, text=True).split("\x00")
    for rel in tracked:
        path = ROOT / rel
        if not rel or not path.is_file():
            continue
        if path.suffix == ".json" and rel.startswith("data/"):
            cells = list(iter_field_strings(json.loads(path.read_text(encoding="utf-8"))))
        elif path.suffix == ".csv" and rel.startswith("data/"):
            with path.open(newline="", encoding="utf-8") as fh:
                cells = [(k, v) for row in csv.DictReader(fh) for k, v in row.items() if v]
        else:
            text = re.sub(r"https?://\S+", " ", path.read_text(encoding="utf-8", errors="ignore"))
            bad += [(rel, "(file text)", i) for i, slug in slugs.items() if slug in text]
            continue
        for field, value in cells:
            own = value if _is_locator(field, value) else strip_urls(value)
            for i, slug in slugs.items():
                if slug in own and not _is_locator(field, value):
                    bad.append((rel, field, i))
    for p in site.rglob("*"):
        if p.is_file():
            text = re.sub(r'\b(href|src)="[^"]*"', " ", p.read_text(encoding="utf-8", errors="ignore"))
            bad += [(str(p.relative_to(site)), "visible page text", i) for i, slug in slugs.items() if slug in text]
    assert not bad, f"withheld-article slug outside URL cells and hrefs (path, field, article id): {bad}"


def _words(s):
    return re.findall(r"[a-z0-9]+", html.unescape(s).casefold())


def _trigrams(s):
    w = _words(s)
    return {tuple(w[i:i + 3]) for i in range(len(w) - 2)}


def _link_texts(html_text):
    return [html.unescape(m) for m in re.findall(r"<a\b[^>]*>(.*?)</a>", html_text, re.S | re.I)]


SCHOOL_TOKEN = re.compile(
    r"\b(school|schools|college|colleges|gymnasium|ho[eë]rskool|laerskool|"
    r"preparatory|academy|academies)\b",
    re.I,
)


@pytest.mark.skipif(not LOCAL.exists(), reason="local raw patterns file not present")
def test_rendered_link_text_does_not_repeat_withheld_headlines(site):
    """No visible link text may contain three or more consecutive words from a withheld headline."""
    originals = [l.strip() for l in LOCAL.read_text(encoding="utf-8").splitlines() if l.strip()]
    # Local lines must match the committed sha256 register (original text is not committed).
    rows = register()
    by_hash = {h: (i, n) for i, _c, n, h in rows}
    matched = set()
    for orig in originals:
        digest = hashlib.sha256(norm(orig).encode()).hexdigest()
        assert digest in by_hash, "local withheld line is not in the sha256 register"
        i, n = by_hash[digest]
        assert len(norm(orig)) == n
        matched.add(i)
    assert matched == {i for i, *_ in rows}
    banned = set()
    for orig in originals:
        banned |= _trigrams(orig)
    bad = []
    for p in site.rglob("*.html"):
        for text in _link_texts(p.read_text(encoding="utf-8")):
            hit = _trigrams(text) & banned
            if hit:
                bad.append((str(p.relative_to(site)), sorted(" ".join(x) for x in hit)[:3]))
    assert not bad, f"link text repeats a withheld headline trigram: {bad}"


def test_anonymous_summaries_have_no_denylisted_name_or_school_token():
    """Summaries may use age or crime type, but not a name, school or denylisted token."""
    ids = {i for i, *_ in register()}
    denylist = []
    names = ROOT / "tests" / "private_names.local.txt"
    if names.exists():
        denylist = [l.strip() for l in names.read_text(encoding="utf-8").splitlines()
                    if l.strip() and not l.startswith("#")]
    bad = []
    for a in articles():
        if a["id"] not in ids:
            continue
        h = a.get("headline") or ""
        if SCHOOL_TOKEN.search(h):
            bad.append((a["id"], "school token"))
        for term in denylist:
            if term.lower() in h.lower():
                bad.append((a["id"], "denylisted token"))
                break
    assert not bad, f"anonymous summary contains a blocked token: {bad}"


STOPWORDS = frozenset({
    "a", "an", "as", "and", "the", "of", "to", "in", "for", "was", "by", "is", "on",
    "at", "or", "from", "with", "after", "over",
})


def _url_slug(url):
    from urllib.parse import urlparse
    return urlparse(url).path.rstrip("/").split("/")[-1]


def _slug_distinctive_words(url):
    """Tokens from a publisher URL path, minus a trailing article-id and stopwords.

    Used at test time against data already in the tree; the tokens are not committed
    as a separate list.
    """
    slug = _url_slug(url)
    core = re.sub(r"-?\d{8}-\d+$", "", slug)
    return [w for w in core.split("-") if w and w.casefold() not in STOPWORDS and len(w) > 2]


def test_only_the_child_item_has_the_child_slug_flag():
    flagged = [a["id"] for a in articles() if a.get("child_identifying_slug")]
    assert flagged == ["A-N24-NRV1-2026W32-1"]


def test_source_cell_always_links_to_the_full_url():
    """Owner rule of 10 Dec 2026: no attribution-only (unlinked) source; masked text keeps the href."""
    url = "https://example.com/news/some-private-person-named-in-slug-20261123-0001/"
    out = build_site.source_cell(url, "News24, 23 Nov 2026")
    assert f'href="{html.escape(url, quote=True)}"' in out
    assert ">News24, 23 Nov 2026</a>" in out and "some-private" not in out.split(">", 1)[1]
    assert build_site.source_cell(url).count(url) == 2  # unmasked: the URL is both href and text
    assert not hasattr(build_site, "source_is_attribution_only")
    assert not hasattr(build_site, "CHILD_SLUG_HREF_ALLOWLIST")


def test_masked_items_keep_full_href_with_outlet_date_text(site):
    """Every rendered masked item (anonymised, child-identifying slug, or link_text_masked) shows
    'Outlet, D Mon YYYY' as link text, and its href is the full publisher URL. The slug never
    appears in visible text on that page."""
    pubs = {r["id"]: r for r in build_site.read_csv("publications.csv")}
    seen = 0
    for a in articles():
        if not build_site.link_text_is_masked(a):
            continue
        page = site / "a" / a["id"] / "index.html"
        if not page.exists():
            continue
        seen += 1
        h = page.read_text(encoding="utf-8")
        src = _source_dd(h)
        m = re.search(r'<a href="([^"]+)" rel="nofollow noopener">(.*?)</a>', src, re.S)
        assert m, a["id"]
        assert html.unescape(m.group(1)) == a["url"], a["id"]
        expected = build_site.outlet_date_label(pubs[a["publication_id"]]["name"],
                                                a.get("published_at_sast") or a.get("published_at"))
        assert html.unescape(m.group(2)) == expected, a["id"]
        visible = re.sub(r'\b(href|src)="[^"]*"', " ", h)
        assert _url_slug(a["url"]) not in visible, a["id"]
    assert seen >= 7


def test_child_identifying_item_is_masked_not_unlinked(site):
    for a in articles():
        if a.get("child_identifying_slug"):
            assert build_site.link_text_is_masked(a)
            page = site / "a" / a["id"] / "index.html"
            if page.exists():
                assert 'href="' + html.escape(a["url"], quote=True) + '"' in _source_dd(page.read_text(encoding="utf-8"))
