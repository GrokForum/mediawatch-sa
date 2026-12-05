"""Headline privacy regression tests (RFC-CHG-MW-022).

Headlines that identify a private person or a minor are withheld at the source. These tests
fail if a withheld headline reappears in the data or in the built site, or if a new headline
matches a risky pattern without a recorded human review.

The withheld text is never committed. tests/headline_withheld.sha256 holds only the article id,
category, length and sha256 of the normalised text (html-unescape, casefold, a-z0-9 only).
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
SLUG_ALLOWLIST = ROOT / "tests" / "headline_slug_allowlist.txt"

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
            if v and not v.startswith(("http", "fetched_articles/")) and len(v) < 3000:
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


def test_withheld_articles_carry_the_placeholder():
    ids = {i for i, *_ in register()}
    seen = set()
    for a in articles():
        if a["id"] in ids:
            seen.add(a["id"])
            assert a["headline"].startswith(build_site.WITHHELD_PREFIX), a["id"]
    assert seen == ids


def test_withheld_text_absent_from_data():
    rows = register()
    bad = [(f, sorted(hits(v, rows))) for f, v in data_values() if hits(v, rows)]
    assert not bad, f"withheld headline text found in data: {bad}"


def test_withheld_text_absent_from_built_site(site):
    rows = register()
    urls = [a["url"] for a in articles() if str(a.get("headline") or "").startswith(build_site.WITHHELD_PREFIX)]
    bad = []
    for p in sorted(site.rglob("*")):
        if p.is_file() and p.suffix in (".html", ".json", ".txt", ".css"):
            found = hits(without_source_urls(p.read_text(encoding="utf-8"), urls), rows)
            if found:
                bad.append((str(p.relative_to(site)), sorted(found)))
    assert not bad, f"withheld headline text found in built output: {bad}"


def test_withheld_item_pages_keep_source_link(site):
    """Rendered withheld article pages keep the publisher source link; the headline stays withheld."""
    by_id = {a["id"]: a for a in articles()}
    ids = [i for i, *_ in register()]
    rendered = []
    for i in ids:
        page = site / "a" / i / "index.html"
        if not page.exists():  # article not rendered (for example paywall-excluded)
            continue
        rendered.append(i)
        h = page.read_text(encoding="utf-8")
        assert build_site.WITHHELD_PREFIX in h
        assert "Source link withheld" not in h
        h1 = re.search(r"<h1>(.*?)</h1>", h, re.S).group(1)
        assert h1.startswith(build_site.WITHHELD_PREFIX), i
        url = by_id[i]["url"]
        esc = html.escape(url, quote=True)
        href = re.search(r'<dt>Source</dt>\s*<dd><a href="([^"]+)" rel="nofollow noopener">', h)
        assert href and href.group(1) == esc, i
        assert f'href="{esc}"' in h and f">{esc}</a>" in h
    assert len(rendered) == 6, rendered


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
        if h.startswith(build_site.WITHHELD_PREFIX):
            continue
        if HARD.search(h):
            bad.append((a["id"], "hard pattern"))
        elif RISKY.search(h) and a["id"] not in reviewed:
            bad.append((a["id"], "risky wording, not yet reviewed"))
    assert not bad, f"headlines need a human privacy review (withhold, or list the id in {REVIEWED.name}): {bad}"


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


def slug_allowlist():
    """Set of (relative path, field name) cells allowed to hold a withheld article URL slug."""
    out = set()
    for line in SLUG_ALLOWLIST.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            path, field = line.split("\t")
            out.add((path, field))
    return out


def withheld_slugs():
    """Map article id -> last path segment of its outlet URL (the slug that spells the headline)."""
    from urllib.parse import urlparse
    out = {}
    for a in articles():
        if str(a.get("headline") or "").startswith(build_site.WITHHELD_PREFIX):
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


def test_every_placeholder_has_a_register_row():
    """A placeholder in the data or the frozen fixture must have a sha256 register row (B2)."""
    ids = {i for i, *_ in register()}
    missing = []
    for a in articles():
        if str(a.get("headline") or "").startswith(build_site.WITHHELD_PREFIX) and a["id"] not in ids:
            missing.append(("articles", a["id"]))
    frozen = json.loads((ROOT / "tests" / "frozen_articles_v008.json").read_text(encoding="utf-8"))
    for row in frozen:
        if str(row.get("headline") or "").startswith(build_site.WITHHELD_PREFIX) and row["id"] not in ids:
            missing.append(("frozen_articles_v008.json", row["id"]))
    assert not missing, f"placeholder without a register row: {missing}"


def test_withheld_slugs_only_in_allowlisted_cells(site):
    """Withheld-article URL slugs may appear only in known sampling/URL cells, or as the
    rendered source-link href (and matching link text) on the built site (owner decision,
    5 Dec 2026)."""
    allowed = slug_allowlist()
    slugs = withheld_slugs()
    assert slugs, "expected withheld articles with URLs"
    by_id = {a["id"]: a for a in articles()}
    bad = []
    # Walk every tracked file so a slug cannot land in docs, tests (other than the allowlist) or scripts.
    import subprocess
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT, text=True).split("\x00")
    for rel in tracked:
        if not rel:
            continue
        path = ROOT / rel
        if not path.is_file():
            continue
        if rel == SLUG_ALLOWLIST.relative_to(ROOT).as_posix():
            continue
        if path.suffix == ".json":
            cells = list(iter_field_strings(json.loads(path.read_text(encoding="utf-8"))))
        elif path.suffix == ".csv":
            with path.open(newline="", encoding="utf-8") as fh:
                reader = csv.DictReader(fh)
                cells = [(k, v) for row in reader for k, v in row.items() if v]
        else:
            text = path.read_text(encoding="utf-8", errors="ignore")
            for i, slug in slugs.items():
                if slug in text:
                    bad.append((rel, "(file text)", i))
            continue
        for field, value in cells:
            for i, slug in slugs.items():
                if slug in value and (rel, field) not in allowed:
                    bad.append((rel, field, i))
    urls = [by_id[i]["url"] for i in slugs]
    for p in site.rglob("*"):
        if not p.is_file():
            continue
        text = without_source_urls(p.read_text(encoding="utf-8", errors="ignore"), urls)
        rel = str(p.relative_to(site))
        for i, slug in slugs.items():
            if slug in text:
                bad.append((rel, "built output outside source href", i))
    assert not bad, f"withheld-article slug outside the allowlist (path, field, article id): {bad}"
