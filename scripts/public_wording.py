"""Detect internal process wording in published pages and documentation."""
from __future__ import annotations

import hashlib
import html
import json
import os
import re
import subprocess
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Generic role and process phrases are committed here. Specific names are loaded
# from an optional uncommitted file; otherwise the committed hashes are used.
PATTERN_FILE = ROOT / "scripts" / "public_wording_patterns.json"
HASH_FILE = ROOT / "tests" / "fixtures" / "agent_name_hashes.txt"
CONFIG = json.loads(PATTERN_FILE.read_text(encoding="utf-8"))
INSENSITIVE = CONFIG["case_insensitive"]
SENSITIVE = CONFIG["case_sensitive"]
PATTERNS = [(q, re.compile(q, re.IGNORECASE)) for q in INSENSITIVE] + [
    (q, re.compile(q)) for q in SENSITIVE
]

# Exact quotations by the project owner and the public privacy commitment.
CRAWLER_PATTERN = CONFIG["crawler_pattern"]
OWNER_QUOTES = CONFIG["retained_owner_quotations"]
PUBLIC_COMMITMENTS = CONFIG["retained_public_commitments"]
ZERO_WIDTH = re.compile("[\u200b-\u200d\ufeff]")
HTML_TAG = re.compile(r"<!--.*?-->|</?[A-Za-z](?:[^<>\"']|\"[^\"]*\"|'[^']*')*>", re.S)
TOKEN = re.compile(r"[A-Za-z0-9]+")
MAX_NAME_TOKENS = 4


class HashedNames(list):
    """No plaintext list is available; use the committed name hashes."""


def hashed_names(path: Path | None = None) -> frozenset[str]:
    path = path or HASH_FILE
    values = path.read_text(encoding="utf-8").splitlines()
    if not values or any(not re.fullmatch(r"[0-9a-f]{64}", v) for v in values):
        raise ValueError("The committed name-hash list is empty or invalid.")
    return frozenset(values)


GAP = re.compile(r"[\s_-]+")
_lookup_hashes = None
_lookup_cache = {}


def find_hashed_names(text: str) -> list[tuple[str, int]]:
    global _lookup_hashes, _lookup_cache
    hashes = _active_hashes()
    if hashes != _lookup_hashes:
        _lookup_hashes = hashes
        _lookup_cache = {}
    cache = _lookup_cache

    def matches(value: str) -> bool:
        result = cache.get(value)
        if result is None:
            result = hashlib.sha256(value.encode("utf-8")).hexdigest() in hashes
            cache[value] = result
        return result

    tokens = list(TOKEN.finditer(text))
    words = [t.group().lower() for t in tokens]
    hits = []
    count = len(tokens)
    for i, first in enumerate(tokens):
        word = words[i]
        if matches(word):
            hits.append((word, first.start()))
            continue
        phrase = word
        start = first.start()
        previous_end = first.end()
        for j in range(i + 1, min(count, i + MAX_NAME_TOKENS)):
            token = tokens[j]
            if not GAP.fullmatch(text, previous_end, token.start()):
                break
            previous_end = token.end()
            phrase += " " + words[j]
            if matches(phrase):
                hits.append((text[start:previous_end].lower(), start))
                break
            original = text[start:previous_end].lower()
            if original != phrase and matches(original):
                hits.append((original, start))
                break
    return hits


def _active_hashes() -> frozenset[str]:
    # Cache by file contents so that a changed list is never silently ignored.
    stat = HASH_FILE.stat()
    return _cached_hashes(str(HASH_FILE), stat.st_mtime_ns, stat.st_size, stat.st_ctime_ns)


@lru_cache(maxsize=8)
def _cached_hashes(path: str, mtime: int, size: int, ctime: int) -> frozenset[str]:
    return hashed_names(Path(path))


class DisplayFilter:
    """Remove process annotations, including those identified by name hashes."""

    def __init__(self, pattern: re.Pattern, hashed: bool = False):
        self.pattern = pattern
        self.hashed = hashed

    def subn(self, replacement: str, text: str) -> tuple[str, int]:
        if not self.hashed:
            return self.pattern.subn(replacement, text)
        spans = [m.span() for m in self.pattern.finditer(text)]
        for m in re.finditer(r"\s*(?:;|→|->)\s*", text):
            start = m.end()
            end = re.search(r"[.;]", text[start:])
            stop = start + end.end() if end else len(text)
            segment = text[start:stop]
            if any(pos == 0 for _, pos in find_hashed_names(segment)):
                spans.append((m.start(), stop))
        out = []
        cursor = 0
        count = 0
        for start, stop in sorted(spans):
            if start < cursor:
                cursor = max(cursor, stop)
                continue
            out.append(text[cursor:start])
            out.append(replacement)
            cursor = stop
            count += 1
        out.append(text[cursor:])
        return "".join(out), count

    def sub(self, replacement: str, text: str) -> str:
        return self.subn(replacement, text)[0]


def steelman_note_pattern(names: list[str] | None = None):
    generic = list(CONFIG["steelman_note_prefixes"])
    local = [re.escape(n) + r"\b" for n in (names or [])]
    prefixes = "|".join(generic + local)
    legacy = "|".join(CONFIG["steelman_legacy_notes"])
    alternatives = "(?:" + prefixes + ")"
    if legacy:
        alternatives += "|(?:" + legacy + ")"
    pattern = re.compile(
        r"\s*(?:;|→|->)\s*(?:" + alternatives + r")[^.;]*[.;]?",
        re.IGNORECASE,
    )
    if isinstance(names, HashedNames):
        return DisplayFilter(pattern, hashed=True)
    return pattern


def local_agent_names(names_file: str | Path | None = None) -> list[str]:
    candidates = []
    if names_file:
        candidates.append(Path(names_file))
    explicit = os.environ.get("MEDIAWATCH_AGENT_NAMES_FILE")
    if explicit:
        candidates.append(Path(explicit))
    candidates.append(ROOT / "tests" / "agent_names.local.txt")
    for path in candidates:
        if path.is_file():
            names = []
            section = None
            for raw in path.read_text(encoding="utf-8").splitlines():
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                if line.startswith("[") and line.endswith("]"):
                    section = line
                    continue
                if section in (None, "[agents]"):
                    names.append(line)
            return names
    return HashedNames()


def normalize(text: str) -> str:
    if "&" in text:
        text = html.unescape(text)
    if "\u2019" in text:
        text = text.replace("\u2019", "'")
    if "\\u" in text:
        text = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), text).replace("\u2019", "'")
    return ZERO_WIDTH.sub("", text)


def find_names(text: str, names: list[str] | None = None) -> list[tuple[str, int]]:
    if isinstance(names, HashedNames):
        return [("[name withheld]", pos) for _, pos in find_hashed_names(text)]
    hits = []
    for name in names or []:
        # Underscores and hyphens separate identifier components.
        pattern = _name_pattern(name)
        for m in pattern.finditer(text):
            hits.append((m.group(), m.start()))
    return sorted(set(hits), key=lambda x: x[1])


@lru_cache(maxsize=256)
def _name_pattern(name: str) -> re.Pattern:
    return re.compile(r"(?<![A-Za-z0-9])" + re.escape(name) + r"(?![A-Za-z0-9])", re.IGNORECASE)


def find(text: str, names: list[str] | None = None) -> list[tuple[str, int]]:
    text = normalize(text)
    # Preserve the original indexing when whitespace does not need collapsing.
    text = re.sub(r"\s+", " ", text) if re.search(r"\s{2,}|[^\S ]", text) else text
    for phrase in OWNER_QUOTES + PUBLIC_COMMITMENTS:
        text = text.replace(phrase, " " * len(phrase))

    hits = []
    for rule, pattern in PATTERNS:
        for m in pattern.finditer(text):
            # Technical crawler terminology, not an internal participant.
            if rule == CRAWLER_PATTERN:
                before = text[max(0, m.start() - 12):m.start()].lower()
                if re.search(r"(?:chatgpt|search|web|index|ai)[- ]$", before):
                    continue
            hits.append((m.group(), m.start()))
    hits.extend(find_names(text, names))
    return sorted(set(hits), key=lambda x: x[1])


def find_html(text: str, names: list[str] | None = None) -> list[tuple[str, int]]:
    text = normalize(text)
    joined = HTML_TAG.sub("", text)
    spaced = HTML_TAG.sub(" ", text)
    hits = []
    seen = set()
    for variant in (joined, spaced):
        for word, pos in find(variant, names):
            if word.lower() not in seen:
                hits.append((word, pos))
                seen.add(word.lower())
    return sorted(hits, key=lambda x: x[1])


def repository_files() -> list[str]:
    out = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT
    ).decode("utf-8")
    return sorted(f for f in set(out.split("\0")) if f and (ROOT / f).is_file())


EXACT_EXCEPTION_FILES = {"scripts/check_live.py", "scripts/validate_schema.py"}


def repository_find(rel: str, text: str, names: list[str] | None = None) -> list[tuple[str, int]]:
    # The definition of the wording rules necessarily lists the wording it detects.
    # It is still checked for specific names.
    if rel == "scripts/public_wording_patterns.json":
        return find_names(normalize(text), names)
    masked = text
    exceptions = CONFIG.get("repository_technical_exceptions", {}).get(rel, [])
    if rel in EXACT_EXCEPTION_FILES:
        allowed = set(exceptions)
        masked = "".join(
            " " * len(line.rstrip("\r\n")) + line[len(line.rstrip("\r\n")):]
            if line.rstrip("\r\n") in allowed else line
            for line in text.splitlines(keepends=True)
        )
    else:
        for phrase in exceptions:
            masked = masked.replace(phrase, " " * len(phrase))

    # A library attribute can share its spelling with a specific name.
    # Only the exact technical line identified here is exempt from name checks.
    name_text = text
    allowed_lines = CONFIG.get("repository_technical_name_exceptions", {}).get(rel, [])
    if allowed_lines:
        name_text = "".join(
            " " * len(line.rstrip("\r\n")) + line[len(line.rstrip("\r\n")):]
            if hashlib.sha256(line.rstrip("\r\n").encode("utf-8")).hexdigest() in allowed_lines
            else line
            for line in text.splitlines(keepends=True)
        )
    if masked == text and name_text == text:
        return find(text, names)
    hits = find(masked, [])
    # Other file-specific compatibility exceptions never exempt specific names.
    hits.extend(find_names(normalize(name_text), names))
    return sorted(set(hits), key=lambda x: x[1])
