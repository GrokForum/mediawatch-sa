#!/usr/bin/env python3
"""Shared name matching for the private-name checks (CHG-MW-032).

Used by scripts/scrub_private_slugs.py, scripts/check_staged_denylist.py and
tests/test_private_slug_scrub.py, so all three agree on what counts as a hit.

A term from the local, gitignored name lists matches when it appears (all forms below are
tried on the text after HTML entities are decoded and zero-width characters are removed, so
`&#110;ame`, `na&shy;me` and `na\u200bme` are the same as `name`)

1. as a case-insensitive substring of the text, or of the text after percent-decoding
   (so `%6Eame` and `name` are the same), or
2. after separators are stripped: the text is percent-decoded, accents are removed and split
   into a-z0-9 words, and the term is reduced the same way (`first last` becomes `firstlast`).
   The term matches when one or more WHOLE consecutive words, joined, equal it, so
   `first-last`, `first_last`, `first.last` and `first%20last` all match a listed `first last`
   and a listed `mcdonald` matches `mc-donald`. Whole words only: a name that merely straddles
   two unrelated words (`...ab-cde...` for `abc`) does not match, which keeps chance matches
   out.

Rule 2 is applied per URL path segment and per token that holds a hyphen, underscore, dot or
percent sign, and to a whole line only when the line is short (a table cell, a title). Rule 1
needs no tokens and covers compounds (`xxnamexx`). Nothing here prints a term.
"""
from __future__ import annotations

import html
import re
import unicodedata
from pathlib import Path
from urllib.parse import unquote_plus

NAME_FILES = ("private_names.local.txt", "anonymised_surnames.local.txt")
SHORT_LINE = 240

_URL = re.compile(r"https?://[^\s\"'<>)\]]+", re.I)
_JOINED = re.compile(r"[^\s\"'<>,;]*[-_.%][^\s\"'<>,;]*")


_INVISIBLE = re.compile("[\u00ad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180b-\u180e\u200b-\u200f"
                        "\u202a-\u202e\u2060-\u206f\u3164\ufe00-\ufe0f\ufeff\uffa0]")


def clean(text: str) -> str:
    """Decode HTML entities (twice) and percent-encoding (twice), drop zero-width characters."""
    s = html.unescape(html.unescape(text))
    s = unquote_plus(unquote_plus(s))
    s = html.unescape(s)
    return _INVISIBLE.sub("", s)


def words(text: str) -> list[str]:
    """Clean the text, drop accents, split into a-z0-9 words."""
    s = unicodedata.normalize("NFKD", clean(text)).lower()
    return re.findall(r"[a-z0-9]+", s)


def strip_key(text: str) -> str:
    """The words of `text` joined: separators, case, accents and percent-encoding removed."""
    return "".join(words(text))


def load_terms(root: Path) -> list[str]:
    out: list[str] = []
    for name in NAME_FILES:
        p = root / "tests" / name
        if p.is_file():
            for line in p.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    out.append(line.lower())
    return out


class Matcher:
    """Pre-computed term forms. Build once, call `.hit(text)` per line or cell."""

    def __init__(self, terms: list[str]):
        self.terms = [t.lower() for t in terms if t.strip()]
        self.keys = {k for k in (strip_key(t) for t in self.terms) if len(k) >= 4}
        self._maxlen = max((len(k) for k in self.keys), default=0)

    def _chunks(self, decoded: str):
        for m in _URL.finditer(decoded):
            path = re.sub(r"^https?://[^/]*", "", m.group(0), flags=re.I).split("?")[0].split("#")[0]
            for seg in path.split("/"):
                if seg:
                    yield seg
        for m in _JOINED.finditer(decoded):
            yield m.group(0)
        if len(decoded) <= SHORT_LINE:
            yield decoded

    def hit(self, text: str) -> bool:
        if not text or not self.terms:
            return False
        low = text.lower()
        dec = clean(text).lower()
        for t in self.terms:
            if t in low or t in dec:
                return True
        for chunk in self._chunks(dec):
            ws = words(chunk)
            for i in range(len(ws)):
                acc = ""
                for w in ws[i:]:
                    acc += w
                    if acc in self.keys:
                        return True
                    if len(acc) >= self._maxlen:
                        break
        return False

    def count_lines(self, text: str) -> int:
        return sum(1 for ln in text.splitlines() if self.hit(ln))
