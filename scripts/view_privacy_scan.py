#!/usr/bin/env python3
"""View-level private-names scan (RFC-CHG-MW-030, owner privacy rule of 10 Dec 2026).

POPIA and no-doxxing apply to what this site shows in its own words. Source URLs are kept in
full, so a publisher URL (an href on the site, or a URL cell in data/) is not scanned. Scanned:

* the built site, with every href and src attribute value removed;
* our own text in tracked files: every non-URL cell of data/*.json and data/**/*.csv, and every
  other tracked text file with bare http(s) URLs removed.

Matching uses the shared scripts/name_match.py over the gitignored local lists. Nothing matched
is ever printed; only counts and file paths are reported.

`--record-fingerprint` (run locally with the lists present, after the last change) writes
tests/view_scan_fingerprint.json: a fingerprint of every tracked file plus a keyed hash of the
lists. CI cannot read the lists, so CI checks only that the fingerprint is current: it fails,
never skips, when any tracked file changed after the last local scan. That is a freshness check,
not proof that the scan was honest.
"""
from __future__ import annotations

import csv
import hashlib
import hmac
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import name_match  # noqa: E402

FINGERPRINT = ROOT / "tests" / "view_scan_fingerprint.json"
SALT_FILE = ROOT / "tests" / "withheld_salt.local.txt"
VERSION = 1
ATTR_RE = re.compile(r'\b(href|src)="[^"]*"', re.I)
URL_RE = re.compile(r"https?://[^\s\"'<>)\]]+")


def tracked(root: Path = ROOT) -> list[str]:
    out = subprocess.check_output(["git", "ls-files", "-z"], cwd=root, text=True)
    return [f for f in out.split("\0") if f]


def fingerprint(root: Path = ROOT) -> str:
    """sha256 over path and content hash of every tracked file except the fingerprint."""
    h = hashlib.sha256()
    for rel in sorted(tracked(root)):
        if rel == "tests/view_scan_fingerprint.json":
            continue
        p = root / rel
        if p.is_symlink():
            body = b"link:" + os.readlink(p).encode("utf-8", "surrogateescape")
        elif p.is_file():
            body = p.read_bytes()
        else:
            continue
        h.update(rel.encode("utf-8", "surrogateescape") + b"\0" + hashlib.sha256(body).hexdigest().encode() + b"\n")
    return h.hexdigest()


def list_hmac(terms: list[str], salt: str) -> str:
    keys = sorted({name_match.strip_key(t) for t in terms})
    return hmac.new(salt.encode(), "\n".join(keys).encode(), hashlib.sha256).hexdigest()[:32]


LOCATOR_RE = re.compile(r"(?:https?://\S+|fetched_articles/\S+)")


def is_locator(value: str) -> bool:
    """True only when the whole value is one URL or stored-text path. A value that starts with a URL
    and continues with other text is our own text and is scanned (after the URL is stripped)."""
    return LOCATOR_RE.fullmatch(value.strip()) is not None


def _json_strings(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from _json_strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from _json_strings(v)
    elif isinstance(o, str):
        yield o


def own_text_hits(m: "name_match.Matcher", root: Path = ROOT) -> dict[str, int]:
    out: dict[str, int] = {}
    for rel in tracked(root):
        p = root / rel
        if not p.is_file() or ".local." in p.name or p.suffix in (".png", ".jpg", ".ico", ".pyc"):
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        if rel.startswith("data/") and p.suffix == ".json":
            vals = [v for v in _json_strings(json.loads(text)) if not is_locator(v)]
            n = sum(m.count_lines(URL_RE.sub(" ", v)) for v in vals)
        elif rel.startswith("data/") and p.suffix == ".csv":
            vals = [v for row in csv.reader(io.StringIO(text)) for v in row if v and not is_locator(v)]
            n = sum(m.count_lines(URL_RE.sub(" ", v)) for v in vals)
        else:
            n = m.count_lines(URL_RE.sub(" ", text))
        n += 1 if m.hit(rel) else 0
        if n:
            out[rel] = n
    return out


def site_hits(m: "name_match.Matcher", site: Path) -> dict[str, int]:
    out: dict[str, int] = {}
    for p in sorted(site.rglob("*")):
        if p.is_file():
            n = m.count_lines(ATTR_RE.sub(" ", p.read_text(encoding="utf-8", errors="ignore")))
            if n:
                out[str(p.relative_to(site))] = n
    return out


def build_site_to(out: Path) -> Path:
    import build_site
    build_site.build(out)
    return out


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    terms = name_match.load_terms(ROOT)
    if not terms:
        print("view-scan: the local name lists are required", file=sys.stderr)
        return 2
    m = name_match.Matcher(terms)
    with tempfile.TemporaryDirectory() as tmp:
        site = build_site_to(Path(tmp) / "_site")
        sh = site_hits(m, site)
    oh = own_text_hits(m, ROOT)
    print(json.dumps({"site_files_with_hits": len(sh), "site_hits": sum(sh.values()),
                      "own_text_files_with_hits": sorted(oh), "own_text_hits": sum(oh.values()),
                      "site_paths": sorted(sh)}, indent=1), file=sys.stderr)
    if sh or oh:
        print("view-scan: FAILED (matched text not printed)", file=sys.stderr)
        return 1
    if "--record-fingerprint" in argv:
        if not SALT_FILE.is_file():
            print("view-scan: tests/withheld_salt.local.txt is required to record the fingerprint", file=sys.stderr)
            return 2
        salt = SALT_FILE.read_text(encoding="utf-8").strip()
        doc = {"version": VERSION, "terms": len(terms), "list_hmac": list_hmac(terms, salt),
               "fingerprint": fingerprint(ROOT)}
        FINGERPRINT.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
        print(f"view-scan: 0 hits; wrote {FINGERPRINT.relative_to(ROOT)}", file=sys.stderr)
    else:
        print("view-scan: 0 hits", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
