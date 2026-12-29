#!/usr/bin/env python3
"""Fetch drawn (and replacement) article HTML with TLS verification on.

Paywalled, 404, or non-article URLs are replaced with the next unused URL
from the same outlet-week stratum in the original sort order. Certificate
and TLS errors are logged to data/collector_errors.csv and the run continues.
Bodies are written under data/fetched_articles/ (gitignored). The committed
output is a fetch-status table without article bodies.
"""

from __future__ import annotations

import argparse
import html as html_lib
import csv
import json
import re
import sys
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "scripts"))
import collect
import sample_neutral_random as sampler

UA = collect.DEFAULT_UA
FETCHED = DATA / "fetched_articles" / "neutral_random_v1"  # v1 default; main() uses the rule's algorithm_id
# 010 phase-2 trio status; a bare run must not overwrite the 009 pilot table.
DEFAULT_OUT = DATA / "sampling" / "neutral_random_v1_fetch_status_phase2.csv"

STATUS_FIELDS = [
    "algorithm_id",
    "seed",
    "outlet_id",
    "iso_week",
    "draw_index",
    "url",
    "original_url",
    "replacement_depth",
    "http_status",
    "final_url",
    "access",
    "headline",
    "byline",
    "published_at",
    "date_source",
    "body_chars",
    "fetch_error",
    "status",
    "fetched_at_sast",
    "text_relpath",
    "visible_scope",
]


class HTMLText(HTMLParser):
    SKIP = {"script", "style", "noscript", "svg", "template", "nav", "footer", "form"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title_parts: list[str] = []
        self._in_title = False
        self._skip = 0
        self._body_depth = 0
        self.body_parts: list[str] = []
        self.byline_parts: list[str] = []
        self._in_byline = 0
        self.og: dict[str, str] = {}
        self._current_meta: dict[str, str] = {}

    def handle_starttag(self, tag, attrs):
        attrs = {k.lower(): (v or "") for k, v in attrs}
        if tag == "title":
            self._in_title = True
        if tag in self.SKIP:
            self._skip += 1
            return
        if self._skip:
            return
        if tag == "meta":
            key = (attrs.get("property") or attrs.get("name") or "").lower()
            if key and attrs.get("content"):
                self.og[key] = attrs["content"]
        cls = attrs.get("class", "").lower()
        if any(s in cls for s in ("article__author", "js-article-byline", "author-name", "entry-author", "byline")):
            self._in_byline += 1
        if tag in {"article"} or any(
            s in cls
            for s in (
                "entry-content",
                "article__body",
                "article__content",
                "article-content",
                "post-content",
                "story-body",
                "td-post-content",
            )
        ):
            self._body_depth += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag in self.SKIP and self._skip:
            self._skip -= 1
            return
        if self._in_byline and tag in {"div", "span", "p", "a", "time", "h4", "h5"}:
            self._in_byline = max(0, self._in_byline - 1)
        if self._body_depth and tag in {"article", "div", "section"}:
            # conservative: only decrement on likely wrappers; keep text flowing
            pass

    def handle_data(self, data):
        if self._in_title:
            self.title_parts.append(data)
        if self._skip:
            return
        text = " ".join(data.split())
        if not text:
            return
        if self._in_byline:
            self.byline_parts.append(text)
        if self._body_depth:
            self.body_parts.append(text)


def visible_text(html: str) -> tuple[str, str, str, dict]:
    p = HTMLText()
    try:
        p.feed(html)
        p.close()
    except Exception:
        pass
    title = " ".join(" ".join(p.title_parts).split())
    byline = " ".join(" ".join(p.byline_parts).split())
    body = " ".join(p.body_parts)
    body = re.sub(r"\s+", " ", body).strip()
    return title, byline, body, p.og


def jsonld_articles(html: str) -> list[dict]:
    out = []
    for m in re.finditer(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        html,
        re.S | re.I,
    ):
        raw = m.group(1).strip()
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            continue
        stack = [data]
        while stack:
            o = stack.pop()
            if isinstance(o, dict):
                typ = o.get("@type")
                types = typ if isinstance(typ, list) else [typ]
                types = [t for t in types if t]
                if any(t in {"NewsArticle", "Article", "ReportageNewsArticle", "OpinionNewsArticle"} for t in types) or o.get("articleBody") or "isAccessibleForFree" in o:
                    out.append(o)
                stack.extend(o.values())
            elif isinstance(o, list):
                stack.extend(o)
    return out


def is_free_access(html: str, body: str, final_url: str) -> tuple[str, str]:
    """Return (access, reason). access is full_text_curl or paywalled or not_article."""
    path = (urlparse(final_url).path or "").lower()
    if any(s in path for s in ("/tag/", "/author/", "/category/", "/page/", "/shop/", "/product")):
        return "not_article", "path looks like a taxonomy or shop page"
    if path.strip("/") == "":
        return "not_article", "site home page, not an article"
    ld = jsonld_articles(html)
    free_flags = []
    ld_body = 0
    for o in ld:
        if "isAccessibleForFree" in o:
            val = o.get("isAccessibleForFree")
            if isinstance(val, bool):
                free_flags.append(val)
            elif isinstance(val, str):
                free_flags.append(val.strip().lower() == "true")
        if o.get("articleBody"):
            ld_body = max(ld_body, len(o["articleBody"]))
    # Schema.org may also set a hasPart element flag; prefer the top-level
    # NewsArticle.isAccessibleForFree when present.
    if free_flags and not any(free_flags):
        return "paywalled", "JSON-LD isAccessibleForFree=false"
    if re.search(r'isAccessibleForFree["\s:=]+false', html, re.I) and not any(free_flags):
        return "paywalled", "isAccessibleForFree token is false"
    # News24 (Arc, from late 2026) marks premium pages in its page data with
    # "paywall_access":"locked"; the served HTML then holds only a teaser and page chrome.
    if re.search(r'"paywall_access"\s*:\s*"locked"', html):
        return "paywalled", "page data paywall_access=locked"
    text_len = max(len(body), ld_body)
    low = html.lower()
    if text_len < 500 and any(
        s in low
        for s in (
            "subscribe to read",
            "subscribers only",
            "become a subscriber",
            "this article is for subscribers",
            "article__body--locked",
        )
    ):
        return "paywalled", f"short body ({text_len} chars) with subscribe/lock markers"
    if text_len < 400:
        return "too_short", f"extracted body only {text_len} characters"
    return "full_text_curl", f"extracted {text_len} characters"


def _clean(text: str) -> str:
    return " ".join(html_lib.unescape(re.sub(r"<[^>]+>", " ", text or "")).split())


_VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
_CLOSES_P = {
    "address", "article", "aside", "blockquote", "details", "div", "dl", "fieldset", "figcaption",
    "figure", "footer", "form", "h1", "h2", "h3", "h4", "h5", "h6", "header", "hr", "main", "nav",
    "ol", "p", "pre", "section", "table", "ul",
}
# Exact class tokens that name content reserved for subscribers or otherwise locked.
# Generic words such as "premium", "paywall" and "hidden" are not included: they also mark
# labels, subscription notices, whole-page states or responsive layouts that contain teasers.
LOCKED_CONTENT_CLASSES = {
    "article__body--locked",   # already recognised by is_free_access()
    "article-locked",
    "locked-content",
    "paywall-locked",
    "paywalled-content",
    "paywall-content",
    "paywall__content",
    "premium-only-content",
    "subscribers-only",
    "subscriber-only",
    "subscribers-only-content",
}


def _hidden_element(raw_attrs) -> bool:
    for key, value in raw_attrs:
        key = key.lower()
        value = (value or "").strip()
        if key == "hidden":
            return True
        if key == "aria-hidden" and value.lower() == "true":
            return True
        if key == "style":
            style = re.sub(r"/\*.*?\*/", "", value, flags=re.S)
            if re.search(r"(?:^|;)\s*(?:display\s*:\s*none|visibility\s*:\s*(?:hidden|collapse))\s*(?:!\s*important\s*)?(?:;|$)",
                         style, re.I):
                return True
        if key == "class" and any(c.lower() in LOCKED_CONTENT_CLASSES for c in value.split()):
            return True
    return False


class _HiddenContent(HTMLParser):
    """Locate elements, including hidden ancestors, that a non-subscriber does not see."""

    def __init__(self, source: str) -> None:
        super().__init__(convert_charrefs=False)
        self.source = source
        self.line_starts = [0]
        for m in re.finditer("\n", source):
            self.line_starts.append(m.end())
        self.stack: list[tuple[str, int, bool]] = []
        self.ranges: list[tuple[int, int]] = []
        self.hidden_start: int | None = None

    def _offset(self) -> int:
        line, col = self.getpos()
        return self.line_starts[line - 1] + col

    def _close(self, index: int, end: int) -> None:
        closed = self.stack[index:]
        del self.stack[index:]
        if self.hidden_start is not None and any(h for _, _, h in closed):
            if not any(h for _, _, h in self.stack):
                self.ranges.append((self.hidden_start, end))
                self.hidden_start = None

    def _auto_close_p(self, tag: str, pos: int) -> None:
        if tag in _CLOSES_P and self.stack:
            # A new block element implicitly closes an open paragraph.
            for i in range(len(self.stack) - 1, -1, -1):
                t = self.stack[i][0]
                if t == "p":
                    self._close(i, pos)
                    break
                if t in _CLOSES_P or t in {"li", "td", "th", "body"}:
                    break

    def handle_starttag(self, tag, attrs):
        pos = self._offset()
        self._auto_close_p(tag, pos)
        hidden = _hidden_element(attrs)
        if tag in _VOID_TAGS:
            if hidden and self.hidden_start is None:
                start_text = self.get_starttag_text() or ""
                self.ranges.append((pos, pos + len(start_text)))
            return
        self.stack.append((tag, pos, hidden))
        if hidden and self.hidden_start is None:
            self.hidden_start = pos

    def handle_startendtag(self, tag, attrs):
        # In HTML, a trailing slash does not close non-void elements; browsers still read
        # the following content as inside them.
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        pos = self._offset()
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                end = self.source.find(">", pos)
                self._close(i, len(self.source) if end < 0 else end + 1)
                return


def remove_hidden_content(source: str) -> str:
    parser = _HiddenContent(source)
    parser.feed(source)
    parser.close()
    if parser.hidden_start is not None:
        # Unclosed hidden element: drop the remainder rather than risk keeping hidden text.
        parser.ranges.append((parser.hidden_start, len(source)))
    out = []
    last = 0
    for start, end in sorted(parser.ranges):
        if start > last:
            out.append(source[last:start])
        out.append(" ")
        last = max(last, end)
    out.append(source[last:])
    return "".join(out)


def visible_portion(html: str) -> dict:
    """What a non-subscriber sees on a locked page without logging in (owner rule, 10 Dec 2026).

    Only text the served page shows or publishes to the public: the headline (h1), the free
    summary (meta / social-card description), visible image captions and alt text, and any
    free teaser paragraphs rendered in the article body element. Hidden page data, JSON-LD
    articleBody, caches and archives are never read. Returns empty strings when nothing is shown.
    """
    stripped = re.sub(r"<(script|style|noscript|template)\b.*?</\1>", " ", html, flags=re.S | re.I)
    # Remove hidden elements and locked containers before reading any part of the free portion.
    stripped = remove_hidden_content(stripped)
    h1 = re.search(r"<h1\b[^>]*>(.*?)</h1>", stripped, re.S | re.I)
    headline = _clean(h1.group(1)) if h1 else ""
    og = {}
    for m in re.finditer(r"<meta\b[^>]*>", stripped, re.I):
        tag = m.group(0)
        key = re.search(r'(?:property|name)=["\']([^"\']+)["\']', tag, re.I)
        val = re.search(r'content=["\']([^"\']*)["\']', tag, re.I)
        if key and val:
            og.setdefault(key.group(1).lower(), html_lib.unescape(val.group(1)).strip())
    standfirst = og.get("og:description") or og.get("description") or og.get("twitter:description") or ""
    captions = []
    for m in re.finditer(r"<figcaption\b[^>]*>(.*?)</figcaption>", stripped, re.S | re.I):
        c = _clean(m.group(1))
        if c and c not in captions:
            captions.append(c)
    alt = og.get("og:image:alt") or og.get("twitter:image:alt") or ""
    if alt and alt not in captions:
        captions.append(alt)
    paras = []
    for m in re.finditer(r'<article\b[^>]*class="[^"]*b-article-body[^"]*"[^>]*>(.*?)</article>', stripped, re.S | re.I):
        for pm in re.finditer(r"<p\b[^>]*>(.*?)</p>", m.group(1), re.S | re.I):
            t = _clean(pm.group(1))
            if t:
                paras.append(t)
    return {"headline": headline or og.get("og:title", ""), "standfirst": standfirst,
            "captions": captions, "free_paragraphs": paras}


def outlet_visible_scopes(config_path=None) -> dict:
    """Outlet id -> configured visible_scope from data/collectors.json (CHG-MW-039)."""
    cfg = json.loads(Path(config_path or (DATA / "collectors.json")).read_text(encoding="utf-8"))
    return {oid: (o.get("visible_scope") or "") for oid, o in cfg.get("outlets", {}).items()}


def portion_text(portion: dict) -> str:
    return "\n".join(
        [portion["headline"], portion["standfirst"], *portion["captions"], *portion["free_paragraphs"]]
    ).strip("\n")


def enforce_outlet_scope(result: dict, html: str, outlet_scope: str, detected_access: str | None = None) -> dict:
    """Apply the outlet's configured visible_scope (CHG-MW-039).

    For an outlet configured visible_scope=free_portion (mostly paywalled outlets sampled on the
    free portion only), the full body is never kept, even when no paywall marker is detected:
    only the headline, standfirst, captions and free teaser paragraphs that visible_portion()
    reads are kept; the extracted body and any JSON-LD articleBody are discarded; the raw HTML
    is not kept for storage; and the row is marked visible_scope=free_portion. A page with no
    readable free portion is recorded as paywalled and nothing is stored.
    Other outlets keep the existing classification, with visible_scope recorded.
    """
    if outlet_scope == "free_portion":
        if result.get("status") in ("error", "not_article"):
            result["visible_scope"] = ""
            result["body"] = ""
            result["body_chars"] = 0
            result["html"] = ""
            return result
        portion = visible_portion(html)
        # Use the access originally detected by is_free_access(): a marked locked page may
        # already have had result["access"] changed to free_portion by the generic classifier.
        page_access = detected_access if detected_access is not None else result.get("access")
        if page_access != "paywalled":
            # No paywall marker was detected, so the paragraphs rendered in the article body
            # may be the full article. Keep only the headline, standfirst and captions
            # (the summary a non-subscriber is shown), never those paragraphs.
            portion = dict(portion, free_paragraphs=[])
        result["visible_scope"] = "free_portion"
        result["html"] = ""
        result["portion"] = portion
        if portion_is_readable(portion):
            result["access"] = "free_portion"
            result["status"] = "free_portion"
            result["headline"] = portion["headline"] or result.get("headline") or ""
            result["body"] = portion_text(portion)
            note = "outlet visible_scope=free_portion: only the free portion is kept"
            result["fetch_error"] = f"{result['fetch_error']}; {note}" if result.get("fetch_error") else note
        else:
            result["access"] = "paywalled"
            result["status"] = "paywalled"
            result["body"] = ""
            result["fetch_error"] = "outlet visible_scope=free_portion; no readable free portion"
        result["body_chars"] = len(result["body"])
        return result
    if result.get("status") == "free_portion":
        result["visible_scope"] = "free_portion"
    elif result.get("status") == "fetched":
        result["visible_scope"] = "full_text"
    else:
        result["visible_scope"] = ""
    return result


def portion_is_readable(portion: dict) -> bool:
    """A locked page is codable only if the free summary or free paragraphs say something."""
    return len(portion.get("standfirst", "")) >= 40 or sum(len(p) for p in portion.get("free_paragraphs", [])) >= 40


def headline_of(html: str, title: str, og: dict, fallback: str = "") -> str:
    for o in jsonld_articles(html):
        if o.get("headline"):
            return str(o["headline"]).strip()
    if og.get("og:title"):
        return og["og:title"].strip()
    t = re.sub(r"\s+[–—|-]\s+(News24|Daily Investor|Newsday|Daily Maverick|GroundUp|The Citizen)\s*$", "", title, flags=re.I)
    return (t or fallback or title).strip()


def byline_of(html: str, byline: str, og: dict) -> str:
    for o in jsonld_articles(html):
        author = o.get("author")
        names = []
        for a in author if isinstance(author, list) else [author]:
            if isinstance(a, dict) and a.get("name"):
                names.append(str(a["name"]).strip())
            elif isinstance(a, str):
                names.append(a.strip())
        if names:
            return ", ".join(names)
    if og.get("author"):
        return og["author"].strip()
    # tidy raw byline
    b = re.sub(r"\s+", " ", byline or "").strip()
    b = re.sub(r"^(By|Written by)\s+", "", b, flags=re.I)
    return b[:200]


def published_of(html: str, fallback: str) -> str:
    for o in jsonld_articles(html):
        raw = o.get("datePublished") or o.get("dateCreated")
        if raw:
            parsed = collect.parse_any_date(str(raw))
            if parsed:
                return parsed.astimezone(collect.SAST).strftime("%Y-%m-%dT%H:%M:%S%z")
    parsed = collect.parse_any_date(fallback) if fallback else None
    return parsed.astimezone(collect.SAST).strftime("%Y-%m-%dT%H:%M:%S%z") if parsed else fallback


def remainders_by_stratum(candidates, rule, paywalled, drawn_urls: set[str]):
    """Unused candidates per (outlet, iso_week) in the original sort order."""
    start = __import__("datetime").date.fromisoformat(rule["window_start"])
    end = __import__("datetime").date.fromisoformat(rule["window_end"])
    pool = []
    for row in candidates:
        url = sampler._norm(row.get("url") or "")
        if not url or url in paywalled:
            continue
        if sampler.contains_private_name(row, sampler.load_private_name_terms()):
            continue
        d = sampler.row_date(row)
        if d is None or d < start or d > end:
            continue
        item = dict(row)
        item["_date"] = d.isoformat()
        item["_week"] = sampler.iso_week_key(d)
        item["_url_norm"] = url
        pool.append(item)
    out = {}
    for oid in sorted({r["outlet_id"] for r in pool}):
        for week in sorted({r["_week"] for r in pool if r["outlet_id"] == oid}):
            stratum = [
                r for r in pool if r["outlet_id"] == oid and r["_week"] == week
            ]
            stratum.sort(key=lambda r: ((r.get("published_at") or ""), r["_url_norm"]))
            unused = [r for r in stratum if r["_url_norm"] not in drawn_urls]
            out[(oid, week)] = unused
    return out


def slug_id(url: str) -> str:
    path = urlparse(url).path.rstrip("/").split("/")[-1] or "item"
    path = re.sub(r"[^a-zA-Z0-9-]+", "-", path).strip("-").lower()
    return path[:80] or "item"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rule", default=str(DATA / "sampling" / "neutral_random_v1.json"))
    parser.add_argument("--candidates", default=str(DATA / "sampling" / "neutral_random_candidates_v1.csv"))
    parser.add_argument("--draw", default=str(DATA / "sampling" / "neutral_random_draw_v1.csv"))
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    parser.add_argument(
        "--outlets",
        required=True,
        help="Comma-separated outlet ids. Required so a bare run cannot fetch or overwrite a locked status table.",
    )
    parser.add_argument("--errors", default=str(DATA / "collector_errors.csv"))
    parser.add_argument("--run-id", default="")
    parser.add_argument("--delay", type=float, default=0.2)
    parser.add_argument("--max-replacements", type=int, default=15)
    parser.add_argument(
        "--paywall-mode",
        choices=("free_portion", "replace"),
        default="free_portion",
        help="free_portion (owner rule, 10 Dec 2026): a locked page is kept and only its free portion is captured. "
             "replace (the 17 Nov rule, used for neutral_random_v1): a locked page is replaced by the next URL in its stratum.",
    )
    args = parser.parse_args(argv)

    rule = json.loads(Path(args.rule).read_text(encoding="utf-8"))
    candidates = sampler.load_candidates(Path(args.candidates))
    draw_rows = list(csv.DictReader(Path(args.draw).open(encoding="utf-8")))
    outlets = {s.strip() for s in args.outlets.split(",") if s.strip()}
    import method_flags
    flags = method_flags.load_flags(DATA)
    cfg_path = DATA / "collectors.json"
    collector_config = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.is_file() else {}
    inactive = sorted(oid for oid in outlets if not method_flags.outlet_active(oid, flags, collector_config))
    if inactive:
        print("inactive under data/method_flags.json, not fetching: " + ", ".join(inactive), file=sys.stderr)
    outlets -= set(inactive)
    draw_rows = [r for r in draw_rows if r["outlet_id"] in outlets]
    paywalled = sampler.load_paywall_urls()
    drawn_norm = {sampler._norm(r["url"]) for r in draw_rows}
    unused = remainders_by_stratum(candidates, rule, paywalled, drawn_norm)
    all_attempts = []

    run_id = args.run_id or f"fetch-draw-{collect.fmt_sast()}"
    errors = collect.ErrorLog(Path(args.errors), run_id)
    collector = collect.Collector(
        json.loads((DATA / "collectors.json").read_text(encoding="utf-8")),
        errors,
        delay_s=args.delay,
    )
    # Bodies go under the rule's algorithm id (gitignored), so v2 bodies do not mix with v1.
    fetched_root = DATA / "fetched_articles" / rule["algorithm_id"]
    fetched_root.mkdir(parents=True, exist_ok=True)
    outlet_scopes = outlet_visible_scopes()

    status_rows = []
    used_extra: set[str] = set()

    def fetch_one(url: str, outlet_id: str) -> dict:
        result = {
            "http_status": "",
            "final_url": url,
            "access": "",
            "headline": "",
            "byline": "",
            "published_at": "",
            "body_chars": 0,
            "fetch_error": "",
            "status": "",
            "text_relpath": "",
            "html": "",
            "body": "",
            "visible_scope": "",
        }
        raw = collector.fetch_bytes(url, outlet_id=outlet_id)
        if raw is None:
            result["access"] = "fetch_error"
            result["fetch_error"] = "logged in collector_errors.csv"
            result["status"] = "error"
            return result
        # charset
        try:
            html = raw.decode("utf-8")
        except UnicodeDecodeError:
            html = raw.decode("utf-8", "replace")
        title, byline_raw, body, og = visible_text(html)
        # prefer JSON-LD body when longer
        for o in jsonld_articles(html):
            if o.get("articleBody") and len(o["articleBody"]) > len(body):
                body = re.sub(r"\s+", " ", o["articleBody"]).strip()
        access, reason = is_free_access(html, body, url)
        result["http_status"] = "200"
        result["final_url"] = url
        result["access"] = access
        result["headline"] = headline_of(html, title, og)
        result["byline"] = byline_of(html, byline_raw, og)
        result["published_at"] = published_of(html, "")
        result["body_chars"] = len(body)
        result["html"] = html
        result["body"] = body
        if access == "full_text_curl":
            result["status"] = "fetched"
        elif access == "paywalled":
            portion = visible_portion(html)
            if portion_is_readable(portion):
                # Owner rule, 10 Dec 2026: code what a non-subscriber sees. Never the hidden body.
                result["access"] = "free_portion"
                result["status"] = "free_portion"
                result["fetch_error"] = reason
                result["portion"] = portion
                result["headline"] = portion["headline"] or result["headline"]
                result["body"] = "\n".join(
                    [portion["headline"], portion["standfirst"], *portion["captions"], *portion["free_paragraphs"]])
                result["body_chars"] = len(result["body"])
            else:
                result["status"] = "paywalled"
                result["fetch_error"] = reason + "; no readable free portion"
        else:
            result["status"] = access
            result["fetch_error"] = reason
        return enforce_outlet_scope(result, html, outlet_scopes.get(outlet_id, ""), detected_access=access)

    for row in draw_rows:
        oid, week, idx = row["outlet_id"], row["iso_week"], row["draw_index"]
        original = row["url"]
        current = original
        depth = 0
        chosen = None
        attempted = []
        while True:
            fr = fetch_one(current, oid)
            attempted.append((current, fr["status"], fr.get("fetch_error") or ""))
            if fr["status"] == "fetched" or (args.paywall_mode == "free_portion" and fr["status"] == "free_portion"):
                chosen = (current, fr, depth)
                break
            # replace
            pool = unused.get((oid, week), [])
            nxt = None
            while pool:
                cand = pool.pop(0)
                nu = cand["_url_norm"]
                if nu in used_extra or nu in drawn_norm:
                    continue
                nxt = cand
                break
            unused[(oid, week)] = pool
            if nxt is None or depth >= args.max_replacements:
                chosen = (current, fr, depth)
                break
            used_extra.add(nxt["_url_norm"])
            current = nxt["url"]
            depth += 1
        url, fr, depth = chosen
        for attempt_index, (aurl, astatus, aerr) in enumerate(attempted):
            accepted = aurl == url and astatus in ("fetched", "free_portion") and (
                astatus == "fetched" or args.paywall_mode == "free_portion")
            all_attempts.append({
                "algorithm_id": rule["algorithm_id"],
                "outlet_id": oid,
                "iso_week": week,
                "draw_index": idx,
                "attempt_index": attempt_index,
                "url": aurl,
                "outcome": "accepted" if accepted else "rejected",
                "reason": (fr.get("access") if accepted else (aerr or astatus or "rejected")),
                "replacement_depth_final": depth,
            })
        rel = ""
        if fr["status"] in ("fetched", "free_portion") and fr["body"]:
            out_dir = fetched_root / oid
            out_dir.mkdir(parents=True, exist_ok=True)
            name = f"{week}_{idx}_{slug_id(url)}"
            (out_dir / f"{name}.txt").write_text(
                f"URL: {url}\nHEADLINE: {fr['headline']}\nBYLINE: {fr['byline']}\n"
                f"PUBLISHED_AT: {fr['published_at']}\nFETCHED_AT: {collect.fmt_sast()}\n"
                f"ACCESS: {fr['access']}\nBODY_CHARS: {fr['body_chars']}\n\n{fr['body']}\n",
                encoding="utf-8",
            )
            if fr.get("visible_scope") != "free_portion":
                # Free-portion rows never store the served HTML (it can carry the full body or
                # a JSON-LD articleBody); only the free-portion text file is written.
                (out_dir / f"{name}.html").write_text(fr["html"], encoding="utf-8")
            rel = str((out_dir / f"{name}.txt").relative_to(DATA))
        rec = {
            "algorithm_id": rule["algorithm_id"],
            "seed": rule["seed"],
            "outlet_id": oid,
            "iso_week": week,
            "draw_index": idx,
            "url": url,
            "original_url": original if url != original else "",
            "replacement_depth": depth,
            "http_status": fr["http_status"],
            "final_url": fr["final_url"],
            "access": fr["access"],
            "headline": fr["headline"],
            "byline": fr["byline"],
            "published_at": fr["published_at"] or row.get("published_at") or "",
            "date_source": row.get("date_source") or "",
            "body_chars": fr["body_chars"],
            "fetch_error": fr.get("fetch_error") or "",
            "status": fr["status"],
            "fetched_at_sast": collect.fmt_sast(),
            "text_relpath": rel,
            "visible_scope": fr.get("visible_scope", ""),
        }
        status_rows.append(rec)
        flag = "OK" if fr["status"] == "fetched" else fr["status"].upper()
        print(
            f"[{flag}] {oid} {week} #{idx} depth={depth} chars={fr['body_chars']} {url}",
            file=sys.stderr,
        )

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=STATUS_FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(status_rows)
    ok = sum(1 for r in status_rows if r["status"] == "fetched")
    fp = sum(1 for r in status_rows if r["status"] == "free_portion")
    pw = sum(1 for r in status_rows if r["status"] == "paywalled")
    print(f"wrote {len(status_rows)} rows ({ok} fetched, {fp} free portion only, {pw} unreadable) to {out_path}", file=sys.stderr)
    attempts_path = Path(args.out).with_name(Path(args.out).stem.replace("_fetch_status", "") + "_replacement_attempts.csv")
    if "fetch_status" in Path(args.out).name:
        attempts_path = Path(args.out).with_name(Path(args.out).name.replace("fetch_status", "replacement_attempts"))
    with attempts_path.open("w", encoding="utf-8", newline="") as fh:
        fields = ["algorithm_id", "outlet_id", "iso_week", "draw_index", "attempt_index", "url", "outcome", "reason", "replacement_depth_final"]
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(all_attempts)
    print(f"wrote {len(all_attempts)} replacement attempts to {attempts_path}", file=sys.stderr)
    if errors.count:
        print(f"{errors.count} collector error(s) logged; exiting non-zero", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
