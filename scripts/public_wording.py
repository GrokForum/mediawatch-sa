"""Detect internal process wording in published pages and documentation."""
from __future__ import annotations

import html
import json
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Generic role and process phrases are committed here. Specific names are loaded
# only from an uncommitted file, when one is available.
PATTERN_FILE = ROOT / "scripts" / "public_wording_patterns.json"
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


def steelman_note_pattern(names: list[str] | None = None) -> re.Pattern:
    generic = list(CONFIG["steelman_note_prefixes"])
    local = [re.escape(n) + r"\b" for n in (names or [])]
    prefixes = "|".join(generic + local)
    legacy = "|".join(CONFIG["steelman_legacy_notes"])
    # A generic marker starts the annotation; a longer legacy annotation is
    # removed through the same sentence boundary.
    return re.compile(
        r"\s*(?:;|→|->)\s*(?:(?:" + prefixes + r")|(?:" + legacy + r"))[^.;]*[.;]?",
        re.IGNORECASE,
    )


def local_agent_names() -> list[str]:
    candidates = []
    explicit = os.environ.get("MEDIAWATCH_AGENT_NAMES_FILE")
    if explicit:
        candidates.append(Path(explicit))
    candidates.append(ROOT / "tests" / "agent_names.local.txt")
    shared = Path.home() / "agent-data" / "review-kit" / "agent-names.txt"
    candidates.append(shared)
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
    return []


def find_names(text: str, names: list[str] | None = None) -> list[tuple[str, int]]:
    hits = []
    for name in names or []:
        # Underscores and hyphens separate identifier components.
        pattern = re.compile(r"(?<![A-Za-z0-9])" + re.escape(name) + r"(?![A-Za-z0-9])", re.IGNORECASE)
        for m in pattern.finditer(text):
            hits.append((m.group(), m.start()))
    return sorted(set(hits), key=lambda x: x[1])


def find(text: str, names: list[str] | None = None) -> list[tuple[str, int]]:
    text = html.unescape(text).replace("\u2019", "'")
    text = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), text).replace("\u2019", "'")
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


def repository_files() -> list[str]:
    out = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT
    ).decode("utf-8")
    return sorted(f for f in set(out.split("\0")) if f and (ROOT / f).is_file())


def repository_find(rel: str, text: str, names: list[str] | None = None) -> list[tuple[str, int]]:
    # The definition of the wording rules necessarily lists the wording it detects.
    # It is still checked for specific names.
    if rel == "scripts/public_wording_patterns.json":
        return find_names(text, names)
    masked = text
    for phrase in CONFIG.get("repository_technical_exceptions", {}).get(rel, []):
        if rel == "scripts/check_live.py":
            masked = re.sub(r"\bPASS\b", lambda m: " " * len(m.group()), masked)
        else:
            masked = masked.replace(phrase, " " * len(phrase))
    if masked == text:
        return find(text, names)
    hits = find(masked, [])
    # File-specific compatibility exceptions never exempt specific names.
    normalized = html.unescape(text).replace("\u2019", "'")
    normalized = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), normalized).replace("\u2019", "'")
    hits.extend(find_names(normalized, names))
    return sorted(set(hits), key=lambda x: x[1])
