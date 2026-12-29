"""TrustWatch: trust ratings for news outlets, published under /trust/ (CHG-MW-044).

TrustWatch rates how far an outlet meets published transparency and practice
criteria, regardless of bias. It does not change any MediaWatch bias score and
does not add any outlet to any source list, collector or register.

Data (both files can gain rows for more outlets without code changes):
  data/trust/outlets.csv  outlet_id, name, slug, base, tier_proposal, advertising_note
  data/trust/scores.csv   outlet_id, criterion, score, fact, source_url, source_url_2, checked_on, source_url_3 (optional), source_url_4 (optional)

Rules enforced here (the build fails otherwise):
  * score is one of 0, 1, 2 or "unknown"; a missing criterion fails the build;
  * every row, scored or unknown, has an https source_url, a checked_on date and a fact;
  * "unknown" is never counted as 0: totals show the known points, the number of
    unknown criteria and the range the total could take;
  * every band is labelled "provisional" until these first ratings are calibrated;
  * a tier proposal must match the outlet's settled provisional band and its criteria 1 to 3;
  * a tier proposal is advice only and adds no outlet to any source list.
"""
from __future__ import annotations

import csv
import html
import re
import unicodedata
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRUST_DIR = ROOT / "data" / "trust"
OUTLETS_FILE = TRUST_DIR / "outlets.csv"
SCORES_FILE = TRUST_DIR / "scores.csv"

CONTACT = "privacy@grokforum.site"
UNKNOWN = "unknown"
VALID_SCORES = {"0", "1", "2", UNKNOWN}
MIN_KNOWN_FOR_BAND = 6

CRITERIA = {
    1: ("Ownership and funding disclosed", "The owner or legal entity is named on the outlet's own site or masthead."),
    2: ("Editor named and contactable", "A named editor plus a public editorial contact route."),
    3: ("Ethics and complaints route", "Press Council membership or subscriber listing, membership of the Association of Independent Publishers, or a published code with a complaints route."),
    4: ("Rulings record", "No upheld Press Council ruling in the last 24 months scores 2; an upheld ruling that was corrected scores 1; repeated upheld rulings score 0."),
    5: ("Corrections practice", "A published corrections policy together with visible corrections scores 2; only one of the two scores 1; if the outlet confirms, or other evidence shows, that the outlet had no corrections policy and made no corrections as at the date checked, the score is 0; otherwise, if neither was found on the sources checked, the score is unknown."),
    6: ("Bylines", "Most news items carry a named byline."),
    7: ("News and opinion separated", "Opinion pieces and editorials are labelled."),
    8: ("Original reporting and sourcing", "Reports name sources, documents or meetings, and are not mainly rewrites."),
    9: ("Track record", "About a year or more of dated, checkable publishing."),
    10: ("Accuracy check", "A sample of the outlet's factual claims is checked against primary records, and no significant uncorrected error is found."),
}

SCORE_WORDS = {"2": "2 (met)", "1": "1 (partly met)", "0": "0 (not met)", UNKNOWN: "unknown"}

BANDS = (
    (80, "met most criteria checked"),
    (60, "met many criteria checked"),
    (40, "met some criteria checked"),
    (0, "met few criteria checked"),
)

ADVICE_NOTE = (
    "Tier proposals are advice only. A proposal does not add an outlet to any source list. "
    "An outlet is added to a source list only by a separate decision for that outlet."
)

RIGHT_OF_REPLY = (
    'Right of reply: an outlet, or anyone named on these pages, may respond to a score, give further'
    ' information, or ask for a correction by writing to {contact}. We will consider every response.'
    ' If the outlet asks, we will publish its response alongside the score, and we will re-check any'
    ' score the response affects.'
)

CORRECTIONS_NOTE = (
    'Corrections: if a score rests on a fact that turns out to be wrong or out of date, the score is'
    ' re-checked and corrected, and the change is recorded on the corrections page with the date. '
    'Report errors to {contact}.'
)

ABOUT_RATINGS = (
    'About these ratings. TrustWatch checks whether a news outlet meets ten published criteria for '
    'transparency and journalistic practice, using public sources. Each score is shown with the fact'
    ' it rests on, the source and the date checked. Where a fact says something was "not found", '
    'that means it was not found in the sources named, on the date checked. It does not mean the '
    'thing does not exist. Scores, totals and bands are our assessment of how far the outlet met '
    "these criteria on that evidence. They are not findings about the outlet's honesty, motives or "
    'the truth of its reporting. Bands are provisional until these first ratings are calibrated. Outlets can '
    'respond or ask for a correction at {contact}.'
)

TIER_TEMPLATE = (
    'Possible source-list tier: {tier}. This is an internal suggestion based on the provisional '
    'scores above. It is not an endorsement, accreditation or recommendation of the outlet, and it '
    'does not add the outlet to any source list.'
)
NUMBER_WORDS = ("Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten")

PROVISIONAL_NOTE = (
    "These are the first outlets rated; ratings are provisional. "
    "All totals and bands on these pages remain provisional until these first ratings are calibrated."
)


class TrustDataError(Exception):
    pass


def e(s) -> str:
    return html.escape(str(s if s is not None else ""), quote=True)


def _read(path: Path) -> list[dict]:
    if not path.exists():
        raise TrustDataError(f"missing {path.relative_to(ROOT)}")
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _https(url: str) -> bool:
    return bool(re.fullmatch(r"https://[^\s\"'<>]+", url or ""))


def _iso_date(value: str) -> bool:
    try:
        date.fromisoformat(value)
        return True
    except (TypeError, ValueError):
        return False


_NOT_FOUND_WORDING = re.compile(
    r"\b(?:not|never|n't)\s+(?:been\s+)?(?:found|located|discovered)\b"
    r"|\b(?:not|n't|unable\s+to|failed\s+to)\s+(?:find|locate|discover)\b"
    r"|\b(?:couldn|didn|can)['’]?t\s+(?:find|locate)\b"
    r"|\b(?:found|find|finding|located)\s+(?:no|none|neither|nothing)\b"
    r"|\b(?:no|none|neither|nothing)\b[^.!?;]*\b(?:found|located|discovered)\b"
    r"|\b(?:does|do|did)\s+not\s+(?:show|mean|prove)\b"
    r"|\bunknown\b",
    re.I,
)
_ACTUAL_CORRECTIONS_ABSENCE = re.compile(
    r"\b(?:had|has|have|having)\s+no\s+(?:published\s+)?corrections?\b"
    r"|\b(?:made|makes|published|publishes|issued|issues)\s+no\s+corrections?\b"
    r"|\bwithout\s+(?:a\s+|any\s+)?(?:published\s+)?corrections?\b"
    r"|\b(?:did|does|had|has)\s+not\s+(?:have|had)\s+(?:a\s+|any\s+)?(?:published\s+)?corrections?\b"
    r"|\b(?:never|did\s+not|has\s+not|had\s+not|does\s+not)\s+"
    r"(?:make|made|publish|published|issue|issued)\s+(?:a\s+|any\s+)?corrections?\b"
    r"|\b(?:never|has\s+never|had\s+never)\s+corrected\b"
    r"|\bno\s+corrections?(?:\s+policy)?\s+(?:existed|exists|was\s+made|were\s+made|was\s+published|were\s+published)\b"
    r"|\bcorrections?\s+policy\s+(?:did|does)\s+not\s+exist\b",
    re.I,
)


def _check_corrections_zero(oid: str, fact: str) -> None:
    """A zero for criterion 5 needs evidence of absence, not only a failed search."""
    text = unicodedata.normalize("NFKC", html.unescape(fact))
    text = re.sub("[\u200b\u200c\u200d\ufeff]", "", text).strip()
    starts_unknown = bool(re.match(r"[\W_]*unknown\b", text, re.I))
    clauses = [part.strip() for part in re.split(r"[.!?;,]|\b(?:but|however)\b", text, flags=re.I) if part.strip()]
    # Keep the whole clause check: a failed search never establishes absence.
    established = any(
        _ACTUAL_CORRECTIONS_ABSENCE.search(part) and not _NOT_FOUND_WORDING.search(part)
        for part in clauses
    )
    rests_on_search = bool(_NOT_FOUND_WORDING.search(text)) and not established
    if starts_unknown or rests_on_search:
        raise TrustDataError(
            f"{oid} criterion 5: score 0 requires evidence that the outlet had no corrections policy "
            "and made no corrections; record the score as unknown if neither was found"
        )


def load(outlets_file: Path = OUTLETS_FILE, scores_file: Path = SCORES_FILE):
    """Return (outlets, scores_by_outlet). Raises TrustDataError on invalid data."""
    outlets = _read(outlets_file)
    scores = _read(scores_file)
    ids = []
    for o in outlets:
        for key in ("outlet_id", "name", "slug"):
            if not (o.get(key) or "").strip():
                raise TrustDataError(f"outlet row missing {key}")
        if not re.fullmatch(r"[a-z0-9-]+", o["slug"]):
            raise TrustDataError(f"bad slug {o['slug']!r}")
        ids.append(o["outlet_id"])
    if len(set(ids)) != len(ids):
        raise TrustDataError("duplicate outlet_id")
    slugs = {}
    for o in outlets:
        slug = o["slug"]
        if slug in slugs:
            raise TrustDataError(
                f"duplicate outlet slug {slug!r}: used by {slugs[slug]!r} and {o['outlet_id']!r}; "
                "each outlet needs its own page"
            )
        slugs[slug] = o["outlet_id"]
    by_outlet: dict[str, dict[int, dict]] = {i: {} for i in ids}
    for r in scores:
        oid = (r.get("outlet_id") or "").strip()
        if oid not in by_outlet:
            raise TrustDataError(f"score row for unknown outlet {oid!r}")
        try:
            c = int(r.get("criterion") or "")
        except ValueError:
            raise TrustDataError(f"{oid}: bad criterion {r.get('criterion')!r}")
        if c not in CRITERIA:
            raise TrustDataError(f"{oid}: criterion {c} outside 1-10")
        if c in by_outlet[oid]:
            raise TrustDataError(f"{oid}: criterion {c} scored twice")
        score = (r.get("score") or "").strip()
        if score not in VALID_SCORES:
            raise TrustDataError(f"{oid} criterion {c}: score {score!r} not in 0, 1, 2, unknown")
        if not (r.get("fact") or "").strip():
            raise TrustDataError(f"{oid} criterion {c}: missing fact")
        if c == 5 and score == "0":
            _check_corrections_zero(oid, r["fact"])
        if not _https((r.get("source_url") or "").strip()):
            raise TrustDataError(f"{oid} criterion {c}: missing or non-https source_url")
        for key in ("source_url_2", "source_url_3", "source_url_4"):
            extra = (r.get(key) or "").strip()
            if extra and not _https(extra):
                raise TrustDataError(f"{oid} criterion {c}: {key} is not https")
        if not _iso_date((r.get("checked_on") or "").strip()):
            raise TrustDataError(f"{oid} criterion {c}: missing or invalid checked_on")
        by_outlet[oid][c] = dict(r, criterion=c, score=score)
    # Every criterion needs a row. An unresolved criterion must be recorded as "unknown".
    for o in outlets:
        oid = o["outlet_id"]
        missing = [str(c) for c in CRITERIA if c not in by_outlet[oid]]
        if missing:
            raise TrustDataError(
                f"{oid}: missing score row for criterion {', '.join(missing)}; "
                'record the criterion explicitly, as "unknown" if there is no evidence'
            )
        validate_tier(o, by_outlet[oid])
    return outlets, by_outlet


def band_for(percent: float) -> str:
    for floor, name in BANDS:
        if percent >= floor:
            return name
    return BANDS[-1][1]


def summarise(rows: dict[int, dict]) -> dict:
    known = [r for r in rows.values() if r["score"] != UNKNOWN]
    unknown = [r for r in rows.values() if r["score"] == UNKNOWN]
    points = sum(int(r["score"]) for r in known)
    n_known = len(known)
    n_unknown = len(unknown)
    low = points
    high = points + 2 * n_unknown
    out = {
        "known": n_known,
        "unknown": n_unknown,
        "points": points,
        "known_max": 2 * n_known,
        "low": low,
        "high": high,
        "low_pct": 100 * low / 20,
        "high_pct": 100 * high / 20,
    }
    if n_known < MIN_KNOWN_FOR_BAND:
        out["band"] = "insufficient evidence"
        out["settled"] = False
    else:
        b_low, b_high = band_for(out["low_pct"]), band_for(out["high_pct"])
        if b_low == b_high:
            out["band"] = b_low
            out["settled"] = True
        else:
            out["band"] = "not settled"
            out["settled"] = False
    return out


def pct(x: float) -> str:
    return f"{x:.0f}%" if abs(x - round(x)) < 0.05 else f"{x:.1f}%"


def band_text(s: dict, outlet_page: bool = False) -> str:
    if s["band"] == "insufficient evidence":
        return "Provisional band: insufficient evidence (fewer than 6 criteria known), so no provisional band is given."
    if s["band"] == "not settled":
        count = NUMBER_WORDS[s["unknown"]]
        where = "the table above" if outlet_page else "the table on the outlet page"
        return (f"Provisional band: not settled. {count} of the ten criteria could not be scored on the "
                f"evidence checked, so the possible total ranges from {s['low']} to {s['high']} out of 20 "
                f"and crosses more than one provisional band. No band is assigned. "
                f"The facts behind each score are in {where}.")
    return f"Provisional band: {s['band']}."


def totals_html(s: dict) -> str:
    parts = [
        f'<p class="trust-total" data-known="{s["known"]}" data-unknown="{s["unknown"]}" '
        f'data-points="{s["points"]}" data-low="{s["low"]}" data-high="{s["high"]}">'
        f'<strong>Known score:</strong> {s["points"]} of {s["known_max"]} points on {s["known"]} known '
        f'criteria. <strong>Unknown:</strong> {s["unknown"]} '
        f'{"criterion" if s["unknown"] == 1 else "criteria"}, not counted as 0.</p>'
    ]
    if s["unknown"]:
        parts.append(
            f'<p><strong>Possible total:</strong> {s["low"]} to {s["high"]} of 20 '
            f'({pct(s["low_pct"])} to {pct(s["high_pct"])}). The lower end assumes every unknown criterion '
            f'scores 0 and the upper end assumes every unknown criterion scores 2; neither is a finding.</p>'
        )
    else:
        parts.append(f'<p><strong>Total:</strong> {s["points"]} of 20 ({pct(s["low_pct"])}).</p>')
    parts.append(f'<p class="trust-band"><strong>{e(band_text(s, outlet_page=True))}</strong> {e(PROVISIONAL_NOTE)}</p>')
    return "\n".join(parts)


def _sources_html(r: dict) -> str:
    if r.get("_missing"):
        return '<span class="note">No source recorded.</span>'
    links = []
    for key in ("source_url", "source_url_2", "source_url_3", "source_url_4"):
        u = (r.get(key) or "").strip()
        if u:
            links.append(f'<a href="{e(u)}" rel="noopener noreferrer nofollow">{e(u)}</a>')
    return "<br>".join(links) + f'<br><span class="note">Checked {e(r["checked_on"])}</span>'


def _fact_html(r: dict) -> str:
    """Escape the fact, linking the named list directly beside the entry it lists."""
    rendered = e(r["fact"])
    name = "Press Council subscriber-member list"
    url = "https://presscouncilsa.org.za/subscriber-members/"
    rest = ' entry "The Journal Newspaper"'
    sources = [(r.get(k) or "").strip() for k in ("source_url", "source_url_2", "source_url_3", "source_url_4")]
    if url in sources:
        link = f'<a href="{e(url)}" rel="noopener noreferrer nofollow">{e(name)}</a>'
        rendered = rendered.replace(e(name + rest), link + e(rest))
    aip_name = "Association of Independent Publishers' Gauteng member list"
    aip_url = "https://aip.org.za/our-members/gauteng/"
    if aip_url in sources:
        link = f'<a href="{e(aip_url)}" rel="noopener noreferrer nofollow">{e(aip_name)}</a>'
        rendered = rendered.replace(e(aip_name), link)
    return rendered


def reply_html(up: str) -> str:
    contact = f'<a href="mailto:{CONTACT}">{CONTACT}</a>'
    return (
        '<section id="right-of-reply"><h2>Right of reply and corrections</h2>'
        f'<p>{e(RIGHT_OF_REPLY).replace("{contact}", contact)}</p>'
        f'<p>{e(CORRECTIONS_NOTE).replace("{contact}", contact)} See also the '
        f'<a href="{up}corrections/index.html">corrections and right of reply page</a>.</p>'
        '</section>'
    )


def advice_html() -> str:
    return f'<p class="trust-advice"><strong>Advice only.</strong> {e(ADVICE_NOTE)}</p>'


def validate_tier(o: dict, rows: dict[int, dict]) -> str:
    """Return the proposed tier, or fail if the outlet's scores do not allow it."""
    proposal = (o.get("tier_proposal") or "none").strip()
    if proposal.lower() in ("", "none"):
        return "none"
    oid = o.get("outlet_id", "")
    s = summarise(rows)
    if not s["settled"]:
        raise TrustDataError(
            f"{oid}: tier proposal {proposal!r} is not allowed because the band is {s['band']}; "
            "a tier requires a settled provisional band"
        )
    match = re.fullmatch(r"tier ([23])(?: \(local\))?", proposal)
    if not match:
        raise TrustDataError(
            f"{oid}: tier proposal {proposal!r} is not allowed; only tier 2 or tier 3 "
            "(optionally followed by '(local)') may be proposed. Tier 1 is reserved for primary and official sources"
        )
    tier = match.group(1)
    transparent = all(rows[c]["score"] == "2" for c in (1, 2, 3))
    band = s["band"]
    if tier == "2":
        allowed = band in ("met most criteria checked", "met many criteria checked") and transparent
    else:
        allowed = (band == "met many criteria checked" and not transparent) or band == "met some criteria checked"
    if not allowed:
        raise TrustDataError(
            f"{oid}: tier proposal {proposal!r} is not allowed for the provisional band {band!r} "
            f"with criteria 1 to 3 {'all met' if transparent else 'not all met'}"
        )
    return proposal


def tier_text(o: dict, rows: dict[int, dict]) -> str:
    proposal = validate_tier(o, rows)
    if proposal == "none":
        return "No tier is proposed for this outlet at this stage."
    return TIER_TEMPLATE.format(tier=proposal)


def checked_date(by_outlet, outlet_ids=None) -> str:
    """Latest date on which a source shown on the page was checked."""
    dates = [
        r["checked_on"]
        for oid, rows_ in by_outlet.items() if outlet_ids is None or oid in outlet_ids
        for r in rows_.values() if r.get("checked_on")
    ]
    if not dates:
        raise TrustDataError("no checked date recorded")
    return max(dates)


def index_body(outlets, by_outlet, up="../") -> str:
    crit_rows = "".join(
        f'<tr data-criterion="{c}"><td class="num">{c}</td><td>{e(name)}</td><td>{e(rule)}</td></tr>'
        for c, (name, rule) in CRITERIA.items()
    )
    band_rows = (
        "<tr><td>80\u2013100%</td><td>met most criteria checked (provisional)</td></tr>"
        "<tr><td>60\u201379%</td><td>met many criteria checked (provisional)</td></tr>"
        "<tr><td>40\u201359%</td><td>met some criteria checked (provisional)</td></tr>"
        "<tr><td>under 40%</td><td>met few criteria checked (provisional)</td></tr>"
        "<tr><td>fewer than 6 criteria known</td><td>insufficient evidence (no provisional band)</td></tr>"
    )
    outlet_rows = []
    for o in outlets:
        s = summarise(by_outlet[o["outlet_id"]])
        outlet_rows.append(
            f'<tr data-outlet="{e(o["outlet_id"])}"><td><a href="{e(o["slug"])}/index.html">{e(o["name"])}</a></td>'
            f'<td>{e(o.get("base"))}</td>'
            f'<td class="num">{s["points"]} of {s["known_max"]}</td>'
            f'<td class="num">{s["unknown"]}</td>'
            f'<td class="num">{s["low"]}\u2013{s["high"]} of 20</td>'
            f'<td class="trust-band">{e(band_text(s))}</td>'
            f'<td class="trust-tier">{e(tier_text(o, by_outlet[o["outlet_id"]]))}'
            + (f'<br><strong>Advice only.</strong> {e(ADVICE_NOTE)}' if validate_tier(o, by_outlet[o["outlet_id"]]) != "none" else "")
            + '</td></tr>'
        )
    return f"""<h1>TrustWatch: trust ratings for news outlets</h1>
<p>TrustWatch rates how far a news outlet meets published criteria for transparency and journalistic practice, regardless of its bias. It is separate from the MediaWatch bias scores, which are unchanged. These are the first outlets rated; ratings are provisional. More outlets can be added later.</p>
<p class="trust-provisional"><strong>Provisional.</strong> {e(PROVISIONAL_NOTE)}</p>
{advice_html()}
<h2>First outlets rated (provisional)</h2>
<table id="trust-outlets"><thead><tr><th>Outlet</th><th>Base</th><th class="num">Known score</th><th class="num">Unknown criteria</th><th class="num">Possible total</th><th>Band</th><th>Tier proposal (advice only)</th></tr></thead><tbody>{"".join(outlet_rows)}</tbody></table>
<h2 id="method">Method</h2>
<p id="about-these-ratings">{e(ABOUT_RATINGS).replace("{contact}", f'<a href="mailto:{CONTACT}">{CONTACT}</a>')}</p>
<p>Each outlet is scored on ten criteria. Each criterion scores 2 (met), 1 (partly met) or 0 (not met). If the evidence is missing or does not settle the criterion, the score is <strong>unknown</strong>. Unknown is never guessed and never counted as 0.</p>
<p>Every score states the fact it rests on and links the source, with the date the source was checked. A score of 0 or 1 is shown only with that fact beside it. Scores describe what the sources showed on the date checked; they do not describe anyone's motives.</p>
<table id="trust-criteria"><thead><tr><th class="num">#</th><th>Criterion</th><th>Evidence rule</th></tr></thead><tbody>{crit_rows}</tbody></table>
<p class="note">Advertising labelling is recorded as a note on each outlet page and is not scored.</p>
<p class="note">The criteria draw on published trust frameworks: the <a href="https://www.newsguardtech.com/ratings/rating-process-criteria/" rel="noopener noreferrer nofollow">NewsGuard rating criteria</a>, the <a href="https://journalismtrustinitiative.org/jti-the-standard/" rel="noopener noreferrer nofollow">Journalism Trust Initiative standard</a> and the <a href="https://thetrustproject.org/trust-indicators/" rel="noopener noreferrer nofollow">Trust Project indicators</a>. Rating factual reliability separately from bias follows the approach described by <a href="https://ground.news/rating-system" rel="noopener noreferrer nofollow">Ground News</a>.</p>
<h2>Totals and unknown scores</h2>
<p>The known score adds up the points on the criteria that could be scored. Each unknown criterion could add 0, 1 or 2 points, so the page also shows the possible total out of 20: from the known points (if every unknown scored 0) to the known points plus 2 for each unknown (if every unknown scored 2). Unknown criteria are never silently counted as 0.</p>
<h2>Bands (provisional)</h2>
<p>The bands below are a proposal and are provisional until these first ratings are calibrated. A band is worked out from the total out of 20, shown as a percentage. If the possible total range falls within one provisional band, that provisional band is shown. If the range crosses provisional bands, the provisional band is shown as not settled, and only the possible total is given, without naming any band. If fewer than 6 criteria are known, the result is insufficient evidence and no band is given.</p>
<table id="trust-bands"><thead><tr><th>Share of 20</th><th>Band (provisional)</th></tr></thead><tbody>{band_rows}</tbody></table>
<p>A band describes how far the outlet met these criteria on the evidence checked. It is not a finding about the outlet's honesty or motives, and any provisional band is shown with the facts behind each score on the outlet page.</p>
<h2>Tier proposals</h2>
<p>A trust rating may lead to a proposal for the tier an outlet could have on a source list. Proposed mapping: a provisional band of "met most criteria checked" or "met many criteria checked", with criteria 1 to 3 met, may be proposed for tier 2; "met many criteria checked" with gaps, or "met some criteria checked", may be proposed for tier 3; "met few criteria checked" is not proposed. Tier 1 is reserved for primary and official sources, and a trust score never makes an outlet tier 1. A tier proposal is shown only when the provisional band is settled and the proposal matches this mapping.</p>
{advice_html()}
<h2>Re-checks</h2>
<p>TrustWatch ratings are re-checked every 6 months, and sooner after an upheld Press Council ruling, a change of owner or editor, or a correction request. Bias data is updated separately, weekly, normally on Monday mornings (SAST).</p>
<h2>Privacy</h2>
<p>TrustWatch records outlets and their editors in their public roles only. Private individuals are not named, and no personal contact details are published.</p>
{reply_html(up)}"""


def outlet_body(o: dict, rows: dict[int, dict], up="../../") -> str:
    s = summarise(rows)
    trs = []
    for c, (name, rule) in CRITERIA.items():
        r = rows[c]
        trs.append(
            f'<tr data-criterion="{c}" data-score="{e(r["score"])}"><td class="num">{c}</td>'
            f'<td>{e(name)}</td><td class="trust-score">{e(SCORE_WORDS[r["score"]])}</td>'
            f'<td class="trust-fact">{_fact_html(r)}</td><td class="trust-source">{_sources_html(r)}</td></tr>'
        )
    note = (o.get("advertising_note") or "").strip()
    return f"""<h1>{e(o["name"])}: trust rating</h1>
<p>{e(o.get("base"))}. <a href="{up}trust/index.html#method">TrustWatch method and criteria</a>. <a href="{up}trust/index.html#about-these-ratings">About these ratings</a>.</p>
<p class="trust-provisional"><strong>Provisional.</strong> {e(PROVISIONAL_NOTE)}</p>
<table id="trust-scores"><thead><tr><th class="num">#</th><th>Criterion</th><th>Score</th><th>Fact</th><th>Source and date checked</th></tr></thead><tbody>{"".join(trs)}</tbody></table>
<h2>Total</h2>
{totals_html(s)}
<h2>Tier proposal (advice only)</h2>
<p class="trust-tier">{e(tier_text(o, rows))}</p>
{advice_html()}
<h2>Advertising labelling</h2>
<p class="note">{e(note) if note else "Not scored; no note recorded."}</p>
{reply_html(up)}"""


def method_section_html() -> str:
    return (
        '<h2 id="trustwatch">TrustWatch: trust ratings</h2>'
        '<p>TrustWatch, at <a href="../trust/index.html">/trust/</a>, rates how far a news outlet meets ten '
        'published criteria for transparency and journalistic practice, regardless of bias. Each criterion scores '
        '2, 1 or 0, or is marked unknown when the evidence is missing; unknown is never counted as 0. Every score '
        'states its fact and links a dated source. Totals and bands are provisional until these first ratings are calibrated. '
        'Tier proposals are advice only and do not add an outlet to any source list. TrustWatch does not change '
        'any MediaWatch bias score. Bias data is updated weekly, normally on Monday mornings (SAST); TrustWatch ratings are re-checked every 6 months.</p>'
    )


def manifest_entry(outlets, by_outlet, sha256_file) -> dict:
    items = []
    for o in outlets:
        s = summarise(by_outlet[o["outlet_id"]])
        items.append({
            "id": o["outlet_id"],
            "name": o["name"],
            "url": f"/trust/{o['slug']}/",
            "known_criteria": s["known"],
            "unknown_criteria": s["unknown"],
            "known_points": s["points"],
            "possible_total_low": s["low"],
            "possible_total_high": s["high"],
            "band_provisional": s["band"],
            "band_description": band_text(s),
            "tier_proposal_advice_only": validate_tier(o, by_outlet[o["outlet_id"]]),
            "tier_description": tier_text(o, by_outlet[o["outlet_id"]]),
        })
    return {
        "url": "/trust/",
        "status": "first outlets rated; ratings are provisional",
        "checked_on": checked_date(by_outlet),
        "about_these_ratings": ABOUT_RATINGS.replace("{contact}", CONTACT),
        "tier_advice": "Advice only. " + ADVICE_NOTE,
        "right_of_reply": RIGHT_OF_REPLY.replace("{contact}", CONTACT),
        "corrections": CORRECTIONS_NOTE.replace("{contact}", CONTACT),
        "inputs": [
            {"path": p.relative_to(ROOT).as_posix(), "sha256": sha256_file(p)}
            for p in (OUTLETS_FILE, SCORES_FILE)
        ],
        "outlets": items,
    }


def llms_section(site_url: str) -> str:
    outlets, by_outlet = load()
    plain = lambda text: text.replace("{contact}", CONTACT)
    lines = [
        "## TrustWatch",
        "",
        f"TrustWatch sources checked on: {checked_date(by_outlet)}",
        "",
        plain(ABOUT_RATINGS),
        "",
    ]
    for o in outlets:
        s = summarise(by_outlet[o["outlet_id"]])
        rows_ = by_outlet[o["outlet_id"]]
        lines += [
            f"### {o['name']}",
            "",
            f"- Page: {site_url}/trust/{o['slug']}/",
            f"- Known score: {s['points']} of {s['known_max']} points on {s['known']} known criteria. "
            f"Unknown: {s['unknown']} {'criterion' if s['unknown'] == 1 else 'criteria'}, not counted as 0.",
            f"- Possible total: {s['low']} to {s['high']} of 20.",
            f"- {band_text(s)}",
            f"- {tier_text(o, rows_)} Advice only. {ADVICE_NOTE}",
            "",
        ]
        for c, (name, _) in CRITERIA.items():
            r = rows_[c]
            if r.get("_missing"):
                lines.append(f"- {c}. {name}: unknown. {r['fact']}")
            else:
                urls = ", ".join(u for u in (r["source_url"], r.get("source_url_2"), r.get("source_url_3"), r.get("source_url_4")) if u)
                lines.append(f"- {c}. {name}: {SCORE_WORDS[r['score']]}. {r['fact']} "
                             f"Source: {urls} (checked {r['checked_on']}).")
        lines.append("")
    lines += [plain(RIGHT_OF_REPLY), "", plain(CORRECTIONS_NOTE), ""]
    return "\n".join(lines)


def write_pages(write, sha256_file) -> dict:
    """Write /trust/ and /trust/<slug>/ using the site's write helper."""
    outlets, by_outlet = load()
    write("trust/index.html", "TrustWatch", index_body(outlets, by_outlet),
          [("TrustWatch", None)], trust_checked=checked_date(by_outlet))
    for o in outlets:
        write(f"trust/{o['slug']}/index.html", f"{o['name']}: trust rating",
              outlet_body(o, by_outlet[o["outlet_id"]]),
              [("TrustWatch", "trust/index.html"), (o["name"], None)],
              trust_checked=checked_date(by_outlet, {o["outlet_id"]}))
    return manifest_entry(outlets, by_outlet, sha256_file)
