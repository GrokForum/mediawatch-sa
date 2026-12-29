#!/usr/bin/env python3
"""MediaWatch SA static site generator (RFC-CHG-MW-002, DEV only).

Plain Python 3 standard library; no third-party packages, no templates engine,
one self-hosted health-line script, no external assets. Reads the committed data/ files and writes a
static drill-down site into _site/ (gitignored):

    publication > writer/editor > article or public post > finding (evidence)

Hard rules enforced here (and re-checked by tests/test_site.py):
  * Primary meter only: FOR/AGAINST named actors. The secondary left/right
    meter is never read or rendered (hidden until the owner's GO).
  * Paywalled pieces are judged on what a non-subscriber sees (owner rule, 10 Dec 2026,
    superseding the 17 Nov no-paywall rule). A finding coded from a free portion carries
    visible_scope=free_portion and says so on its page. Findings listed in
    data/paywall_exclusions.csv (coded under the old rule) stay excluded until an owner decision.
  * Fact labels only: Proven, Established, Alleged, Disputed, Not established.
  * Thresholds: score only when n >= 10; 5-9 provisional; under 5 findings only.
  * noindex on every page plus robots.txt Disallow: / (until a separate GO).
  * Content-Security-Policy meta on every page (default-src 'none'; style-src 'self';
    img-src 'self' https://grokforum.goatcounter.com; base-uri 'none'; form-action 'none').
    One self-hosted script (health-line.js) that only shows how fresh the page is; no external assets except the home-page GoatCounter pixel and badge.
  * Internal working fields (evidence_notes, coder, credit, recovery URLs,
    og/standfirst teasers, post metrics, X user ids) are never rendered.

Usage: python scripts/build_site.py [--out _site]
"""
import argparse
import csv
import hashlib
import health_line as H
import method_flags
import trust_pages
import html
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SITE_SRC = ROOT / "site"

# RFC-CHG-MW-022: headlines that identify a private person or a minor are replaced at
# the source (data/*) with a short anonymous summary.
# RFC-CHG-MW-030 (owner privacy rule of 10 Dec 2026, replacing the 5 Dec child-victim rule):
# privacy applies to what this site shows in its own words. The publisher's full article URL
# always stays as the source-link href. Where the URL slug or headline would show a dead child
# victim's name or school, or a private living person (an unconvicted accused, a complainant,
# a living victim or a child), the visible link text is masked to "Outlet, D Mon YYYY"
# (link_text_is_masked). There is no attribution-only (unlinked) source any more.
WITHHELD_PREFIX = "[Headline withheld:"  # retired in page text; kept so tests can reject it


ALLOWED_LABELS = ("Proven", "Established", "Alleged", "Disputed", "Not established")
PILOT = ("news24", "daily_investor", "newsday")
# Phase-2 trio: findings visible; scores withheld unless data/method_flags.json sets
# coverage_gate_retired=true after the owner's explicit GO naming that change.
PHASE2 = ("daily_maverick", "groundup", "citizen")
# Error-watch outlets logged outside the scored three-outlet pilot (findings only until n allows a score).
WATCH = ("iol", "ewn")
FINDINGS_FILES = {
    "news24": "news24_pilot_findings.json",
    "daily_investor": "dailyinvestor_pilot_findings.json",
    "newsday": "newsday_pilot_findings.json",
    "daily_maverick": "dailymaverick_phase2_findings.json",
    "groundup": "groundup_phase2_findings.json",
    "citizen": "citizen_phase2_findings.json",
    "iol": "iol_watch_findings.json",
    "ewn": "ewn_watch_findings.json",
}
FULL_N, PROVISIONAL_N = 10, 5
FREE_ACCESS = {"full_text_webfetch", "full_text_curl", "partner_content_meta"}
DRIVER_NAMES = {
    "loaded_label": "Loaded label",
    "one_sided_sourcing": "One-sided sourcing",
    "missing_right_of_reply": "Missing right of reply",
    "omission": "Omission",
    "framing": "Framing",
    "headline_body_gap": "Headline vs body gap",
    "factual_error": "Factual error",
    "correction": "Correction",
}
FRAME_NOTES = {
    "keyword": "found by actor/term search",
    "neutral_random": "pre-registered seeded draw (neutral_random_v1: 2 URLs per outlet per ISO week)",
    "legacy_neutral": "older mid-week or informal 'neutral' coding, not drawn with neutral_random_v1",
    "counter_pull": "deliberate search for the opposite direction",
    "external_seed": "re-verified outside seed",
    "purposive": "judgement sample, no pre-registered random rule (frame pending owner acceptance)",
    "replacement_after_locked": ("News24 v2 replacement tries after a locked draw: the earliest-sorted unused "
                                 "page of the week, not a random pick (CHG-MW-030b); kept out of neutral_random"),
}
# METHODOLOGY 8a option (b): weight locked neutral_random highest.
# legacy_neutral is not treated as the locked v1 frame.
ROLLUP_B_WEIGHTS = {
    "neutral_random": 4.0,
    "counter_pull": 2.0,
    "keyword": 1.0,
    "purposive": 1.0,
    "external_seed": 1.0,
    "legacy_neutral": 1.0,
    "replacement_after_locked": 1.0,
}
ACCESS_NOTES = {
    "full_text_webfetch": "Free to read: full text was publicly available when coded.",
    "full_text_curl": "Free to read: full text was publicly available when coded (no login).",
    "partner_content_meta": "Labelled partner/brand content; not behind a reader paywall.",
    "free_portion": ("Locked at source: only the free portion was coded. That is the headline, standfirst, "
                     "social-card summary and captions that a non-subscriber sees without logging in. "
                     "The full article may differ."),
}
FREE_PORTION_NOTE = ("Free portion only. This finding is coded from what a non-subscriber sees without logging in "
                     "(headline, standfirst, social-card summary, captions). The quote is visible text. "
                     "The full article may differ: it may add evidence, context or a reply the free portion does not show.")
STATUS_NOTES = {
    "bias": "Bias finding; counts in the score.",
    "borderline": "Borderline bias finding (close to the accountability gate); counts in the score.",
    "control": "Control / contrast observation retained in the sample; counts in the score as coded.",
    "accountability_exempt": "Sourced accountability reporting; kept for audit, not counted in the score.",
}


class BuildError(Exception):
    pass


# Internal reviewer/coder notes that slipped into a few steelman strings
# (e.g. "→ Cavus: unspecified (AfriMAGA)"). Display-only removal; the data
# files are not changed (a data clean-up is a separate change).
_INTERNAL_NOTE = re.compile(r"\s*(?:;|→|->)\s*Cavus\b:?[^.;]*[.;]?", re.IGNORECASE)


def public_text(s):
    out, hits = _INTERNAL_NOTE.subn("", s or "")
    out = out.strip()
    if hits and out and out[-1] not in ".!?)\"'’”":
        out += "."
    return out


# ---------------------------------------------------------------- loading
def read_csv(name):
    with open(DATA / name, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def official_drivers():
    schema = json.loads((DATA / "schema.json").read_text(encoding="utf-8"))
    return set(schema["properties"]["findings"]["items"]["properties"]["driver"]["enum"])


def norm_url(u):
    return (u or "").strip().rstrip("/").lower()


def detect_paywalled(doc, register_urls):
    """Return {finding_id: reason} for findings that rest on a paywalled piece.

    A finding is excluded when the finding itself records an access limit, or
    its article is paywalled at source (access label, access note, or listed in
    data/paywall_register.csv), even if a body or teaser was later recovered.
    """
    arts = {a["id"]: a for a in doc.get("articles", [])}
    out = {}
    for f in doc["findings"]:
        reasons = []
        if f.get("access_limit"):
            reasons.append(f"finding access_limit={f['access_limit']}")
        # Owner rule, 10 Dec 2026: a finding coded from the free portion a non-subscriber sees is in
        # scope, so its article's access label "free_portion" is not a paywall reason. Every other
        # check still runs for it, including the paywall register (CHG-MW-030c, review finding 11).
        free_portion = f.get("visible_scope") == "free_portion" and not f.get("access_limit")
        a = arts.get(f.get("article_id"))
        if a:
            acc, note = a.get("access"), (a.get("access_note") or "")
            free_note = "isaccessibleforfree=true" in note.lower()
            if acc and acc not in FREE_ACCESS and not free_note and not (free_portion and acc == "free_portion"):
                reasons.append(f"article access={acc}")
            if "paywall" in note.lower():
                reasons.append("article access_note mentions paywall")
            if norm_url(a.get("url")) in register_urls and not free_note:
                reasons.append("article listed in paywall_register.csv")
        if norm_url(f.get("url")) in register_urls and f.get("article_id"):
            reasons.append("finding URL listed in paywall_register.csv")
        if free_portion and any("paywall_register.csv" in r for r in reasons):
            # Ambiguous: the finding says free portion, the register says paywalled. Fail the build
            # instead of silently including or excluding it; an owner decision resolves it.
            raise BuildError(
                f"{f['id']}: visible_scope=free_portion but listed in paywall_register.csv; needs an owner decision"
            )
        if reasons:
            out[f["id"]] = "; ".join(dict.fromkeys(reasons))
    return out


def current_flags():
    try:
        flags = method_flags.load_flags(DATA)
        method_flags.validate_combination(flags)
    except ValueError as exc:
        raise BuildError(str(exc)) from exc
    return flags


def load():
    pubs = {r["id"]: r for r in read_csv("publications.csv")}
    if not current_flags()["new_register_entries_active"]:
        pubs = {pid: row for pid, row in pubs.items() if pid not in method_flags.NEW_REGISTER_ENTRIES}
    people = {r["id"]: r for r in read_csv("people.csv")}
    register_urls = {norm_url(r["url"]) for r in read_csv("paywall_register.csv")}
    listed = {r["finding_id"]: r for r in read_csv("paywall_exclusions.csv")}
    docs = {p: json.loads((DATA / fn).read_text(encoding="utf-8")) for p, fn in FINDINGS_FILES.items()}
    detected = {}
    for p, doc in docs.items():
        detected.update(detect_paywalled(doc, register_urls))
    all_ids = {f["id"] for d in docs.values() for f in d["findings"]}
    unknown = set(listed) - all_ids
    if unknown:
        raise BuildError(f"paywall_exclusions.csv lists unknown findings: {sorted(unknown)}")
    excluded = set(detected) | set(listed)
    return pubs, people, docs, excluded, detected, listed


# ---------------------------------------------------------------- scoring
def flag_for(n):
    if n >= FULL_N:
        return "full"
    if n >= PROVISIONAL_N:
        return "provisional"
    return "findings_only"


def in_score(f):
    return f.get("accountability_status") != "accountability_exempt" and f.get("signed_score") is not None


def item_key(f):
    return f.get("article_id") or f.get("public_post_id") or f["id"]


def scorecards(findings, person_level=False, rollup="unweighted"):
    """Primary FOR/AGAINST scorecards per actor.

    Publication level (METHODOLOGY 6.3): mean of finding signed scores.
    Person level (6.2): mean of item-level means; suppressed when every
    counted finding is keyword-frame (8a rule 2).
    rollup='b' applies METHODOLOGY 8a option (b): weight locked
    neutral_random highest. legacy_neutral does not receive that weight.
    """
    by_actor = defaultdict(list)
    for f in findings:
        by_actor[f["actor"]].append(f)
    rows = []
    for actor, fs in by_actor.items():
        counted = [f for f in fs if in_score(f)]
        n = len(counted)
        flag = flag_for(n)
        mean = None
        if counted:
            if person_level:
                items = defaultdict(list)
                for f in counted:
                    items[item_key(f)].append(float(f["signed_score"]))
                means = [sum(v) / len(v) for v in items.values()]
                mean = sum(means) / len(means)
            else:
                if rollup == "b":
                    weights = [
                        ROLLUP_B_WEIGHTS.get(f.get("sample_frame") or "", 1.0)
                        for f in counted
                    ]
                    total_w = sum(weights)
                    mean = sum(
                        float(f["signed_score"]) * w for f, w in zip(counted, weights)
                    ) / total_w
                else:
                    mean = sum(float(f["signed_score"]) for f in counted) / n
        frames = Counter(f.get("sample_frame") or "unrecorded" for f in counted)
        # METHODOLOGY 5a.5: free-text and free-portion counts are reported separately, never blended.
        free_portion = sum(1 for f in counted if f.get("visible_scope") == "free_portion")
        suppressed = None
        if person_level and counted and set(frames) <= {"keyword"}:
            suppressed = "keyword-only sample (METHODOLOGY 8a rule 2)"
        shown = None if (flag == "findings_only" or suppressed) else round(mean, 2)
        rows.append({
            "actor": actor,
            "for": sum(1 for f in fs if f["direction"] == "FOR"),
            "against": sum(1 for f in fs if f["direction"] == "AGAINST"),
            "shown_findings": len(fs),
            "n": n,
            "flag": flag,
            "mean": mean,
            "score": shown,
            "suppressed": suppressed,
            "frames": frames,
            "free_text_n": n - free_portion,
            "free_portion_n": free_portion,
            "pending_drivers": sum(1 for f in fs if f.get("_driver_pending")),
        })
    rows.sort(key=lambda r: (-r["n"], r["actor"].lower()))
    return rows


# ---------------------------------------------------------------- html helpers
def e(s):
    return html.escape("" if s is None else str(s), quote=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9_-]+", "-", str(s)).strip("-")


# CHG-MW-033: shared watch-site privacy rules (owner GO t1311u, 15 Dec 2026), word for word.
WATCH_PRIVACY_RULES = [
    "Politicians, officials and very public figures are named in their public role, with sources, even when they're accused or caught up in a scandal over public funds. The same rule applies on every site.",
    'People convicted by a court may be named.',
    'Private people who are accused, arrested or out on bail get initials or a description, like "a man, 34". Junior police officers count as private people here.',
    "Children are never named and their school is never given, whether they're a victim, a witness or accused, living or dead. We only link the article.",
    'Dead adults may be named the way the source names them.',
    'Places stay at town or police-station level, with no suburb, village, street, farm name or mall.',
    'Private people are never doxxed. That means no home address, phone, email, ID number, account details or family members.',
    "Source links are always kept and never dropped. If a link's address or headline breaks these rules, only our link text changes, to the outlet and date.",
    "Claims stay marked Alleged until they're proven or a court rules, and every fact has a source.",
    "Anything naming a private person gets a privacy review before it's published. Corrections and removal requests go to privacy@grokforum.site.",
]


WATCH_PRIVACY_INTERPRETATION_NOTES = (
    'Rule 1 ("officials"): means people in the public eye with public functions. '
    'A junior official may be named when the story is in the public interest, decided case by case '
    'with the exact context and examples. Junior staff are not automatically named. '
    'Rule 3 is unchanged: junior police officers stay private people and get initials or a description by default, and any exception needs a case-by-case owner decision on the exact context.',
    'Rule 4 (children): items about children are handled tactfully. '
    "A neutral heading with no child's name (or school) is allowed.",
)


def watch_privacy_rules_html():
    items = "".join(f"<li>{e(t)}</li>" for t in WATCH_PRIVACY_RULES)
    notes = "".join(f'<p class="note">{e(n)}</p>' for n in WATCH_PRIVACY_INTERPRETATION_NOTES)
    return ('<section id="privacy-rules"><h2>Privacy rules</h2>'
            '<p>These rules apply on every Watch site:</p>'
            f'<ol>{items}</ol>{notes}</section>')


def page(title, body, depth, crumbs=(), build_meta=None, counter=False, trust_checked=None):
    up = "../" * depth
    nav = (f'<nav aria-label="Site"><a href="{up}index.html">Home</a>'
           f'<a href="{up}method/index.html">Method</a>'
           f'<a href="{up}privacy/index.html">Privacy</a>'
           f'<a href="{up}coverage/index.html">Coverage plan</a>'
           f'<a href="{up}corrections/index.html">Corrections &amp; right of reply</a>'
           f'<a href="{up}trust/index.html">TrustWatch</a></nav>')
    crumb_html = ""
    if crumbs:
        parts = [f'<a href="{up}{href}">{e(label)}</a>' if href else e(label) for label, href in crumbs]
        crumb_html = '<p class="crumbs">' + " &rsaquo; ".join(parts) + "</p>"
    stamp = ""
    if build_meta:
        footer_date_label = "TrustWatch data date" if trust_checked else "data date"
        stamp = (
            f'<p class="build-stamp">Build <code>{e(build_meta["git_sha_short"])}</code>'
            f' · {e(build_meta["built_at_sast"])} Africa/Johannesburg'
            f' · {footer_date_label} {e(trust_checked or build_meta["data_date"])}'
            f' · <a href="{up}manifest.json">manifest.json</a></p>'
        )
    gc = ""
    if counter:
        gc = (
            '<p class="gc-views-wrap">'
            '<img src="https://grokforum.goatcounter.com/count?p=/mediawatch/" alt="">'
            '<img class="gc-views" '
            'src="https://grokforum.goatcounter.com/counter//mediawatch/.svg?no_branding=1" '
            'alt="Views for this page"></p>'
        )
    script = ""
    health = ""
    banner_cadence = "Bias data is updated weekly, normally on Monday mornings (SAST)."
    if trust_checked:
        checked = H.from_data_date(trust_checked)
        script_src = f"{up}assets/health-line.js"
        script = H.script_tag(script_src)
        health = H.markup(checked, script_src=script_src, cadence=H.TRUST_CADENCE, expected=H.TRUST_EXPECTED_TEXT)
        banner_cadence = f"TrustWatch sources checked: {e(H.format_data_date(checked))}; TrustWatch ratings are re-checked every 6 months."
    elif build_meta and build_meta.get("data_date"):
        refreshed = H.from_data_date(build_meta["data_date"])
        script_src = f"{up}assets/health-line.js"
        script = H.script_tag(script_src)
        health = H.markup(refreshed, script_src=script_src)
        banner_cadence = f"Data as of {e(H.format_data_date(refreshed))}; bias data is updated weekly, normally on Monday mornings (SAST)."
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; script-src 'self'; img-src 'self' https://grokforum.goatcounter.com; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer">
<title>{e(title)} | MediaWatch SA (draft)</title>
<link rel="stylesheet" href="{up}assets/style.css">
{script}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap"><a class="brand" href="{up}index.html">MediaWatch SA</a>{nav}</div></header>
<main id="main" class="wrap">
<div class="draft" role="note"><strong>DRAFT.</strong> This site is an unfinished draft and is not published. It is not indexed. Every fact carries a source and a label. {banner_cadence}</div>
{health}
{crumb_html}
{body}
</main>
<footer><div class="wrap"><p>MediaWatch SA: bias FOR or AGAINST named actors, with the exact line, the source link and both sides' strongest case for every finding. Paywalled pieces are judged on the free portion a non-subscriber sees, and each such finding says so. Fact labels: Proven, Established, Alleged, Disputed, Not established (<a href="{up}method/index.html">Method</a>). <a href="{up}privacy/index.html">Privacy notice</a>.</p>{stamp}
{gc}
<p><a href="https://watch.grokforum.site/" rel="noopener noreferrer">Part of the Watch network — watch.grokforum.site</a></p>
<p>Software: AGPL-3.0. Data and text: CC BY-SA 4.0.</p>
<p><abbr title="Errors and omissions excepted">E&amp;OE</abbr>. Findings are subject to the source data. Our methodology is published on the <a href="{up}method/index.html">Method</a> page. Report errors to <a href="mailto:privacy@grokforum.site">privacy@grokforum.site</a>; confirmed errors will be retracted.</p></div></footer>
</body>
</html>
"""


def badge(flag):
    label = {"full": "score", "provisional": "provisional", "findings_only": "findings only"}[flag]
    return f'<span class="badge {flag}">{label}</span>'


def fmt_score(x):
    return f"{x:+.2f}"


def frames_text(frames):
    return ", ".join(f"{k} {v}" for k, v in sorted(frames.items())) or "-"



def format_pilot_actor_rollup(docs, excluded):
    """Stable per-outlet actor n/status lines from the same scorecards the site publishes."""
    flag_label = {"full": "scored", "provisional": "provisional", "findings_only": "findings-only"}
    flag_order = {"full": 0, "provisional": 1, "findings_only": 2}
    names = {"news24": "News24", "daily_investor": "Daily Investor", "newsday": "Newsday"}
    lines = []
    for pid in PILOT:
        fs = []
        for f in docs[pid]["findings"]:
            if f["id"] in excluded:
                continue
            f = dict(f)
            f["publication_id"] = f.get("publication_id") or pid
            fs.append(f)
        rows = sorted(scorecards(fs), key=lambda r: (flag_order[r["flag"]], -r["n"], r["actor"]))
        parts = [f"{r['actor']} n={r['n']} {flag_label[r['flag']]}"
                 + (f" (free text {r['free_text_n']}, free portion {r['free_portion_n']})" if r["free_portion_n"] else "")
                 for r in rows]
        lines.append(f"**{names[pid]}:** " + "; ".join(parts) + ".")
    return lines


def scorecard_table(rows, level):
    if not rows:
        return '<p class="note">No findings shown.</p>'
    out = ['<table class="scorecard"><thead><tr><th>Named actor</th><th class="num">FOR</th>'
           '<th class="num">AGAINST</th><th class="num">n (counted)</th><th class="num">Free text / free portion</th><th class="num">Score (&minus;2&hellip;+2)</th>'
           '<th>Status</th><th>Sample frames</th></tr></thead><tbody>']
    for r in rows:
        score_cell = fmt_score(r["score"]) if r["score"] is not None else "&ndash;"
        status = badge(r["flag"])
        if r["suppressed"]:
            status += f' <span class="badge findings_only">suppressed: {e(r["suppressed"])}</span>'
        if r["pending_drivers"]:
            status += f' <span class="badge pending">{r["pending_drivers"]} driver name(s) pending owner decision</span>'
        data_score = "" if r["score"] is None else f"{r['score']:.2f}"
        out.append(
            f'<tr class="score-row" data-level="{level}" data-actor="{e(r["actor"])}" data-n="{r["n"]}" '
            f'data-flag="{r["flag"]}" data-score="{data_score}" data-suppressed="{1 if r["suppressed"] else 0}">'
            f'<td>{e(r["actor"])}</td><td class="num">{r["for"]}</td><td class="num">{r["against"]}</td>'
            f'<td class="num">{r["n"]}</td><td class="num">{r.get("free_text_n", r["n"])} / {r.get("free_portion_n", 0)}</td>'
            f'<td class="num">{score_cell}</td><td>{status}</td>'
            f'<td>{e(frames_text(r["frames"]))}</td></tr>')
    out.append("</tbody></table>")
    out.append('<p class="note">Score shown only when n &ge; 10; 5&ndash;9 is provisional; under 5 shows findings only. '
               'Accountability-exempt findings are listed but not counted.</p>')
    return "\n".join(out)


def driver_html(f):
    d = f["driver"]
    if f.get("_driver_pending"):
        return (f'<code>{e(d)}</code> <span class="badge pending">driver name pending owner decision</span>')
    return f'{e(DRIVER_NAMES.get(d, d))} <code>{e(d)}</code>'


def finding_row(f, up):
    fp = ' <span class="badge free-portion">free portion</span>' if f.get("visible_scope") == "free_portion" else ""
    return (f'<tr><td><a href="{up}f/{slug(f["id"])}/index.html">{e(f["id"])}</a>{fp}</td>'
            f'<td>{e(f["actor"])}</td><td class="{e(f["direction"])}">{e(f["direction"])}</td>'
            f'<td>{driver_html(f)}</td><td>{e(f["fact_label"])}</td>'
            f'<td>&ldquo;{e(trim(f["quote"], 140))}&rdquo;</td></tr>')


def findings_table(fs, up):
    head = ('<table><thead><tr><th>Finding</th><th>Actor</th><th>Direction</th><th>Driver</th>'
            '<th>Fact label</th><th>Quote</th></tr></thead><tbody>')
    return head + "\n".join(finding_row(f, up) for f in fs) + "</tbody></table>"


def trim(s, n):
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def date_of(obj, *keys):
    for k in keys:
        v = obj.get(k)
        if v:
            return str(v)[:16].replace("T", " ") if "T" in str(v) else str(v)
    return ""


MONTH_ABBR = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def outlet_date_label(pub_name, date_val):
    """Neutral source-link text: 'Outlet, D Mon YYYY' from a SAST date or display string."""
    raw = str(date_val or "").strip()
    day = mon = year = None
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", raw)
    if m:
        year, month, day = int(m.group(1)), int(m.group(2)), int(m.group(3))
        mon = MONTH_ABBR[month - 1]
    if not (pub_name and day and mon and year):
        return pub_name or "Source"
    return f"{pub_name}, {day} {mon} {year}"


def day_label(iso):
    """'2026-12-09' -> '9 Dec 2026'. Fails closed on anything else."""
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", str(iso or "").strip())
    if not m or not 1 <= int(m.group(2)) <= 12:
        raise BuildError(f"bad date {iso!r}; expected YYYY-MM-DD")
    return f"{int(m.group(3))} {MONTH_ABBR[int(m.group(2)) - 1]} {m.group(1)}"


def x_availability_html(p):
    """Person-page note for an unavailable X account (CHG-MW-027). Reason must be a closed fact label."""
    status = (p.get("x_availability") or "").strip()
    if not status:
        return ""
    if status not in AVAILABILITY_VALUES:
        raise BuildError(f"{p.get('id')}: x_availability {status!r} not allowed")
    reason = (p.get("x_availability_reason") or "").strip()
    if reason not in ALLOWED_LABELS:
        raise BuildError(f"{p.get('id')}: x_availability_reason {reason!r} is not a fact label")
    return (f' <span class="note availability-note">The account @{e((p.get("x_handle") or "").strip())} '
            f'{ACCOUNT_STATUS_TEXT.format(checked=day_label(p.get("x_availability_checked_on")), reason=e(reason))} '
            f'Findings that cite its posts keep the quotes recorded earlier.</span>')


def _finding_time(f):
    return date_of(f, "published_at_sast", "published_at")


def utc_to_sast_minute(value):
    """'2026-05-28T06:26:36.000Z' -> '2026-05-28 08:26' (Africa/Johannesburg). '' if empty.
    A malformed timestamp, or one without a zone, fails the build rather than falling back silently."""
    s = str(value or "").strip()
    if not s:
        return ""
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        raise BuildError(f"malformed timestamp {value!r}; refusing to fall back silently") from None
    if dt.tzinfo is None:
        raise BuildError(f"timestamp {value!r} has no zone; refusing to guess")
    return dt.astimezone(SAST).strftime("%Y-%m-%d %H:%M")


def post_time_sast(post, finding=None):
    """Post time for display: posted_at_sast, else posted_at / created_at converted to SAST,
    else the finding's own time."""
    if post:
        if post.get("posted_at_sast"):
            return date_of(post, "posted_at_sast")
        for k in ("posted_at", "created_at"):
            v = utc_to_sast_minute(post.get(k))
            if v:
                return v
    return _finding_time(finding) if finding else ""


def availability_note_html(f, it, people):
    """Visible note when a finding's source is no longer available (CHG-MW-027).

    Driven by three optional finding fields; the quote, link and fact label are untouched.
    Returns "" when the finding does not set source_availability.
    """
    status = (f.get("source_availability") or "").strip()
    if not status:
        return ""
    if status not in AVAILABILITY_VALUES:
        raise BuildError(f"{f['id']}: source_availability {status!r} not allowed")
    checked = day_label(f.get("source_availability_checked_on"))
    record = day_label(f.get("source_record_on"))
    post = it.get("post")
    if it["kind"] == "post" and post and (post.get("platform") or "x").lower() == "x":
        handle = ((people.get(it.get("person_id")) or {}).get("x_handle") or "").strip()
        if not handle:
            raise BuildError(f"{f['id']}: X post finding has no account handle for the availability note")
        text = (f"Source no longer on X. The account @{e(handle)} "
                + ACCOUNT_STATUS_TEXT.format(checked=checked, reason="Not established") + " ")
        # Older post records keep only a UTC created_at; convert it to SAST.
        posted_raw = post_time_sast(post, f)
        if not posted_raw:
            raise BuildError(f"{f['id']}: no post time for the availability note")
        posted = e(posted_raw)
        if post.get("original_post_url"):
            orig_on = day_label(post.get("original_post_read_on"))
            text += (f"The repost is kept from MediaWatch SA&rsquo;s record of {record} (posted {posted} SAST). "
                     f"The original post by {e(post.get('original_post_author') or 'its author')} was still available on {orig_on}: "
                     f"{source_anchor(post['original_post_url'])}.")
        else:
            text += (f"This quote is kept from MediaWatch SA&rsquo;s record of the post, read through the X API / public search on {record} "
                     f"(posted {posted} SAST).")
        return text
    return (f"Source no longer available at the original link (checked {checked}). "
            f"This quote is kept from MediaWatch SA&rsquo;s record of {record}.")


def source_anchor(url, label=None, css=""):
    """Source link: href is the publisher URL; label is visible text."""
    cls = f' class="{css}"' if css else ""
    text = e(label) if label else e(url)
    return f'<a{cls} href="{e(url)}" rel="nofollow noopener">{text}</a>'


def source_cell(url, label=None, css=""):
    """Source dd content: always a link to the full publisher URL (owner rule, 10 Dec 2026)."""
    return source_anchor(url, label, css)


def link_text_is_masked(item):
    """True when the visible source-link text must be 'Outlet, date' instead of the URL.

    Anonymised items, items whose URL path identifies a child (child_identifying_slug) and items
    flagged link_text_masked (slug names a private living person, or a dead child or their school).
    """
    return bool(item.get("anonymised") or item.get("child_identifying_slug") or item.get("link_text_masked"))


# CHG-MW-027b: neutral, evidence-based account-status sentence (owner input, 10 Dec 2026).
# Sources: a public X post, 9 Dec 2026 13:24 SAST, https://x.com/ErnstRoets/status/2130624601445081330
# ("closed his account"; its screenshot shows X's "does not exist" page), and the register's X API
# check on 9 Dec 2026 (user id no longer resolves, so not a handle change).
ACCOUNT_STATUS_TEXT = ("is no longer on X as of {checked}. X shows it as not existing rather than suspended, "
                       "which points to the account holder closing it (Established). Why it was closed is {reason}.")

# CHG-MW-027: the only source-availability value implemented so far.
AVAILABILITY_VALUES = frozenset({"unavailable"})


SAST = ZoneInfo("Africa/Johannesburg")
DATA_WINDOW_START = "2026-05-01"
# Committed files the generator reads. Paths are relative to the repo root.
MANIFEST_INPUTS = (
    "data/publications.csv",
    "data/people.csv",
    "data/paywall_register.csv",
    "data/paywall_exclusions.csv",
    "data/schema.json",
    "data/news24_pilot_findings.json",
    "data/dailyinvestor_pilot_findings.json",
    "data/newsday_pilot_findings.json",
    "data/dailymaverick_phase2_findings.json",
    "data/groundup_phase2_findings.json",
    "data/citizen_phase2_findings.json",
)


def now_sast():
    return datetime.now(SAST)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_identity():
    """Git SHA and Actions run id for the public manifest.

    SHA comes from MEDIAWATCH_GIT_SHA or GITHUB_SHA, else `git rev-parse HEAD`.
    Run id comes from MEDIAWATCH_RUN_ID or GITHUB_RUN_ID, else JSON null (local build).
    """
    sha = (os.environ.get("MEDIAWATCH_GIT_SHA") or os.environ.get("GITHUB_SHA") or "").strip()
    if not sha:
        try:
            r = subprocess.run(
                ["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                capture_output=True, text=True, timeout=10,
            )
            if r.returncode == 0:
                sha = r.stdout.strip()
        except (OSError, subprocess.SubprocessError):
            sha = ""
    run_id = (os.environ.get("MEDIAWATCH_RUN_ID") or os.environ.get("GITHUB_RUN_ID") or "").strip() or None
    return sha, run_id


def to_sast_date(value):
    """Return YYYY-MM-DD in Africa/Johannesburg, or None if the value cannot be parsed."""
    if not value:
        return None
    s = str(value).strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        try:
            return datetime.strptime(s[:10], "%Y-%m-%d").date().isoformat()
        except ValueError:
            return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=SAST)
    return dt.astimezone(SAST).date().isoformat()


def https_urls(text):
    """Extract unique https:// URLs from a semicolon-separated source field."""
    found = []
    for part in re.split(r"\s*;\s*", text or ""):
        m = re.search(r"https://[^\s;]+", part or "")
        if m:
            url = m.group(0).rstrip(".,)")
            if url not in found:
                found.append(url)
    return found



def editor_sources(pub):
    urls = https_urls(pub.get("editor_source_url") or "")
    if not urls:
        return ""
    links = " ".join(
        f'<a class="source-link" href="{e(u)}" rel="nofollow noopener">{e(u)}</a>'
        for u in urls
    )
    return f' <span class="note">Source: {links}</span>'



def v1_sample_stats(doc, excluded_ids=frozenset()):
    """Coded neutral_random_v1 sample: every v1_draw article counts, including clean."""
    arts = [a for a in doc.get("articles", []) if a.get("v1_draw")]
    finding_ids = {f.get("article_id") for f in doc.get("findings", [])
                   if f.get("id") not in excluded_ids}
    clean = [a for a in arts if a["id"] not in finding_ids]
    findings = [f for f in doc.get("findings", [])
                if f.get("id") not in excluded_ids
                and (f.get("article_id") in {a["id"] for a in arts}
                     or (f.get("sample_frame") == "neutral_random" and "NRV1" in (f.get("id") or "")))]
    replaced = sum(1 for a in arts if "Replacement depth" in (a.get("note") or ""))
    return {
        "sampled": len(arts),
        "coded": len(arts),
        "clean": len(clean),
        "findings": len(findings),
        "replaced": replaced,
    }



# ------------------------------------------------ Publications view (CHG-MW-038 / CHG-MW-039)
# The Publications page lists every outlet in data/publications.csv with counts summed over
# every coded sample, plus a per-sample breakdown derived dynamically from the data files.
# CHG-MW-039 (project-manager recommendations, 29 Dec 2026; method changes take effect only with
# the owner's explicit GO naming them):
#   * Phase-2 coverage gate retired: all outlets use the same n thresholds (METHODOLOGY 6.4).
#   * "Scored" split into "Scored" (n >= 10) and "Scored (provisional)" (n 5-9).
#   * Free-text and free-portion counts reported separately (METHODOLOGY 5a.5).
#   * Pre-10-Dec paywalled, teaser-only and Wayback rows without shown findings are excluded
#     from coded counts; duplicate canonical article URLs within an outlet are counted once.
SAMPLE_LABELS = {
    "earlier": "Earlier coding (before the locked draws)",
    "neutral_random_v1": "neutral_random_v1 (1 May to 20 Nov 2026)",
    "neutral_random_v2": "neutral_random_v2 (20 Nov to 10 Dec 2026)",
    "neutral_random_v4": "neutral_random_v4 (10 to 15 Dec 2026)",
    "neutral_random_v5": "neutral_random_v5 (15 to 22 Dec 2026)",
    "neutral_random_v6": "neutral_random_v6 (22 to 29 Dec 2026)",
    "error_watch": "Error watch (purposive)",
    "public_posts": "Public posts (X)",
}
STATUS_SCORED = "Scored"
STATUS_SCORED_PROVISIONAL = "Scored (provisional)"
STATUS_GATED = "Scores held by the coverage gate"
STATUS_BELOW = "Findings-only below threshold"
STATUS_COLLECTED = "Collected, not yet coded"
STATUS_NOT_COLLECTED = "Not yet collected"
STATUS_REGISTERED_NOT_COLLECTED = "Registered, not yet collected"
STATUS_CLOSED = "Closed; archive only"
COUNT_KEYS = (
    "articles_coded_free_text",
    "articles_coded_free_portion",
    "coded_clean_free_text",
    "coded_clean_free_portion",
    "findings_shown_free_text",
    "findings_shown_free_portion",
    "excluded_paywalled",
)


def sample_sort_key(sample_name):
    """Dynamic ordering for sample names so neutral_random_v7+ appear automatically in order."""
    if sample_name == "earlier":
        return (0, 0, "")
    m = re.fullmatch(r"neutral_random_v(\d+)", sample_name or "")
    if m:
        return (1, int(m.group(1)), sample_name)
    if sample_name == "error_watch":
        return (2, 0, "")
    if sample_name == "public_posts":
        return (3, 0, "")
    return (4, 0, sample_name or "")


def sample_label(sample_name):
    return SAMPLE_LABELS.get(sample_name, sample_name)


def article_sample(article, pid):
    """Sample an article row belongs to. Draw rows follow algorithm_id (News24 v2 locked
    tries and replacement-sequence tries carry algorithm_id neutral_random_v2)."""
    if pid in WATCH:
        return "error_watch"
    algo = (article.get("algorithm_id") or "").strip()
    if re.fullmatch(r"neutral_random_v\d+", algo):
        return algo
    if algo:
        # An algorithm_id that is not neutral_random_vN is an unknown sample: shown under its own
        # name in the breakdown (never silently folded into earlier coding or a draw flag).
        return algo
    for k, v in article.items():
        if v and re.fullmatch(r"v\d+_draw", k):
            return f"neutral_random_{k[:-5]}"
    return "earlier"


def article_is_excluded_paywalled(article, has_shown_finding):
    """True for pre-10-Dec paywalled, teaser-only, or Wayback/archive rows with no shown finding.

    Under METHODOLOGY 5a, only live free full-text articles and live free-portion articles
    (visible_scope == 'free_portion') count as coded. Pre-10-Dec metadata/teaser rows and
    Wayback copies without a shown finding stay excluded until re-opened.
    """
    if has_shown_finding:
        return False
    acc = (article.get("access") or "").strip()
    if article.get("visible_scope") == "free_portion":
        # A free-portion row read from an archive or cache copy is not a live free portion
        # (METHODOLOGY 5a.3: no archive or cache workaround), so it is not counted as coded.
        return bool(re.search(r"wayback|archive|cache", acc, re.I))
    if acc in FREE_ACCESS:
        return False
    if not acc:
        note = ((article.get("access_note") or "") + " " + (article.get("note") or "")).lower()
        return ("paywall" in note) or ("wayback" in note)
    return True


def sample_draw_dates() -> dict:
    """Sample name -> draw registration date (registered_at_sast) from data/sampling/*.json."""
    dates = {}
    folder = DATA / "sampling"
    if folder.is_dir():
        for path in sorted(folder.glob("*.json")):
            rule = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(rule, dict):
                continue
            algo = (rule.get("algorithm_id") or "").strip()
            day = (rule.get("registered_at_sast") or "").strip()[:10]
            if algo and day:
                dates[algo] = min(day, dates[algo]) if algo in dates else day
    return dates


def duplicate_sample_key(sample_name, draw_dates):
    """Order used to choose the sample of a URL coded in more than one sample.

    Earlier coding predates the locked draws and comes first. Then come samples with a
    recorded draw date, earliest first. Samples with no recorded draw date come last.
    Ties are broken by the sample name (plain string order).
    """
    if sample_name == "earlier":
        return (0, "", sample_name)
    if sample_name in draw_dates:
        return (1, draw_dates[sample_name], sample_name)
    return (2, "", sample_name)


def outlet_sample_counts(pid, doc, excluded_ids):
    """Per-sample counts for one outlet, keeping free-text and free-portion separate (5a.5).

    articles_coded_free_text: live free full-text articles coded (deduped by URL within outlet).
    articles_coded_free_portion: locked articles coded from their visible free portion only.
    coded_clean_free_text / coded_clean_free_portion: counted coded articles with no finding
      recorded (shown or excluded), split by visible scope (METHODOLOGY 5a.5).
    findings_shown_free_text: rendered findings with visible_scope != 'free_portion'.
    findings_shown_free_portion: rendered findings with visible_scope == 'free_portion'.
    excluded_paywalled: findings excluded under data/paywall_exclusions.csv.
    """
    arts = {a["id"]: a for a in doc.get("articles", [])}
    by_article = defaultdict(list)
    for f in doc.get("findings", []):
        if f.get("article_id"):
            by_article[f["article_id"]].append(f["id"])
    out = defaultdict(Counter)
    # One entry per canonical URL (norm_url: trimmed, trailing slash removed, lower case),
    # even when several rows for the same URL carry shown findings.
    groups = {}
    order = []
    draw_dates = None
    for a in arts.values():
        ids = by_article.get(a["id"], [])
        shown = [i for i in ids if i not in excluded_ids]
        if article_is_excluded_paywalled(a, bool(shown)):
            out[article_sample(a, pid)]["excluded_paywalled_articles"] += 1
            continue
        key = norm_url(a.get("url")) or ("id:" + a["id"])
        if key not in groups:
            groups[key] = []
            order.append(key)
        groups[key].append(a)
    for key in order:
        rows = groups[key]
        a = rows[0]
        s = article_sample(a, pid)
        if len(rows) > 1:
            if draw_dates is None:
                draw_dates = sample_draw_dates()
            s = min((article_sample(r, pid) for r in rows),
                    key=lambda name: duplicate_sample_key(name, draw_dates))
        out[s]["duplicate_urls_skipped"] += len(rows) - 1
        fp = any(r.get("visible_scope") == "free_portion" for r in rows)
        if fp:
            out[s]["articles_coded_free_portion"] += 1
        else:
            out[s]["articles_coded_free_text"] += 1
        if not any(by_article.get(r["id"]) for r in rows):
            out[s]["coded_clean_free_portion" if fp else "coded_clean_free_text"] += 1
    for f in doc.get("findings", []):
        a = arts.get(f.get("article_id"))
        if a is not None:
            s = article_sample(a, pid)
        elif f.get("public_post_id"):
            s = "public_posts"
        else:
            s = "earlier"
        if f["id"] in excluded_ids:
            out[s]["excluded_paywalled"] += 1
        elif f.get("visible_scope") == "free_portion":
            out[s]["findings_shown_free_portion"] += 1
        else:
            out[s]["findings_shown_free_text"] += 1
    return {k: dict(v) for k, v in out.items()}


def collector_meta():
    path = DATA / "collectors.json"
    if not path.is_file():
        return {}
    config = json.loads(path.read_text(encoding="utf-8"))
    return method_flags.active_collector_config(config, current_flags()).get("outlets", {})


def terms_inactive_outlets():
    """Configured outlets whose automated collection is inactive under publisher robots or terms."""
    path = DATA / "collectors.json"
    if not path.is_file():
        return {}
    config = json.loads(path.read_text(encoding="utf-8"))
    flags = {name: True for name in method_flags.FLAGS}
    out = {}
    for oid, cfg in (config.get("outlets") or {}).items():
        terms = cfg.get("terms_checked")
        if isinstance(terms, dict) and (
            terms.get("automated_collection") == "forbidden"
            or terms.get("owner_decision") == "keep automated collection paused"
        ) and not method_flags.outlet_active(oid, flags, config):
            out[oid] = cfg
    return out


def collector_outlets():
    return set(collector_meta())


def outlet_has_coded_data(counts_by_sample):
    for c in (counts_by_sample or {}).values():
        if any(c.get(k, 0) > 0 for k in (
            "articles_coded_free_text",
            "articles_coded_free_portion",
            "findings_shown_free_text",
            "findings_shown_free_portion",
        )):
            return True
    return False


def drawn_outlets():
    """Outlet ids that appear in a committed sample draw or fetch-status table.

    Being configured in data/collectors.json does not mean a draw has run. An outlet
    counts as collected only once a draw or fetch-status row for it exists.
    """
    found = set()
    folder = DATA / "sampling"
    if not folder.is_dir():
        return found
    for path in sorted(folder.glob("*.csv")):
        if "draw" not in path.name and "fetch_status" not in path.name:
            continue
        with path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                oid = (row.get("outlet_id") or "").strip()
                if oid:
                    found.add(oid)
    return found


def outlet_status(pid, pub, fs, collected, has_coded=None, drawn=None, flags=None):
    if flags is None:
        flags = current_flags()
    if pid in PHASE2 and not flags["coverage_gate_retired"]:
        return STATUS_GATED
    if has_coded is None:
        has_coded = pid in FINDINGS_FILES
    if has_coded:
        rows = scorecards(fs)
        if any(r["flag"] == "full" for r in rows):
            return STATUS_SCORED
        if any(r["flag"] == "provisional" for r in rows):
            return STATUS_SCORED_PROVISIONAL if flags["status_split"] else STATUS_SCORED
        return STATUS_BELOW
    if pub.get("status") == "closed":
        return STATUS_CLOSED
    if drawn is None:
        drawn = drawn_outlets()
    if pid in drawn:
        return STATUS_COLLECTED
    if pid in collected:
        return STATUS_REGISTERED_NOT_COLLECTED
    return STATUS_NOT_COLLECTED


# ------------------------------------------------ Wave 2 shared groundwork (CHG-MW-035)
# /sitemap.xml and /llms.txt are written by this builder. Indexing stays off: robots.txt
# stays "Disallow: /" and every page keeps noindex, nofollow. The two files are aids for
# readers and AI agents; they are not a request to index.
SITE_URL = "https://mediawatch.grokforum.site"
SITEMAP_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
# Paths never listed in the sitemap: the error page, change records and raw data files.
SITEMAP_EXCLUDED_FILES = {"404.html"}
SITEMAP_EXCLUDED_DIRS = {"changes", "data"}
LLMS_STATUS = "Status: DRAFT (not indexed; robots.txt Disallow: /; noindex, nofollow)"
LICENCE_LINE = "Software: AGPL-3.0. Data and text: CC BY-SA 4.0."
CONTACT_EMAIL = "privacy@grokforum.site"
# RFC-WD-004 per-portal note: geography is optional for MediaWatch SA.
GEO_KEY_STATUS = "exempt_optional"
GEO_KEY_NOTE = (
    "Geography is optional for MediaWatch SA (RFC-WD-004: no municipal dimension). "
    "The register has no municipal columns, so no geo-ref.lock.json is pinned."
)


def page_url_path(rel):
    """Site-relative URL path for a built HTML page: index.html -> /, x/y/index.html -> /x/y/."""
    rel = Path(rel).as_posix()
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel


def sitemap_pages(out_dir):
    """Sorted built HTML pages for the sitemap, minus 404.html, changes/ and data/."""
    out_dir = Path(out_dir)
    pages = []
    for p in out_dir.rglob("*.html"):
        rel = p.relative_to(out_dir)
        if rel.name in SITEMAP_EXCLUDED_FILES:
            continue
        if rel.parts[0] in SITEMAP_EXCLUDED_DIRS:
            continue
        pages.append(rel.as_posix())
    # Home first, then the rest by URL path.
    return sorted(pages, key=lambda r: (r != "index.html", page_url_path(r)))


def sitemap_xml(out_dir, lastmod):
    """Sitemap 0.9 document. lastmod is the site data date (YYYY-MM-DD), not the build clock,
    so the same inputs give the same file on every rebuild."""
    from xml.sax.saxutils import escape
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(lastmod or "")):
        raise BuildError(f"sitemap lastmod is not an ISO date: {lastmod!r}")
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             f'<urlset xmlns="{SITEMAP_NS}">']
    for rel in sitemap_pages(out_dir):
        loc = escape(SITE_URL + page_url_path(rel))
        lines += ["  <url>", f"    <loc>{loc}</loc>", f"    <lastmod>{lastmod}</lastmod>", "  </url>"]
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def llms_txt(data_as_of):
    """llms.txt for the site root. Static text apart from the data date."""
    u = SITE_URL
    return f"""# MediaWatch SA

> Public register of media bias for or against named public actors in South African publications, with the exact quoted line, the source link and the strongest case on both sides for every finding.

- {LLMS_STATUS}
- Licence: {LICENCE_LINE} Closed or proprietary use requires a written agreement (see COMMERCIAL.md in the project repository). Official and third-party source material remains under its own terms.
- Static HTML. One self-hosted script only shows how fresh the data is; every page reads without it. Drafts are labelled. Findings are subject to the source data (E&OE).
- Data as of: {data_as_of}
- Contact: {CONTACT_EMAIL}

## Pages

- Home: {u}/
- Method: {u}/method/
- Privacy: {u}/privacy/
- Coverage plan: {u}/coverage/
- Corrections and right of reply: {u}/corrections/
- TrustWatch (provisional trust ratings): {u}/trust/
- Sitemap: {u}/sitemap.xml

## Machine-readable data

- Manifest: {u}/manifest.json
- Watch directory dataset catalogue: https://watch.grokforum.site/data/index.json
"""


# ---------------------------------------------------------------- build
def build(out_dir):
    pubs, people, docs, excluded, detected, listed = load()
    drivers_ok = official_drivers()

    items = {}       # key -> item dict
    findings = []    # rendered findings
    excluded_counts = Counter()
    for pid in PILOT + PHASE2 + WATCH:
        doc = docs[pid]
        arts = {a["id"]: a for a in doc.get("articles", [])}
        posts = {p["id"]: p for p in doc.get("public_posts", [])}
        for f in doc["findings"]:
            if f["id"] in excluded:
                excluded_counts[pid] += 1
                continue
            f = dict(f)
            f["publication_id"] = f.get("publication_id") or pid
            for field in ("quote", "url", "steelman_for", "steelman_against", "fact_label", "actor", "direction"):
                if not (f.get(field) or "").strip():
                    raise BuildError(f"{f['id']}: missing {field}")
            if f["fact_label"] not in ALLOWED_LABELS:
                raise BuildError(f"{f['id']}: fact label {f['fact_label']!r} not allowed")
            if f["direction"] not in ("FOR", "AGAINST"):
                raise BuildError(f"{f['id']}: direction {f['direction']!r}")
            f["_driver_pending"] = f["driver"] not in drivers_ok
            if f.get("article_id") and f["article_id"] in arts:
                a = arts[f["article_id"]]
                key = ("a", a["id"])
                items.setdefault(key, {
                    "kind": "article", "id": a["id"], "pub": pid,
                    "title": a.get("headline") or a.get("title") or a["id"],
                    "url": a["url"], "byline": a.get("byline") or "",
                    "person_id": a.get("person_id"),
                    "date": date_of(a, "published_at_sast", "published_at"),
                    "frame": a.get("sample_frame"),
                    "access": ACCESS_NOTES.get(a.get("access"), "Free to read when coded."),
                    "anonymised": bool(a.get("anonymised")),
                    "child_identifying_slug": bool(a.get("child_identifying_slug")),
                    "link_text_masked": bool(a.get("link_text_masked")),
                    "findings": []})
            elif f.get("public_post_id") and f["public_post_id"] in posts:
                p = posts[f["public_post_id"]]
                key = ("x", p["id"])
                items.setdefault(key, {
                    "kind": "post", "id": p["id"], "pub": pid,
                    "title": f"Public post on {p.get('platform', 'x').upper()}",
                    "url": p["url"], "byline": "", "person_id": p.get("person_id"),
                    "date": post_time_sast(p),
                    "frame": p.get("sample_frame"),
                    "access": "Public post: free to view.", "post": p, "findings": []})
            else:
                key = ("f", f["id"])
                items.setdefault(key, {
                    "kind": "item", "id": f["id"], "pub": pid, "title": "Source item",
                    "url": f["url"], "byline": f.get("byline") or "", "person_id": f.get("person_id"),
                    "date": date_of(f, "published_at_sast", "published_at"), "frame": f.get("sample_frame"),
                    "access": "Free to read when coded.",
                    "link_text_masked": bool(f.get("link_text_masked")), "findings": []})
            f["_item"] = key
            f["_person"] = f.get("person_id") or items[key]["person_id"]
            items[key]["findings"].append(f)
            findings.append(f)

        # v1 draw articles, including coded-and-clean rows with no finding
        for a in doc.get("articles", []):
            if not a.get("v1_draw"):
                continue
            key = ("a", a["id"])
            items.setdefault(key, {
                "kind": "article", "id": a["id"], "pub": pid,
                "title": a.get("headline") or a.get("title") or a["id"],
                "url": a["url"], "byline": a.get("byline") or "",
                "person_id": a.get("person_id"),
                "date": date_of(a, "published_at_sast", "published_at"),
                "frame": a.get("sample_frame"),
                "access": ACCESS_NOTES.get(a.get("access"), "Free to read when coded."),
                "anonymised": bool(a.get("anonymised")),
                "child_identifying_slug": bool(a.get("child_identifying_slug")),
                "link_text_masked": bool(a.get("link_text_masked")),
                "findings": []})
            items[key]["anonymised"] = items[key].get("anonymised") or bool(a.get("anonymised"))
            items[key]["child_identifying_slug"] = (
                items[key].get("child_identifying_slug") or bool(a.get("child_identifying_slug"))
            )
            items[key]["link_text_masked"] = items[key].get("link_text_masked") or bool(a.get("link_text_masked"))
            items[key]["v1_draw"] = True
            items[key]["replaced"] = "Replacement depth" in (a.get("note") or "")

    git_sha, run_id = build_identity()
    source_dates = []
    for f in findings:
        source_dates.append(to_sast_date(f.get("published_at_sast") or f.get("published_at")))
    for it in items.values():
        # items store a display date; recover a date prefix if it is ISO-like
        source_dates.append(to_sast_date(it.get("date")))
    source_dates = [d for d in source_dates if d]
    if not source_dates:
        raise BuildError("no dated rendered finding: the data date cannot be derived")
    data_date = max(source_dates)
    built_at = now_sast().isoformat(timespec="seconds")
    build_meta = {
        "git_sha": git_sha,
        "git_sha_short": (git_sha[:7] if git_sha else "unknown"),
        "run_id": run_id,
        "built_at_sast": built_at,
        "data_date": data_date,
        "data_refreshed_sast": H.iso_sast(H.from_data_date(data_date)),
        "data_cadence": H.CADENCE,
    }

    if out_dir.exists():
        shutil.rmtree(out_dir)
    (out_dir / "assets").mkdir(parents=True)
    shutil.copy2(SITE_SRC / "assets" / "style.css", out_dir / "assets" / "style.css")
    shutil.copy2(SITE_SRC / "assets" / "health-line.js", out_dir / "assets" / "health-line.js")
    (out_dir / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")

    def write(rel, title, body, crumbs=(), counter=False, trust_checked=None):
        depth = rel.count("/")
        path = out_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(page(title, body, depth, crumbs, build_meta=build_meta, counter=counter,
                             trust_checked=trust_checked), encoding="utf-8")

    def item_href(key):
        kind, iid = key
        return {"a": "a", "x": "x", "f": "i"}[kind] + f"/{slug(iid)}/index.html"

    def person_name(pid_):
        p = people.get(pid_)
        return p["full_name"] if p else None

    # ---- home (Publications view, CHG-MW-038 / CHG-MW-039)
    coll_meta = collector_meta()
    collected = set(coll_meta)
    drawn = drawn_outlets()
    per_outlet = {}
    for pid in FINDINGS_FILES:
        per_outlet[pid] = outlet_sample_counts(pid, docs[pid], excluded)
    count_keys = COUNT_KEYS

    def totals(pid):
        t = Counter()
        for c in per_outlet.get(pid, {}).values():
            t.update(c)
        return t

    flags = current_flags()
    terms_inactive = terms_inactive_outlets()
    manual_notes = {}
    for oid, cfg in terms_inactive.items():
        if (cfg.get("terms_checked") or {}).get("owner_decision") == "keep automated collection paused":
            manual_notes[oid] = "Not automatically collected (publisher robots/terms)"

    def status_of(pid):
        return outlet_status(
            pid,
            pubs[pid],
            [f for f in findings if f["publication_id"] == pid],
            collected,
            has_coded=outlet_has_coded_data(per_outlet.get(pid)),
            drawn=drawn,
            flags=flags,
        )

    coded_ids = [pid for pid in pubs if outlet_has_coded_data(per_outlet.get(pid))]
    other_ids = [pid for pid in pubs if pid not in coded_ids]
    order = {STATUS_SCORED: 0, STATUS_SCORED_PROVISIONAL: 1, STATUS_BELOW: 2, STATUS_GATED: 3}
    coded_ids.sort(key=lambda pid: (order.get(status_of(pid), 9), list(pubs).index(pid)))

    main_rows = []
    for pid in coded_ids:
        t = totals(pid)
        st = status_of(pid)
        main_rows.append(
            f'<tr data-outlet="{e(pid)}"><td><a href="p/{slug(pid)}/index.html">{e(pubs[pid]["name"])}</a></td>'
            f'<td>{e(pubs[pid].get("owner_group"))}</td>'
            + "".join(f'<td class="num" data-count="{k}">{t[k]}</td>' for k in count_keys)
            + f'<td data-status="{e(st)}">{e(st)}'
            + (f'<br><span class="note">{e(manual_notes[pid])}</span>' if pid in manual_notes else '')
            + '</td></tr>'
        )
    grand = Counter()
    for pid in coded_ids:
        grand.update(totals(pid))
    main_rows.append(
        '<tr data-outlet="__total__"><td><strong>All outlets with coded data</strong></td><td></td>'
        + "".join(f'<td class="num" data-count="{k}"><strong>{grand[k]}</strong></td>' for k in count_keys)
        + '<td></td></tr>'
    )

    samples_present = sorted(
        {sname for pid in coded_ids for sname in per_outlet.get(pid, {})},
        key=sample_sort_key,
    )
    breakdown_rows = []
    for pid in coded_ids:
        for sname in samples_present:
            c = per_outlet.get(pid, {}).get(sname)
            if not c or not any(c.get(k, 0) > 0 for k in count_keys):
                continue
            breakdown_rows.append(
                f'<tr data-outlet="{e(pid)}" data-sample="{e(sname)}"><td>{e(pubs[pid]["name"])}</td>'
                f'<td>{e(sample_label(sname))}</td>'
                + "".join(f'<td class="num" data-count="{k}">{c.get(k, 0)}</td>' for k in count_keys)
                + '</tr>'
            )

    other_rows = []
    for pid in other_ids:
        st = status_of(pid)
        if pid in manual_notes:
            st = manual_notes[pid]
        if pid in collected:
            vs = coll_meta[pid].get("visible_scope")
            coll = "Yes (free portion)" if vs == "free_portion" else "Yes"
        else:
            coll = "No"
        other_rows.append(
            f'<tr data-outlet="{e(pid)}"><td>{e(pubs[pid]["name"])}</td>'
            f'<td>{e(pubs[pid].get("owner_group"))}</td><td>{coll}</td>'
            f'<td data-status="{e(st)}">{e(st)}</td></tr>'
        )
    n_coded = len(coded_ids)
    n_listed = len(pubs)
    n_collected = len(collected)
    as_of = day_label(data_date)
    status_legend_lines = []
    if flags["status_split"]:
        status_legend_lines += [
            f'<li><strong>{STATUS_SCORED}:</strong> at least one named actor reaches the full threshold (<em>n</em> &ge; 10) on the outlet\'s scorecard.</li>',
            f'<li><strong>{STATUS_SCORED_PROVISIONAL}:</strong> no named actor reaches <em>n</em> = 10, and at least one reaches the provisional threshold (<em>n</em> 5&ndash;9).</li>',
        ]
    else:
        status_legend_lines.append(
            f'<li><strong>{STATUS_SCORED}:</strong> at least one named actor reaches the provisional threshold (<em>n</em> 5&ndash;9) or the full threshold (<em>n</em> &ge; 10) on the outlet\'s scorecard.</li>'
        )
    status_legend_lines.append(
        f'<li><strong>{STATUS_BELOW}:</strong> no named actor reaches <em>n</em> = 5, so findings are shown and no score is published.</li>'
    )
    if not flags["coverage_gate_retired"]:
        status_legend_lines.append(
            f'<li><strong>{STATUS_GATED}:</strong> Scores for Daily Maverick, GroundUp and The Citizen are currently withheld. Their recorded articles and any findings are shown. Outlet and per-actor scores are <strong>not published</strong> at present. It has not yet been decided whether this restriction will continue.</li>'
        )
    status_legend = "\n".join(status_legend_lines)
    if flags["free_portion_sampling_active"]:
        free_portion_note = "Outlets marked &ldquo;Yes (free portion)&rdquo; are mostly paywalled and are enabled for sampling on the free portion a non-subscriber sees, with free-text and free-portion counts reported separately."
    else:
        free_portion_note = "The proposed sampling of mostly paywalled outlets on their free portion is not active."
    home = f"""<h1>South African media bias register</h1>
<p>MediaWatch SA records bias <strong>for or against named actors</strong> (parties, governments, organisations and public figures in their public role). Each finding quotes the exact line, links the source, gives a fact label and sets out the strongest case on both sides.</p>
<p>Data as of {e(as_of)}. This page lists all {n_listed} outlets in the publication register. {n_coded} have coded data, summed over every sample coded so far, and {n_collected} are configured in the weekly collector for future draws. The register covers South African media on an ongoing weekly basis; see the <a href="coverage/index.html">coverage plan</a>.</p>
<h2>All outlets with coded data</h2>
<table id="outlets-coded"><thead><tr><th>Publication</th><th>Owner group</th><th class="num">Free-text coded</th><th class="num">Free-portion coded</th><th class="num">Coded clean (free text)</th><th class="num">Coded clean (free portion)</th><th class="num">Findings (free text)</th><th class="num">Findings (free portion)</th><th class="num">Excluded (paywalled)</th><th>Status</th></tr></thead>
<tbody>{"".join(main_rows)}</tbody></table>
<p class="note">Free-text and free-portion counts are reported in separate columns and never blended (METHODOLOGY &sect;5a.5). Every counted coded article is either coded clean (no finding recorded) or has one or more shown findings; one article can carry several findings, and public-post findings are counted under findings shown rather than coded articles. Pre-10-December paywalled, teaser-only and Wayback rows without a shown finding are excluded from coded counts, and duplicate canonical URLs within an outlet are counted once. A URL coded in more than one sample is counted under earlier coding if any row is earlier coding, otherwise under the sample with the earliest draw date, then the alphabetically first sample name; samples without a recorded draw date come last. &ldquo;Excluded (paywalled)&rdquo; counts findings (not articles) excluded under the pre-10-December paywall rule.</p>
<h2>Status</h2>
<ul>
{status_legend}
</ul>
<h2>Breakdown by sample</h2>
<table id="outlets-by-sample"><thead><tr><th>Publication</th><th>Sample</th><th class="num">Free-text coded</th><th class="num">Free-portion coded</th><th class="num">Coded clean (free text)</th><th class="num">Coded clean (free portion)</th><th class="num">Findings (free text)</th><th class="num">Findings (free portion)</th><th class="num">Excluded (paywalled)</th></tr></thead>
<tbody>{"".join(breakdown_rows)}</tbody></table>
<p class="note">News24 <code>neutral_random_v2</code> includes the locked draw slots and the replacement-sequence tries coded from the free portion (owner decision, 10 Dec 2026). The replacement sequence is not a random draw. Public-post findings are listed on their own row because they are not articles.</p>
<h2>Registered outlets without coded data yet</h2>
<table id="outlets-not-coded"><thead><tr><th>Publication</th><th>Owner group</th><th>In the collector</th><th>Status</th></tr></thead>
<tbody>{"".join(other_rows)}</tbody></table>
<p class="note">These outlets are in the publication register and have no coded articles or findings yet. {free_portion_note}</p>"""
    write("index.html", "Publications", home, counter=True)

    # ---- publication pages
    for pid in PILOT + PHASE2 + WATCH:
        pub = pubs[pid]
        fs = [f for f in findings if f["publication_id"] == pid]
        writers = Counter(f["_person"] for f in fs if f["_person"])
        wrows = []
        for wid, cnt in sorted(writers.items(), key=lambda kv: (-kv[1], kv[0])):
            p = people.get(wid)
            byl = next((f.get("byline") or items[f["_item"]]["byline"] for f in fs if f["_person"] == wid
                        and (f.get("byline") or items[f["_item"]]["byline"])), wid)
            name = p["full_name"] if p else byl
            role = p["role"] if p else "Journalist (byline)"
            wrows.append(f'<tr><td><a href="../../w/{slug(wid)}/index.html">{e(name)}</a></td><td>{e(role)}</td><td class="num">{cnt}</td></tr>')
        unlinked = [f for f in fs if not f["_person"]]
        by_frame = defaultdict(list)
        for f in fs:
            by_frame[f.get("sample_frame") or "unrecorded"].append(f)
        frame_html = []
        for fr in sorted(by_frame):
            frame_html.append(f'<h3>{e(fr)} <span class="note">({e(FRAME_NOTES.get(fr, ""))})</span></h3>'
                              + findings_table(by_frame[fr], "../../"))
        st = v1_sample_stats(docs[pid], excluded) if pid in PILOT + PHASE2 else None
        sample_dl = ""
        sample_list = ""
        if st is not None:
            sample_dl = (
                f'<dt>v1 sample size</dt><dd>{st["coded"]} articles coded from the locked '
                f'<code>neutral_random_v1</code> draw (1 May&ndash;20 Nov 2026). '
                f'{st["clean"]} coded clean (no finding). {st["findings"]} finding(s) in this sample. '
                f'{st["replaced"]} slot(s) used a pre-registered replacement after a paywalled or unusable first URL.</dd>'
            )
            v1_items = [it for it in items.values() if it["pub"] == pid and it.get("v1_draw")]
            v1_items.sort(key=lambda it: (it.get("date") or "", it["id"]))
            rows = []
            for it in v1_items:
                nfind = len(it["findings"])
                status = f'{nfind} finding(s)' if nfind else 'coded clean'
                rows.append(
                    f'<tr><td><a href="../../{item_href(("a", it["id"]))}">{e(trim(it["title"], 80))}</a></td>'
                    f'<td>{e(it.get("date") or "")}</td><td>{e(it.get("byline") or "")}</td>'
                    f'<td>{status}</td></tr>'
                )
            sample_list = (
                '<h2>v1 sample (including coded-and-clean articles)</h2>'
                '<p class="note">Each of these articles was fetched free and coded under METHODOLOGY 0.5. '
                'Clean rows count in the sample denominator and do not produce a finding.</p>'
                '<table><thead><tr><th>Article</th><th>Date (SAST)</th><th>Byline</th><th>Coding</th></tr></thead>'
                f'<tbody>{"".join(rows)}</tbody></table>'
            )
        pub_status = status_of(pid)
        pub_totals = totals(pid)
        if pid in PHASE2 and not flags["coverage_gate_retired"]:
            gate = (
                '<p class="note"><strong>Phase 2 (not yet past the coverage gate).</strong> '
                'Findings from the coded samples are shown. Outlet and per-actor scores '
                'are not published until the owner signs off that the first articles and ratings have been reviewed.</p>'
            )
            score_block = (
                '<h2>Scores not published</h2>'
                '<p>This outlet is in phase 2 and is not yet past the coverage gate. '
                'Findings are listed below. A later owner sign-off that the first articles and ratings have been '
                'reviewed is required before scores are published.</p>'
            )
        else:
            gate = ""
            score_block = "<h2>Scorecard by named actor</h2>\n" + scorecard_table(scorecards(fs), "publication")
        body = f"""<h1>{e(pub['name'])}</h1>
{gate}
<dl class="ev"><dt>Status</dt><dd data-status="{e(pub_status)}">{e(pub_status)}</dd>{('<dt>Collection</dt><dd>' + e(manual_notes[pid]) + '</dd>') if pid in manual_notes else ''}
<dt>Website</dt><dd><a href="{e(pub['url'])}" rel="nofollow noopener">{e(pub['url'])}</a></dd>
<dt>Owner group</dt><dd>{e(pub.get('owner_group'))} <span class="badge">{e(pub.get('owner_fact_label'))}</span></dd>
<dt>Editor</dt><dd>{e(pub.get('editor_in_chief'))}{editor_sources(pub)}</dd>
<dt>Coded articles</dt><dd>{pub_totals["articles_coded_free_text"]} free text, {pub_totals["articles_coded_free_portion"]} free portion ({pub_totals["coded_clean_free_text"]} free text coded clean, {pub_totals["coded_clean_free_portion"]} free portion coded clean)</dd>
{sample_dl}
<dt>Excluded (paywalled)</dt><dd>{excluded_counts[pid]} finding(s) rested on paywalled pieces and are not shown or scored.</dd></dl>
{score_block}
{sample_list}
<h2>Writers and editors</h2>
<table><thead><tr><th>Name</th><th>Public role</th><th class="num">Findings</th></tr></thead><tbody>{''.join(wrows)}</tbody></table>
{('<p class="note">' + str(len(unlinked)) + ' finding(s) on items without a linked individual byline are listed below by sample frame.</p>') if unlinked else ''}
<h2>Findings by sample frame</h2>
{''.join(frame_html)}"""
        write(f"p/{slug(pid)}/index.html", pub["name"], body, [("Publications", "index.html"), (pub["name"], None)])

    # ---- writer pages
    by_person = defaultdict(list)
    for f in findings:
        if f["_person"]:
            by_person[f["_person"]].append(f)
    for wid, fs in by_person.items():
        p = people.get(wid)
        if not p:
            # Bylined journalist not yet in people.csv: use the published byline, public role only.
            byline = next((f.get("byline") or items[f["_item"]]["byline"] for f in fs
                           if f.get("byline") or items[f["_item"]]["byline"]), None)
            if not byline:
                raise BuildError(f"person {wid} not in people.csv and no byline")
            p = {"id": wid, "full_name": byline, "role": "Journalist (byline)",
                 "publication_id": fs[0]["publication_id"], "x_handle": "", "x_handle_source_url": ""}
            people[wid] = p
        pub = pubs.get(p.get("publication_id") or fs[0]["publication_id"])
        handle = (p.get("x_handle") or "").strip()
        handle_html = (f'<dt>Public X account</dt><dd><a href="https://x.com/{e(handle)}" rel="nofollow noopener">@{e(handle)}</a>{x_availability_html(p)}</dd>'
                       if handle and p.get("x_handle_source_url") else "")
        its = []
        for key in dict.fromkeys(f["_item"] for f in fs):
            it = items[key]
            its.append(f'<tr><td><a href="../../{item_href(key)}">{e(trim(it["title"], 110))}</a></td><td>{e(it["kind"])}</td>'
                       f'<td>{e(it["date"])}</td><td class="num">{sum(1 for f in fs if f["_item"] == key)}</td></tr>')
        if flags["coverage_gate_retired"]:
            gate = ""
            score_block = "<h2>Scorecard by named actor</h2>\n" + scorecard_table(scorecards(fs, person_level=True), "person")
        else:
            scored_fs = [f for f in fs if f.get("publication_id") not in PHASE2]
            phase2_fs = [f for f in fs if f.get("publication_id") in PHASE2]
            if phase2_fs and not scored_fs:
                gate = (
                    '<p class="note"><strong>Phase 2 (not yet past the coverage gate).</strong> '
                    'Findings from the coded samples are shown. Outlet and per-actor scores '
                    'are not published until the owner signs off that the first articles and ratings have been reviewed.</p>'
                )
                score_block = (
                    '<h2>Scores not published</h2>'
                    '<p>This writer\'s findings in this sample are from a phase-2 outlet and '
                    'are not yet past the coverage gate. Findings are listed below. A later '
                    'owner sign-off that the first articles and ratings have been reviewed is required before scores '
                    'are published.</p>'
                )
            else:
                gate = ""
                if phase2_fs:
                    gate = (
                        '<p class="note"><strong>Phase 2 findings on this page are listed but not '
                        'scored</strong> until the owner signs off that the first articles and ratings have been reviewed.</p>'
                    )
                score_block = (
                    "<h2>Scorecard by named actor</h2>\n"
                    + scorecard_table(scorecards(scored_fs or fs, person_level=True), "person")
                )
        body = f"""<h1>{e(p['full_name'])}</h1>
{gate}
<dl class="ev"><dt>Public role</dt><dd>{e(p['role'])}{(' &middot; ' + e(pub['name'])) if pub else ''}</dd>{handle_html}</dl>
{score_block}
<h2>Articles and public posts</h2>
<table><thead><tr><th>Item</th><th>Type</th><th>Date (SAST)</th><th class="num">Findings</th></tr></thead><tbody>{''.join(its)}</tbody></table>
<h2>Findings</h2>
{findings_table(fs, '../../')}"""
        crumbs = [("Publications", "index.html")]
        if pub:
            crumbs.append((pub["name"], f"p/{slug(pub['id'])}/index.html"))
        crumbs.append((p["full_name"], None))
        write(f"w/{slug(wid)}/index.html", p["full_name"], body, crumbs)

    # ---- item pages
    for key, it in items.items():
        pub = pubs[it["pub"]]
        pname = person_name(it["person_id"]) if it["person_id"] else None
        who = (f'<a href="../../w/{slug(it["person_id"])}/index.html">{e(pname)}</a>' if pname else e(it["byline"] or "Not linked"))
        item_extra = ""
        notes = list(dict.fromkeys(availability_note_html(f, it, people) for f in it["findings"]))
        notes = [n for n in notes if n]
        for n in notes:  # every distinct note; identical notes are shown once
            item_extra += f'<dt>Source status</dt><dd class="availability-note">{n}</dd>'
        post = it.get("post") or {}
        if post.get("original_post_url"):
            item_extra += (
                f'<dt>Original post</dt><dd>By {e(post.get("original_post_author") or "its author")}, read on '
                f'{day_label(post.get("original_post_read_on"))}: '
                f'<blockquote class="quote">{e(post.get("original_post_text") or "")}</blockquote>'
                f'{source_anchor(post["original_post_url"])}</dd>')
        body = f"""<h1>{e(it['title'])}</h1>
<dl class="ev"><dt>Publication</dt><dd>{e(pub['name'])}</dd>
<dt>{'Account' if it['kind'] == 'post' else 'Byline'}</dt><dd>{who}</dd>
<dt>Date (SAST)</dt><dd>{e(it['date'])}</dd>
<dt>Source</dt><dd>{source_cell(it['url'], outlet_date_label(pub['name'], it['date']) if link_text_is_masked(it) else None)}</dd>
<dt>Sample frame</dt><dd>{e(it['frame'] or '-')}</dd>
<dt>Access</dt><dd>{e(it['access'])}</dd>{item_extra}</dl>
<h2>Findings on this item</h2>
{(('<p class="note">Coded clean: no FOR/AGAINST driver fired. This article counts in the sample denominator.</p>') if it.get('v1_draw') and not it['findings'] else '')}
{findings_table(it['findings'], '../../') if it['findings'] else ''}"""
        crumbs = [("Publications", "index.html"), (pub["name"], f"p/{slug(pub['id'])}/index.html")]
        if pname:
            crumbs.append((pname, f"w/{slug(it['person_id'])}/index.html"))
        crumbs.append((trim(it["title"], 60), None))
        write(item_href(key), it["title"], body, crumbs)

    # ---- finding pages
    for f in findings:
        it = items[f["_item"]]
        pub = pubs[f["publication_id"]]
        pname = person_name(f["_person"]) if f["_person"] else None
        ctx = ""
        if f.get("target_inferred") and f.get("target_context_quote"):
            ctx = (f'<dt>Context line (actor inferred)</dt><dd><blockquote class="quote context-quote">'
                   f'{e(f["target_context_quote"])}</blockquote></dd>')
        score_note = STATUS_NOTES.get(f.get("accountability_status") or "bias", "")
        av = availability_note_html(f, it, people)
        availability_row = f'<dt>Source status</dt><dd class="availability-note">{av}</dd>\n' if av else ""
        scope_row = (f'<dt>Visible scope</dt><dd class="free-portion-note"><span class="badge free-portion">free portion</span> '
                     f'{e(FREE_PORTION_NOTE)}</dd>\n') if f.get("visible_scope") == "free_portion" else ""
        signed = f.get("signed_score")
        signed_html = fmt_score(float(signed)) if signed is not None else "&ndash; (not counted)"
        body = f"""<h1>Finding {e(f['id'])}</h1>
<article class="finding" data-finding="{e(f['id'])}">
<blockquote class="quote finding-quote">{e(f['quote'])}</blockquote>
<dl class="ev">
<dt>Source</dt><dd>{source_cell(f['url'], outlet_date_label(pub['name'], date_of(f, 'published_at_sast', 'published_at')) if link_text_is_masked(it) else None, 'source-link')}</dd>
{availability_row}{scope_row}<dt>Named actor</dt><dd>{e(f['actor'])}</dd>
<dt>Direction</dt><dd class="{e(f['direction'])}">{e(f['direction'])}</dd>
<dt>Driver</dt><dd>{driver_html(f)}</dd>
<dt>Fact label</dt><dd><span class="badge fact-label">{e(f['fact_label'])}</span></dd>
<dt>Signed score</dt><dd>{signed_html} <span class="note">This finding&rsquo;s signed weight (&minus;2&hellip;+2), not a mean.</span></dd>
<dt>Status</dt><dd>{e(score_note)}</dd>
<dt>Date (SAST)</dt><dd>{e(date_of(f, 'published_at_sast', 'published_at'))}</dd>
<dt>Writer / account</dt><dd>{e(pname or it['byline'] or 'Not linked')}</dd>
<dt>Item</dt><dd><a href="../../{item_href(f['_item'])}">{e(trim(it['title'], 120))}</a></dd>
<dt>Sample frame</dt><dd>{e(f.get('sample_frame') or '-')}</dd>
{ctx}
<dt>Strongest case for the outlet</dt><dd class="steelman-for">{e(public_text(f['steelman_for']))}</dd>
<dt>Strongest case for the critique</dt><dd class="steelman-against">{e(public_text(f['steelman_against']))}</dd>
</dl>
</article>
<p class="note">Disagree with this finding? See <a href="../../corrections/index.html">corrections and right of reply</a>.</p>"""
        crumbs = [("Publications", "index.html"), (pub["name"], f"p/{slug(pub['id'])}/index.html")]
        if pname:
            crumbs.append((pname, f"w/{slug(f['_person'])}/index.html"))
        crumbs += [(trim(it["title"], 50), item_href(f["_item"])), (f["id"], None)]
        write(f"f/{slug(f['id'])}/index.html", f"Finding {f['id']}", body, crumbs)

    # ---- static pages
    labels = "".join(f"<li><strong>{e(l)}</strong></li>" for l in ALLOWED_LABELS)
    drivers = "".join(f"<li>{e(v)} <code>{e(k)}</code></li>" for k, v in DRIVER_NAMES.items())
    frames = "".join(f"<li><code>{e(k)}</code>: {e(v)}</li>" for k, v in FRAME_NOTES.items())
    if flags["coverage_gate_retired"]:
        coverage_gate_text_method = "The earlier restriction on publishing scores for Daily Maverick, GroundUp and The Citizen ended on 29 Dec 2026. Every outlet with coded data uses these thresholds, which are unchanged."
    else:
        coverage_gate_text_method = "The restriction on publishing scores remains in force: Daily Maverick, GroundUp and The Citizen show findings, but their scores are not yet published."
    method = f"""<h1>Method</h1>
<h2>What is measured</h2>
<p>Each finding answers one question: relative to a <strong>named actor</strong>, does this published line (or a public post by a named newsroom figure) work <strong>FOR</strong> or <strong>AGAINST</strong> that actor, and by which driver? Signed scores run from &minus;2 to +2 per actor.</p>
<h2>Drivers</h2><ul>{drivers}</ul>
<p class="note">Daily Investor and Newsday findings use the official closed driver set. Unofficial names used when the first articles were recorded and classified were changed to the official names; historical weights and signed scores were not rewritten.</p>
<h2>Fact labels (closed set)</h2><ul>{labels}</ul>
<h2>Thresholds</h2>
<p>A score is shown only when <em>n</em> &ge; 10 counted findings for that outlet or writer and actor. With 5&ndash;9 it is marked provisional. Under 5, only the findings are shown. Writer scores drawn only from keyword searches are suppressed.</p>
<p>{coverage_gate_text_method}</p>
<h2>Sample frames</h2><ul>{frames}</ul>
<h2>Paywalled content: what a reader sees</h2>
<p>Most readers live with paywalls, so the view shown here is the view they have. For a paywalled piece we code only what a non-subscriber sees without logging in: the headline, the standfirst, any free paragraphs, and the free summary or social card. Such a finding is marked <em>free portion</em>, quotes only visible text, and says that the full article may differ. We never say that an article omits something, only that the visible portion does. No logins, subscriptions, user-agent spoofing, archive or cache workarounds or paywall bypasses are used, and TLS verification stays on. Findings recorded under the earlier 17 November no-paywall rule stay excluded until the owner decides otherwise.</p>
<h2>Accountability reporting</h2>
<p>Sourced accountability reporting on those in power, with fair right of reply and no loaded driver, is not counted as bias. Such findings stay visible for audit but do not count in the score.</p>
<h2>Official wording vs media wording</h2>
<p>A SAPS or NPA charge sheet records what was charged, not what happened. The charge itself is Proven as a charge; it does not prove or disprove the acts. Each injury or act claim is labelled on its own evidence (for example Alleged if only a family member or lobby group asserts it; Established if hospital records or court testimony back it). A gap in either direction &mdash; downplaying or inflating &mdash; is a framing or omission finding once there is an exact quote and a contrary record.</p>
<p>The same rule applies to official statistics and media reports of them. A misreported official figure is a factual error. The official table figure, checked in the primary release, is Proven. A speech or briefing is a primary record of what was said, but it does not override the statistical tables when the two conflict. This rule is shared with the project's other registers so they all treat official wording consistently.</p>
<h2>Publisher terms</h2>
<p>Automated collection is inactive for TimesLIVE, Sunday Times, Business Day, Sowetan, IOL and The Citizen, whose robots.txt blocks named AI assistant or retrieval agents, and for BizNews, Moneyweb, Netwerk24 and Rapport, whose publisher terms forbid automated collection. Their existing coded data and findings remain. News24 continues to be collected as before: the owner decided on 29 Dec 2026 to accept the risk posed by the 24.com User Rules, which bar robots and devices, and by its robots.txt, which blocks named AI agents. This is a draft, not-for-profit research site; quotes are short excerpts for criticism and review. The project's software is licensed under AGPL-3.0, and its editorial text, methodology, scores and commentary under CC BY-SA 4.0; others may reuse that material, commercially or not, under those licences. These licences do not extend to official or third-party source material, including quoted excerpts. EWN's terms restrict incorporating its material into another work or website, so EWN findings quote only the minimum needed.</p>
<h2>Refresh cadence</h2>
<p>Data as of {e(H.format_data_date(H.from_data_date(data_date)))}. Bias data in the register is updated weekly, normally on Monday mornings (SAST). TrustWatch ratings are re-checked every 6 months. Each weekly run adds a new pre-registered sample and runs the full build and privacy checks before publication.</p>
<h2>Privacy</h2>
<p>Journalists, editors and public figures are named in their public role. Whether a private person may be named is set by the privacy rules below; where this page and those rules differ, the rules apply. See the <a href="../privacy/index.html">privacy page</a>.</p>
{watch_privacy_rules_html()}
{trust_pages.method_section_html()}"""
    write("method/index.html", "Method", method, [("Method", None)])

    contact = '<a href="mailto:privacy@grokforum.site">privacy@grokforum.site</a>'
    corrections = f"""<h1>Corrections and right of reply</h1>
<h2>Bias findings</h2>
<p>If you are a publication, journalist or named actor and believe a finding is wrong, unfair or missing context, you can ask for a correction or submit a reply.</p>
<ul><li>Name the finding ID (for example <code>F-DI-01</code>) and say what is wrong.</li>
<li>Link or attach the evidence you rely on.</li>
<li>Say whether you want your reply published alongside the finding.</li></ul>
<p><strong>Contact:</strong> {contact}</p>
<p>Accepted corrections are recorded as a new, dated score run. Earlier scores are not silently rewritten. Replies to bias findings are never published automatically.</p>
<h2 id="trustwatch">TrustWatch ratings</h2>
<p>For TrustWatch ratings, an outlet or anyone named on a TrustWatch page may respond or ask for a correction by writing to {contact}. If the outlet asks, we will publish its response alongside the score, and we will re-check any score the response affects. You can identify the rating by linking to the <a href="../trust/index.html">TrustWatch outlet page</a> and naming the criterion; no finding ID is needed.</p>"""
    write("corrections/index.html", "Corrections and right of reply", corrections, [("Corrections and right of reply", None)])

    privacy = f"""<h1>Privacy</h1>
<p>MediaWatch SA is a draft public register of South African media bias. This page says what the register publishes, what it does not, and how to ask for a correction or a removal.</p>
<h2>What is published</h2>
<p>The site publishes findings about free, publicly available news articles and public posts. Each finding quotes a published line, links to that source, names the actor the line is for or against, gives a fact label, and sets out the strongest case on both sides.</p>
<p>Journalists, editors and public figures are named only in their public or professional role (for example an editor-in-chief, a bylined journalist, or a public official). Publication names, owner groups and public social-media accounts are shown only where they are already public.</p>
<h2>What is not published</h2>
<p>Private people who appear in a story are named only as the privacy rules below allow: for example, people convicted by a court (rule 2) and dead adults as the source names them (rule 5). Other private people are described by role, initials or a description such as "a man, 34".</p>
<p>The site does not publish private contact details, identity numbers, home addresses, or other personal information of private people. It does not publish the text of paywalled articles beyond short quotes from the free portion. Internal working notes are not rendered.</p>
{watch_privacy_rules_html()}
<h2>How this site treats visitors</h2>
<p>The site uses no cookies. It has no accounts and no forms. It uses one self-hosted script that only shows how fresh the page is; it makes no network calls and sets no cookies or storage; the date shows without it. An image pixel and GoatCounter's official &quot;Views for this page&quot; SVG badge are used on the home page only. The visible badge is fetched from GoatCounter on each home-page view. GoatCounter stores aggregates only: browser, operating system, country-level location, language, and path counts. IP addresses are not stored in the GoatCounter database. GoatCounter keeps an in-memory copy of the IP address and User-Agent for up to 8 hours. Individual pageviews stay off. The public counter setting is used to display the badge. Hosted data is in Finland and Germany; the operator is in Ireland. Every page carries a noindex instruction, and robots.txt disallows crawling, until a separate decision to index.</p>
<h2>Corrections and removal</h2>
<p>If you believe a published finding is wrong, unfair, or names someone who should not be named, you can ask for a correction or a removal. The same route is described on <a href="../corrections/index.html">corrections and right of reply</a>.</p>
<ul>
<li>Name the finding ID or the page address and say what is wrong.</li>
<li>Link or attach the evidence you rely on.</li>
<li>For a removal request, say which name or detail should come down and why (for example, a private person named in error).</li>
</ul>
<p><strong>Contact:</strong> {contact}</p>
<p>Accepted corrections are recorded as a new, dated score run. Earlier scores are not silently rewritten.</p>
<p>If a removal is accepted, the name is taken off the published pages at the next build; earlier copies in the repository history or in caches may still hold it.</p>
<h2>Who is responsible</h2>
<p>The responsible party is GrokForum, which publishes MediaWatch SA. Privacy and correction requests go to {contact}.</p>
<p>You can also complain to the <a href="https://inforegulator.org.za/" rel="nofollow noopener">Information Regulator (South Africa)</a>.</p>"""
    write("privacy/index.html", "Privacy", privacy, [("Privacy", None)])

    if flags["coverage_gate_retired"]:
        coverage_gate_text = (
            'The earlier restriction on publishing scores for some outlets has ended. Every outlet with coded data, including '
            'Daily Maverick, GroundUp and The Citizen, uses the same minimum-sample thresholds in '
            '<a href="../method/index.html">Methodology</a> (<em>n</em> &ge; 10 for a full score, '
            '5&ndash;9 provisional, under 5 findings only). These thresholds are unchanged.'
        )
    else:
        coverage_gate_text = (
            'Scores follow the minimum-sample thresholds in <a href="../method/index.html">Methodology</a> '
            '(<em>n</em> &ge; 10 for a full score, 5&ndash;9 provisional, under 5 findings only). '
            'Scores for Daily Maverick, GroundUp and The Citizen are still withheld; '
            'their findings are shown.'
        )
    if flags["status_split"]:
        coverage_status_text = 'Outlet status distinguishes <strong>Scored</strong> (<em>n</em> &ge; 10), <strong>Scored (provisional)</strong> (<em>n</em> 5&ndash;9) and <strong>Findings-only below threshold</strong>.'
    else:
        coverage_status_text = 'An outlet is shown as <strong>Scored</strong> when at least one named actor reaches the provisional or full threshold (<em>n</em> &ge; 5), and as <strong>Findings-only below threshold</strong> otherwise.'
    if flags["collector_expansion_active"]:
        expansion_text = 'Mail &amp; Guardian, EWN, Maroela Media and Politicsweb are enabled in the weekly collector for future draws. IOL and Sowetan: Not automatically collected (publisher robots/terms). BizNews and Moneyweb are configured but inactive because their publisher terms forbid automated collection. Collection follows a per-outlet terms and robots review recorded in the collector configuration; there is no automatic robots.txt check at fetch time. The collector uses public RSS or a sitemap, with TLS verification on.'
    else:
        expansion_text = 'Adding IOL, Mail &amp; Guardian, EWN, Maroela Media, Sowetan, BizNews, Moneyweb and Politicsweb to the weekly collector awaits owner approval. These outlets are not collected or drawn yet.'
    if flags["free_portion_sampling_active"]:
        free_text = 'The free-portion sampling setting remains on, but free-portion sampling currently covers no active outlet. TimesLIVE, Sunday Times and Business Day: Not automatically collected (publisher robots/terms). Netwerk24 and Rapport are configured for free-portion sampling but inactive because their publisher terms forbid automated collection. The fetcher stores only the free portion a non-subscriber sees for these outlets, and omits hidden and locked content; free-text and free-portion counts are reported separately (METHODOLOGY &sect;5a.5).'
    else:
        free_text = 'Sampling TimesLIVE, Sunday Times, Business Day, Netwerk24 and Rapport on the free portion a non-subscriber sees awaits owner approval. These outlets are not collected or drawn yet. Free-text and free-portion counts are reported separately (METHODOLOGY &sect;5a.5).'
    if flags["new_register_entries_active"]:
        register_text = '<li><strong>Further registered outlets:</strong> Politicsweb is registered and enabled in the collector. The South African, Briefly News and Daily Dispatch are registered for future collector onboarding. City Press closed on 10 May 2026 and remains archive only.</li>\n'
    else:
        register_text = '<li><strong>Closed outlets:</strong> City Press closed on 10 May 2026 and remains archive only.</li>\n'
    if not flags["new_register_entries_active"]:
        # Politicsweb is one of the pending register entries; do not name it on public pages yet.
        expansion_text = expansion_text.replace(", Moneyweb and Politicsweb", " and Moneyweb")
    approval_text = ""
    if all(flags[name] for name in method_flags.FLAGS):
        approval_text = (
            "<p>The owner approved the retirement of the coverage gate, the status split, "
            "the expanded register, the expanded collector and free-portion sampling on 29 Dec 2026. "
            f"The register lists {len(pubs)} outlets, and {len(collected)} outlets are enabled in the collector.</p>\n"
        )
    terms_coverage = ""
    if terms_inactive:
        term_items = []
        for oid, cfg in terms_inactive.items():
            name = pubs.get(oid, {}).get("name") or cfg.get("name") or oid
            if oid in manual_notes:
                term_items.append(f"<li>{e(name)}: {e(manual_notes[oid])}</li>")
            else:
                term_items.append(f"<li>{e(name)}: Not automatically collected (publisher robots/terms)</li>")
        terms_coverage = (
            "<h2>Outlets not automatically collected</h2><ul>"
            + "".join(term_items) + "</ul>"
        )

    coverage = f"""<h1>Coverage plan</h1>
<p>The register has moved past its initial set of outlets and now covers South African media on an ongoing weekly cadence (normally Monday mornings, SAST). {coverage_gate_text}</p>
{approval_text}
<p>{coverage_status_text}</p>
<ol>
<li><strong>Core weekly outlets (coded):</strong> News24, Daily Investor, Newsday, Daily Maverick and GroundUp have coded samples from 1 May 2026 onward, alongside error-watch entries for EWN. Historical entries: The Citizen and IOL; their coded data is kept, but they are no longer automatically collected.</li>
<li><strong>Collector expansion (from v7 onward):</strong> {expansion_text}</li>
<li><strong>Mostly paywalled outlets (free portion only):</strong> {free_text}</li>
<li><strong>Afrikaans and other-language outlets:</strong> Maroela Media, Netwerk24 and Rapport require an Afrikaans-capable coder who quotes the original Afrikaans verbatim alongside an English translation. Netwerk24 and Rapport are not automatically collected; any existing coded data is kept.</li>
<li><strong>Broadcasters' news sites (eNCA, SABC News, Newzroom Afrika):</strong> a draft transcript and clip rule awaits owner approval. SABC News currently fails TLS certificate verification and remains uncollected until its certificate chain verifies.</li>
{register_text}</ol>
{terms_coverage}<p class="note">No login, paywall bypass, user-agent spoofing, archive workaround or weakened TLS verification is ever used. {'The same minimum sample thresholds apply to every outlet.' if flags["coverage_gate_retired"] else 'Minimum sample thresholds apply to every outlet whose scores are published; scores are still withheld for Daily Maverick, GroundUp and The Citizen.'}</p>"""
    write("coverage/index.html", "Coverage plan", coverage, [("Coverage plan", None)])

    try:
        trust_manifest = trust_pages.write_pages(write, sha256_file)
    except trust_pages.TrustDataError as exc:
        raise BuildError(f"TrustWatch data: {exc}")

    page_count = sum(1 for _ in out_dir.rglob("*.html"))
    manifest = {
        "schema": "mediawatch.manifest/v1",
        "kind": "manifest",
        "build": {"git_sha": git_sha, "run_id": run_id},
        "built_at_sast": built_at,
        "data_date": data_date,
        "data_refreshed_sast": H.iso_sast(H.from_data_date(data_date)),
        "data_cadence": H.CADENCE,
        "data_window": {
            "start": DATA_WINDOW_START,
            "end": data_date,
            "label": f"1 May\u2013{day_label(data_date)}",
        },
        "counts": {
            "html_pages": page_count,
            "findings_rendered": len(findings),
            "findings_excluded_paywalled": len(excluded),
            "items": len(items),
            "writers": len(by_person),
            "publications": len(coded_ids),
            "registered_publications": len(pubs),
            "collector_outlets": len(collected),
            "phase2_publications": 0 if flags["coverage_gate_retired"] else len(PHASE2),
        },
        "inputs": [
            {"path": rel, "sha256": sha256_file(ROOT / rel)} for rel in MANIFEST_INPUTS
        ],
        # CHG-MW-040: the method switches and the publications this build lists.
        "method_flags": dict(flags),
        "register": [
            {
                "id": pid,
                "name": pubs[pid].get("name", pid),
                "status": pubs[pid].get("status", ""),
                "coded": pid in coded_ids,
                "in_collector": pid in collected,
            }
            for pid in sorted(pubs)
        ],
        # RFC-WD-006 minimum manifest keys (CHG-MW-035). Existing keys above are unchanged.
        "site_id": "mediawatch",
        "data_as_of": data_date,
        # Weekly refresh cadence (CHG-MW-037); data_cadence is "weekly".
        "cadence_days": 7,
        "indexable": False,
        "methodology_url": SITE_URL + "/method/",
        "geo_key_status": GEO_KEY_STATUS,
        "geo_key_note": GEO_KEY_NOTE,
        "sitemap_url": SITE_URL + "/sitemap.xml",
        "llms_url": SITE_URL + "/llms.txt",
        "trust": trust_manifest,
    }
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    (out_dir / "sitemap.xml").write_text(sitemap_xml(out_dir, data_date), encoding="utf-8")
    (out_dir / "llms.txt").write_text(
        llms_txt(data_date) + "\n" + trust_pages.llms_section(SITE_URL), encoding="utf-8")

    return {
        "findings_rendered": len(findings),
        "excluded": sorted(excluded),
        "excluded_detected": detected,
        "excluded_listed": sorted(listed),
        "items": len(items),
        "writers": len(by_person),
        "pages": page_count,
        "manifest": manifest,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(ROOT / "_site"))
    args = ap.parse_args(argv)
    try:
        stats = build(Path(args.out))
    except BuildError as exc:
        print(f"BUILD FAILED: {exc}", file=sys.stderr)
        return 1
    print(f"Built {stats['pages']} pages: {stats['findings_rendered']} findings, {stats['items']} items, "
          f"{stats['writers']} writers; {len(stats['excluded'])} findings excluded (paywall exclusions not re-opened).")
    mismatch = set(stats["excluded_detected"]) ^ set(stats["excluded_listed"])
    if mismatch:
        print(f"WARNING: paywall_exclusions.csv and detected set differ: {sorted(mismatch)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
