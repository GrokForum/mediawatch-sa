"""Detect internal process wording in published pages and documentation."""
from __future__ import annotations

import html
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Generic role and process phrases. Specific names are loaded only from an
# uncommitted file, when one is available.
INSENSITIVE = [
    r"\b(?:re-?)?reviewers?\b",
    r"\bmust[- ]fix(?:es)?\b",
    r"\bre-review(?:ed|s|ing)?\b",
    r"\breview(?:s)? (?:round|rounds|fix(?:es)?|follow[- ]ups?|history|log)\b",
    r"\breviewer(?:'s|s')\b",
    r"\b(?:under|pending|awaiting|for|after|before|internal|independent|privacy|popia|retro|third[- ]party|second[- ]party)[- ]review\b",
    r"\breview outcomes?\b",
    r"\bround[ -]?\d+\b",
    r"\b(?:fix|wording|drafting|approval) rounds?\b",
    r"\bsign[- ]?off\b",
    r"\bproject[ -]managers?\b",
    r"\bvia (?:the )?PM\b",
    r"\bPM (?:decision|recommendation|approval|ruling)s?\b",
    r"\borchestrat(?:or|ors)\b",
    r"\brelayed(?: by)?\b",
    r"\bsubject to (?:the )?(?:owner|project owner)\b",
    r"\bowner may override\b",
    r"\bowner(?:'s)? override\b",
    r"\bopen owner decisions?\b",
    r"\b(?:pending|awaiting|waiting for) (?:the )?(?:project )?owner\b",
    r"\bowner(?:'s)? (?:explicit |named |own |written )?GO\b",
    r"\bwork[ -]?trees?\b",
    r"\bexecutor(?:s| subagent)?\b",
    r"\bsub-?agents?\b",
    r"\battestation rounds?\b",
    r"\bdrafting notes?\b",
    r"\bauthor bot\b|\bbots?\b(?![- ]blocking)",
    r"\bGrok (?:Bot|Build)\b",
    r"\bsuperseded (?:version|wording|draft)s?\b",
    r"\b(?:local only|unpushed|not pushed|no git push|no push)\b",
    r"/(?:workspace|home/box)/",
    r"\breview(?:ed)? rounds?\b",
    r"\b(?:phase \d+|pilot) reviews\b",
    r"\bverdict:\s*",
    r"\bnon[- ]blocking\b",
    r"\bprivate(?:ly)? relay\w*",
    r"\b(?:author|coding|watcher|reviewer|sister|lead) bots?\b",
    r"\battest(?:ation|ed|ing|s)?\b",
    r"\bowner(?:'s)? GO\b",
    r"_pending_owner_go\b",
    r"\brole words\b",
    r"\bvia (?:the )?(?:PM|project manager|orchestrator)\b",
    r"\b(?:exact head|named GO)\b",
    r"\breview[- _]kit\b",
    r"\bauthoring box\b",
]
SENSITIVE = [
    r"\bPASS(?:ED)?(?:_WITH_CONCERNS)?\b",
    r"\bBLOCK(?:ED)?\b",
    r"\b(?:NO[- ])?GO\b",
    r"\bHOLD\b",
]
PATTERNS = [(q, re.compile(q, re.IGNORECASE)) for q in INSENSITIVE] + [
    (q, re.compile(q)) for q in SENSITIVE
]

# Exact quotations by the project owner are retained verbatim.
OWNER_QUOTES = [
    "GO fresh data run from 20 Nov to today, draft PR, indexing off.",
    "GO all 7",
]
# Public privacy commitment shared by the watch sites.
PUBLIC_COMMITMENTS = [
    "Anything naming a private person gets a privacy review before it's published.",
]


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


def find(text: str, names: list[str] | None = None) -> list[tuple[str, int]]:
    text = html.unescape(text).replace("\u2019", "'")
    text = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), text).replace("\u2019", "'")
    for phrase in OWNER_QUOTES + PUBLIC_COMMITMENTS:
        text = text.replace(phrase, " " * len(phrase))

    text = re.sub(r"--attest\b", lambda m: " " * len(m.group()), text)

    hits = []
    for _, pattern in PATTERNS:
        for m in pattern.finditer(text):
            # Technical crawler terminology, not an internal participant.
            if m.group().lower().startswith("bot"):
                before = text[max(0, m.start() - 12):m.start()].lower()
                if re.search(r"(?:chatgpt|search|web|index|ai)[- ]$", before):
                    continue
            hits.append((m.group(), m.start()))
    for name in names or []:
        # Underscores and hyphens separate identifier components.
        pattern = re.compile(r"(?<![A-Za-z0-9])" + re.escape(name) + r"(?![A-Za-z0-9])", re.IGNORECASE)
        for m in pattern.finditer(text):
            # Lower-case "wire" also denotes a news agency reprint.
            if name.lower() == "wire" and m.group().islower():
                after = text[m.end():m.end() + 16].lower()
                left = max(text.rfind(' ', 0, m.start()), text.rfind('"', 0, m.start())) + 1
                right = text.find(' ', m.end())
                token = text[left:right if right != -1 else len(text)]
                if re.match(r"(?:[- ]?reprints?|-style|[- ]services?|[- ]reports?|[- ]story|[- ]stories|[- ]copy)", after):
                    continue
                if re.search(r"https?://", token):
                    continue
            hits.append((m.group(), m.start()))
    return sorted(set(hits), key=lambda x: x[1])


def repository_files() -> list[str]:
    out = subprocess.check_output(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT).decode("utf-8")
    files = []
    for f in out.split("\0"):
        if not f:
            continue
        if f == "LICENSE":  # Standard third-party licence text.
            continue
        if f.startswith(("docs/", "changes/", "data/", "site/")):
            files.append(f)
        elif "/" not in f and (f.endswith(".md") or f.startswith("LICENSE") or f in ("index.html", "robots.txt")):
            files.append(f)
    return sorted(files)
