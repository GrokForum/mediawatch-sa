# CHG-MW-026 — Next data sources for MediaWatch SA: ownership and funding, audience reach, a coverage cross-check and evidence snapshots, ordered by bot access

**Status:** DRAFT (RFC only). Branch `rfc/CHG-MW-022-next-sources`. Draft pull request open for review. Not merged. Merge needs two plain PASS verdicts on the same head and the owner's GO. Where a source can expose a private person, the POPIA reviewer must also pass it.
**Environment:** DEV. Documentation only: this RFC file and one STATUS row. It adds no host, dataset, pin, collector or code, and it changes no built page, workflow, robots file, CNAME or setting. It does not point at a production host, database, mailbox or DNS.
**Pre-change SHA (rollback base):** `b9ca59c3285e188cc50c359dde80fd2143cb99f9` (`origin/main` when this revision was merged forward, 6 Dec 2026, Africa/Johannesburg).
**Date:** 5 Dec 2026 (Africa/Johannesburg)
**Repo:** https://github.com/GrokForum/mediawatch-sa (PUBLIC).
**Owner ask:** owner GO `t1077u`, 5 Dec 2026, relayed by the orchestrator: draft the next data-source RFC for this portal. Standing mandate (2 Dec 2026): the portals keep growing, with new public sources and a complete record, until they cannot grow further. Owner decisions `t1119u`, 6 Dec 2026 (03:51, Africa/Johannesburg), applied in this revision: use the best source order; flag and mask UNODC data if its terms require permission; mark on the site why a source is not bot-available; show refusals; this is not a manual-intervention exercise.
**Numbering:** `CHG-MW-026` is the next free id on `origin/main`. This draft was first opened as `CHG-MW-022`, then as `CHG-MW-023`. `CHG-MW-022` is taken on `origin/main`; `CHG-MW-023` and `CHG-MW-024` are reserved decision records; an open pull request already uses `CHG-MW-025`. It is renumbered here and the branch name keeps the first number. It is provisional if another open pull request takes `CHG-MW-026` first.
**Builds on:** RFC-CHG-MW-019 (`data/source_register.json`, 17 sources, free-access probes) and RFC-CHG-MW-012 (ombud and press-council findings per publication, still in draft with open owner decisions). This RFC adds context and cross-check sources and does not touch the scoring model, the actor for/against method or the fact labels. The Press Council and BCCSA rulings stay with RFC-CHG-MW-012.

Rollback is git: close the pull request, or check out the pre-change SHA. Nothing live changes.

## Goal

MediaWatch scores outlets by what they publish. To grow toward a complete record it also needs, from outside the scoring, who owns and funds each outlet, how many people each outlet reaches, an independent count to check the sampling frame, and a way to keep quoted evidence checkable. This RFC proposes five such sources. None of them changes a score; any later use of reach figures to weight a score would be a separate RFC.

## Scope rule: bots only, no manual steps

This is not a manual-intervention exercise. A source is in scope only if a bot can reach it publicly, with verified TLS, inside `robots.txt` and the published terms. This RFC proposes **no** data-sharing request, permission email, clean-copy request, manual export, manual drop, manual lookup or hand-typed value in the published data for any source (typed expected-value files named in this RFC are test fixtures only: the bot extracts the values and the fixture is compared with that extraction; no person types a published value). Where a bot cannot reach a source, the RFC does not try to fix that: it records the reason, shows it on the DRAFT site, and re-checks it on every run. Verified TLS is never relaxed, and no refusal, challenge or block is bypassed.

## Source order and why

The order is chosen by five tests, applied in this sequence: (1) a bot can reach the source today with verified TLS and inside `robots.txt`; (2) the publisher is official or an established research body; (3) the format is machine-readable (API or Excel or CSV before PDF before HTML); (4) it closes a stated completeness gap for this portal; (5) it carries the least personal-information exposure. A source that fails test 1 is placed last and is shown on the site as not bot-available; it is not worked around.

| Rank | ID | Why it is here |
|---|---|---|
| 1 | MW-N1 | Official Competition Commission report, reachable PDF; closes the ownership and funding gap for all 17 outlets. |
| 2 | MW-N3 | Reachable JSON API with open, quoted terms; an independent coverage count for the sampling frame. One request per 5 seconds. |
| 3 | MW-N4 | Reachable research report (HTML and PDF); audience reach by brand. |
| 4 | MW-N2 | Official, but the page exposes no report link to a bot today (`no_file_links`). |
| 5 | MW-N5 | Fails TLS: shown as not bot-available; nothing proposed to get past it. |

## Bot-access notices on the DRAFT site

Each URL that this RFC uses gets a `bot_access` record in the portal's source register, rewritten on every scheduled run by the bot itself: `source_id`, `url`, `state`, `http_status` (or `null`), `detail`, `checked_at` (ISO 8601 with the +02:00 offset). A source may have more than one URL and more than one state: for Stats SA, the PDF release file is `reachable` and the HTML pages are `refused`, and those are separate records. `state` is one of `reachable`, `refused` (an HTTP 4xx or a script challenge), `tls_failed` (verified TLS could not be established), `server_error` (an HTTP 5xx), `robots_disallowed` (the host's `robots.txt` returns a 5xx, or a redirect that ends in a 5xx, and is treated as a full disallow under RFC 9309), `no_file_links` (page reachable, but it exposes no file link to a script) or `terms_restricted` (terms require permission). The DRAFT site renders a `Source availability` panel from these records. Notice and refusal texts on that panel are written by the bot from the current records on each run; they are not shipped as fixed copy in this RFC. The probe results quoted here were taken from one network on the dates given; a later run, or a run from another network, may differ, and the site shows the latest record. Any state other than `reachable` renders a visible note with the status code or failure, the date checked and the reason, and the data that URL would have supplied is shown as `not available to the bot`, never as zero. Failing gate: the build fails if a URL used by a proposed source has no `bot_access` record dated within 7 days, if a note is missing for a non-reachable URL, or if any published figure traces to a URL whose state is not `reachable`. A refused HTML page on the same host does not fail a figure taken from a reachable file at a different URL. A change of state is recorded automatically; going from `refused` to `reachable` does not connect the source, which still needs its own reviewed change.

| Source | State | Checked | Note shown on the DRAFT site |
|---|---|---|---|
| Press Council of South Africa (`presscouncil.org.za`; ties to RFC-CHG-MW-012) | `refused` | 6 Dec 2026 03:57 (Africa/Johannesburg) | Press Council rulings are unavailable on this site: the Press Council website refuses automated requests (HTTP 403 for the home page and for robots.txt). No workaround was tried. |
| `web.archive.org` (MW-N5) | `tls_failed` | 6 Dec 2026 03:57 (Africa/Johannesburg) | web.archive.org could not be reached: the secure connection closed during the handshake (OpenSSL: unexpected eof while reading). We do not disable certificate checks. Archive snapshot links are therefore not available to the bot. |
| `www.mdda.org.za` (MW-N2) | `no_file_links` | 5 Dec 2026 (re-checked each run) | The MDDA annual-reports page was reachable but exposes no report link to a script, so no MDDA grant figure is shown. |

## What changes, what stays

- **Changes:** `changes/RFC-CHG-MW-026.md` (this file) and one row in `docs/STATUS.md`.
- **Stays:** every build input, host list, pin, schema, workflow, licence file, `robots.txt` (Disallow all), `noindex`, DRAFT markers and the live site. No source below is wired by this RFC.
- **Gates unchanged:** a new host, dataset or pin each needs a dedicated reviewed change and a named owner GO (it-project: no change without a name).

## How to read the cards

Probe method for every card: HTTPS with TLS verification on, one request per URL, an identifying User-Agent (project name, site URL, privacy contact), `robots.txt` read for the host before any further request, no login, no paywall bypass, no header spoofing. Checked 5 Dec 2026, Africa/Johannesburg; the bot-access states in the notices table and every refusal were re-checked on 6 Dec 2026 (Africa/Johannesburg). All probes in this RFC were made from one network. Nothing was downloaded into this repository.

Status vocabulary: `Proposed` (reachable by a bot; nothing wired); `Not bot-available` (a bot cannot reach it today: the card gives the exact state and the site shows it; the card is kept only so the gap is visible, and no step is proposed to get past it); `Terms-restricted` (reachable, but its terms require permission, so data stays masked). A card never states a licence it did not read: where a terms page was not readable, the card says so and the bot fetches and stores the terms text itself in Phase 1 (URL, date, hash).

## Summary of proposals

| ID | Source | Adds | Access | Effort | Risk |
|---|---|---|---|---|---|
| MW-N1 | Competition Commission, Media and Digital Platforms Market Inquiry (MDPMI) final report | Official findings on news-media economics, ownership and platform payments | PDF | S | Low |
| MW-N2 | MDDA, Media Development and Diversity Agency annual reports and grant lists | Public funding of community and small commercial media, by outlet | PDF (links to confirm) | M | Medium |
| MW-N3 | GDELT DOC 2.0 API, article metadata for South African news domains | An independent count of coverage, to test MediaWatch's sampling frame | API (metadata) | S | Medium |
| MW-N4 | Reuters Institute Digital News Report, South Africa page | Annual audience reach and trust by brand, shown as context only | HTML and PDF | S | Low to medium |
| MW-N5 | Internet Archive Wayback Machine, snapshots for quoted articles | Stable evidence copy so quoted lines survive edits and takedowns | Unverified | S | Not bot-available today |

## Source cards

#### MW-N1 — Competition Commission, Media and Digital Platforms Market Inquiry (MDPMI) final report

| Field | Value |
|---|---|
| URL | https://www.compcom.co.za/media-and-digital-platforms-market-inquiry/ (HTTP 200); launch page https://www.compcom.co.za/final-report-launch/ (HTTP 200) linking the non-confidential final report https://www.compcom.co.za/wp-content/uploads/2025/11/CC_MDPMI-Final-Report_Non-Confidential-1.pdf and Annexures 1 to 4 (not fetched in this round) |
| What it adds | The only official, evidence-based account of who owns and funds South African news media and how platform money flows to outlets. It gives MediaWatch the ownership and funding context for each outlet in the register without any scoring opinion of its own, and a referenceable official source for statements on market structure. |
| Licence / terms of reuse | T-OFF. Published by the Commission on its own site; site terms fetched by the bot in Phase 0. Until then cite and link, quote single sentences with page numbers. |
| Access method | Direct PDF download. No API. |
| robots.txt and terms checked (5 Dec 2026) | `www.compcom.co.za/robots.txt` HTTP 200, `User-agent: *`, Disallow `/wp-admin/` only. The inquiry pages are allowed. |
| Bot access on the DRAFT site (6 Dec 2026) | `reachable`: HTTP 200, TLS verified, `robots.txt` allows the path (checked 5 Dec 2026; the bot re-checks on every run and rewrites the record). |
| Refresh cadence | One-off report plus later implementation updates. Check monthly. |
| POPIA exposure | Companies and public bodies. The report names executives in some places; none is extracted. Cite by page. |
| Effort | S to M (the bot extracts the outlet-ownership table from the annexures; typed expected values are test fixtures only and are compared with that extraction; no person types a published value). |
| Risk | Low. Findings are the Commission's; MediaWatch records them as `Established` only for what the report states, never as a MediaWatch finding. |
| Status | Proposed (RFC only; not ingested; needs source-reviewer approval and an owner GO per phase) |

#### MW-N2 — MDDA, Media Development and Diversity Agency annual reports and grant lists

| Field | Value |
|---|---|
| URL | https://www.mdda.org.za/annual-reports (HTTP 200, 12,186 bytes) |
| What it adds | Which outlets receive public grant money, how much and when. It is the public-funding half of the ownership and funding context in MW-N1 and lets MediaWatch say which registered outlets carry a state grant. |
| Licence / terms of reuse | T-OFF; terms not read. To quote in Phase 0. |
| Access method | PDF annual reports, only if the page exposes links to a plain GET. It exposed none on the probe date, so the card is not bot-available today and no step is proposed to get past that. |
| robots.txt and terms checked (5 Dec 2026) | `www.mdda.org.za/robots.txt` HTTP 200 but an HTML response, not a robots file; not interpreted, and the bot makes no request beyond the one public annual-reports page. |
| Bot access on the DRAFT site (6 Dec 2026) | `no_file_links`: the page is `reachable` (HTTP 200, 12,186 bytes) but exposes no report link to a script, and `robots.txt` returned an HTML page rather than a robots file (checked 5 Dec 2026). Shown on the site; nothing is driven through the script front end. |
| Refresh cadence | Annual. |
| POPIA exposure | Grant beneficiaries can be one-person publishers. Masking: publish an outlet name only where it is a registered outlet already in MediaWatch's register; one-person beneficiaries are not published by name. |
| Effort | M |
| Risk | Medium. Report formats vary; a grant is not an influence finding. Reported only as a fact with year and amount. |
| Status | Not bot-available today (`no_file_links`): shown on the site and re-checked on every run |

#### MW-N3 — GDELT DOC 2.0 API, article metadata for South African news domains

| Field | Value |
|---|---|
| URL | https://api.gdeltproject.org/api/v2/doc/doc (HTTP 200). A single request on 5 Dec 2026 returned a JSON body; a second request seconds later returned the rate-limit text |
| What it adds | GDELT indexes news articles worldwide with domain, country, language and date. It gives MediaWatch a way to count how many articles an outlet published on a topic in a window, as a denominator for the sample (a completeness check), without reading or storing article text, and to spot outlets whose coverage the register misses. It is not a scoring input. |
| Licence / terms of reuse | GDELT's Terms of Use (https://www.gdeltproject.org/about.html, read 5 Dec 2026): all datasets are available for "unlimited and unrestricted use for any academic, commercial, or governmental use of any kind without fee"; GDELT may be redistributed, rehosted, republished and mirrored in any form, provided any use or redistribution includes a citation to the GDELT Project and a link to the GDELT website. Article text belongs to the publishers; only metadata is used. |
| Access method | REST API, JSON, article list mode. The service states: limit requests to one every 5 seconds; high-traffic users should use its ngrams or bulk files instead. One request per 5 seconds is a hard floor here. |
| robots.txt and terms checked (5 Dec 2026) | `api.gdeltproject.org/robots.txt` HTTP 404 (no restrictions published); the rate limit above is the operator's stated rule and is obeyed. |
| Bot access on the DRAFT site (6 Dec 2026) | `reachable`: HTTP 200, TLS verified, `robots.txt` allows the path (checked 5 Dec 2026; the bot re-checks on every run and rewrites the record). |
| Refresh cadence | Weekly count run, outside the nightly job. |
| POPIA exposure | Article titles and URLs may name private people. Rule: store only the domain, date, language and a count per outlet and topic; no title, no URL and no text is kept in the repository. |
| Effort | S |
| Risk | Medium. GDELT's coverage and topic tagging are machine-made and uneven; a count is a rough cross-check, labelled `Established` only for what it measures (indexed articles), never a claim about the real total. |
| Status | Proposed (RFC only; not ingested; needs source-reviewer approval and an owner GO per phase) |

#### MW-N4 — Reuters Institute Digital News Report, South Africa page

| Field | Value |
|---|---|
| URL | https://reutersinstitute.politics.ox.ac.uk/digital-news-report/2026/south-africa (HTTP 200, 90,484 bytes) |
| What it adds | Survey-based reach, source of news and trust by brand for South Africa, annual. Lets MediaWatch show how many people a scored outlet reaches, from an independent research source, as context only. Using those figures to weight a score is not part of this RFC and would need a later RFC. |
| Licence / terms of reuse | Not read in this round. The Reuters Institute states its own reuse terms on the report pages; fetched by the bot in Phase 0. Until then cite and link; no chart is reproduced. |
| Access method | HTML page and the full report PDF. No API. |
| robots.txt and terms checked (5 Dec 2026) | `reutersinstitute.politics.ox.ac.uk/robots.txt` HTTP 200, `User-agent: *`, Disallow framework, admin and README paths only. The report page is allowed. |
| Bot access on the DRAFT site (6 Dec 2026) | `reachable`: HTTP 200, TLS verified, `robots.txt` allows the path (checked 5 Dec 2026; the bot re-checks on every run and rewrites the record). |
| Refresh cadence | Annual (June). |
| POPIA exposure | Survey aggregates only. |
| Effort | S |
| Risk | Low to medium. Online-sample survey, not census; ranges are reported with the survey's own caveats. |
| Status | Proposed (RFC only; not ingested; needs source-reviewer approval and an owner GO per phase) |

#### MW-N5 — Internet Archive Wayback Machine, snapshots for quoted articles

| Field | Value |
|---|---|
| URL | https://web.archive.org/ (no TLS handshake from this network on 5 Dec 2026) |
| What it adds | MediaWatch records the exact line quoted from an article. If the outlet edits, corrects or removes the article, the quote cannot be re-checked. A reference to an existing archive snapshot (not a new capture) would keep the evidence checkable. |
| Licence / terms of reuse | Not read; terms and the availability API were not reachable. Archived copies remain the publisher's copyright; only a snapshot reference and date would be stored, never the content. If this card is later wired, the bot stores a non-identifying archive identifier, or the build fails if the snapshot path or query identifies a private person. |
| Access method | Lookup of an existing snapshot only, and only if the host becomes reachable with verified TLS. No capture and no Save-Page-Now request is ever made by this project. |
| robots.txt and terms checked (5 Dec 2026) | Not read: connection failed at the TLS handshake (`unexpected eof`). |
| Bot access on the DRAFT site (6 Dec 2026) | `tls_failed`: the TLS handshake ended with `unexpected eof while reading` (OpenSSL), checked 6 Dec 2026 03:57 (Africa/Johannesburg). Shown on the site; certificate checks are not disabled. |
| Refresh cadence | On demand, per quoted article. |
| POPIA exposure | Links only; the same article risks as the original. |
| Effort | S once reachable. |
| Risk | Not bot-available today. While it stays unreachable with verified TLS the site shows the notice and the snapshot column is `not available to the bot`. TLS is never relaxed. |
| Status | Not bot-available today (`tls_failed`): shown on the site and re-checked on every run |

## Completeness check (expected universe and row counts)

Per the 26 Nov 2026 lesson, a source is not done until its output is compared with the expected universe, any shortfall is reported rather than dropped, and every published figure carries a per-source citation. Each phase below must ship these checks as a failing gate, not a note.

| Source | Expected universe | Expected rows or counts | Check that must fail the build |
|---|---|---|---|
| MW-N1 | Every outlet in `data/source_register.json` (17) and `data/publications.csv` | One ownership row per outlet, from the report's annexures, or `not stated in the report` | All 17 outlets appear; none dropped; each ownership statement cites a page |
| MW-N2 | Every registered outlet, against the MDDA grant lists for the years fetched | One row per outlet per year: grant amount or `not listed` | The outlet list is the register's list, not the MDDA's; an MDDA beneficiary not in the register is reported as `seen, not tracked` |
| MW-N3 | Outlets and topics in the current sampling frames | One weekly count per outlet and topic | Where MediaWatch's sample for an outlet is larger than the GDELT count, or the other way round by more than a threshold fixed in the Phase 3 code and printed with the figures, both numbers are printed and the gap is reported |
| MW-N4 | South African brands in the 2026 report's table | One reach and trust figure per brand, matched to register outlets | Unmatched brands and unmatched outlets both listed |
| MW-N5 | Every quoted article in the findings files | One archive reference or `not available to the bot` per quote while the state is `tls_failed` | Share of quotes with a snapshot reference printed; no quote is dropped for lack of one |

Across the RFC: every figure cites the exact page or request URL, and a source's year is printed beside every number.

## POPIA

No source here holds a private person's personal information as designed. MW-N3 stores only the domain, date, language and a count; no title, URL or text is kept. If MW-N5 is later wired, a failing gate rejects a published snapshot reference whose path or query identifies a private person (a non-identifying archive identifier is stored instead). MW-N2 masks one-person beneficiaries. Journalists' own public posts remain governed by the existing rules of this portal. **POPIA verdict for this RFC text: PASS (no personal information in the file).** The POPIA reviewer's review is requested for MW-N2, MW-N3 and MW-N5 before implementation.
 New pages built from these sources inherit the existing site-wide POPIA footers (errors and omissions excepted, a link to the method page, the address `privacy@grokforum.site`, and the promise that confirmed errors will be retracted). An unmasking, or a name published in error, is a confirmed error and is retracted through that address. This RFC does not rely on section 7(2) of POPIA. An implementing pull request must state a lawful basis other than section 7(2) and must not rely on section 7(2). Public office-bearers and official aggregate statistics may be processed, with the masking and minimisation in the cards, on the basis that the source itself made the public-role information public.
## Considered, not proposed

- **Press Council of South Africa site**: `presscouncil.org.za` and its `robots.txt` answer HTTP 403 to a scripted request with an identifying agent (5 Dec 2026, re-checked 6 Dec 2026). No workaround was attempted. Press Council rulings are marked unavailable on the site with that 403 (see the notices table). RFC-CHG-MW-012, which needs ruling pages, gets nothing from this source until the state becomes `reachable` on its own.
- **Audited Bureau of Circulations** (`abc.org.za`, `robots.txt` allows everything, HTTP 200): not proposed in this round because its circulation figures are mostly member-restricted and terms were not read; revisit with a terms check.
- **Social-listening and paid media-monitoring data**: paid or terms-restricted; out of scope.
- **ICASA licence data** (`www.icasa.org.za`, HTTP 200): broadcast licensing is outside the publications MediaWatch scores; parked.

## Phases (each a separate reviewed pull request and a separate named owner GO)

| Phase | Content | New hosts or pins? |
|---|---|---|
| 0 | The bot fetches and stores the terms pages it can reach (URL, date, hash), writes a `bot_access` record and the DRAFT-site notice for every card, and ingests no data; reviewers approve or decline each card from those records; the POPIA reviewer reviews the masking | None |
| 1 | MW-N1: ownership table with page citations and the outlet-coverage gate | Pin the report PDF by size and SHA-256 |
| 2 | MW-N3: weekly counts as a read-only coverage report, at most one request per 5 seconds | `api.gdeltproject.org` |
| 3 | MW-N4: reach context; MW-N2 only if its page begins to expose report files to a plain GET | `reutersinstitute.politics.ox.ac.uk`, `www.mdda.org.za` |
| 4 | MW-N5 only if it becomes reachable with verified TLS | `web.archive.org` |

## Success (for this RFC)

- Every card has a URL, terms line, access method, robots and terms result, cadence, POPIA line, effort and risk.
- Every figure and date quoted here was read from the named source on the probe date, or is marked `to verify`.
- Reviewers can reproduce each probe with one request per URL.
- The completeness section names a universe and a count for every proposed source.
- No file other than this RFC and one STATUS row changes.
- No step in any phase needs a person to send, ask, request, export, drop or type a value.
- Typed expected-value files are test fixtures only, compared with values the bot extracted; no person types a published value.

## Decisions applied and what is still open

Applied from the owner's decisions of 6 Dec 2026:

1. **Source order:** best approach, justified in the Source order section (MW-N1, MW-N3, MW-N4, MW-N2, MW-N5).
2. **Press Council:** marked unavailable on the site with the HTTP 403; no request is made to the Press Council.
3. **Archive snapshots:** shown as not bot-available (TLS failure, dated).

Still open (a publishing choice, not a data step): is a coverage cross-check from a machine-made index (MW-N3) acceptable as a published figure, or an internal gate only? Until decided it is an internal gate.

## Seen, not touched

- `docs/STATUS.md` on `origin/main` shows `CHG-MW-022` merged; `CHG-MW-023` and `CHG-MW-024` are reserved decision records, and an open pull request uses `CHG-MW-025`, so 026 is used.
- The 17 outlets in `data/source_register.json` are fewer than the publications in `data/publications.csv`; that difference is not touched here.
- `www.mdda.org.za` returned a 12 KB page with no report links visible to a script; the card says so.

## Approval

This RFC grants no push of code, merge, deploy or ingest. The owner's GO of 5 Dec 2026 and the decisions of 6 Dec 2026 cover drafting and revising this document only.

| Role | Name | Head approved | Date | Result |
|---|---|---|---|---|
| Author | author bot | | | |
| Reviewer A | reviewer | | | |
| Reviewer B | reviewer | | | |
| POPIA reviewer | reviewer | | | |
| Change authority | Owner | | | |
