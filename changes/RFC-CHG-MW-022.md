# CHG-MW-022 — Next data sources for MediaWatch SA: ownership and funding, audience reach, a coverage cross-check and evidence snapshots

**Status:** DRAFT (RFC only). Branch `rfc/CHG-MW-022-next-sources`. Draft pull request open for review. Not merged. Merge needs two plain PASS verdicts on the same head and the owner's GO. Where a source can expose a private person, the POPIA reviewer must also pass it.
**Environment:** DEV. Documentation only: this RFC file and one STATUS row. It adds no host, dataset, pin, collector or code, and it changes no built page, workflow, robots file, CNAME or setting. It does not point at a production host, database, mailbox or DNS.
**Pre-change SHA (rollback base):** `3d296f2e72a62c69fa0d9ff8eb6d0442ce98cb09` (`origin/main` when this RFC started, 5 Dec 2026 (Africa/Johannesburg)).
**Date:** 5 Dec 2026 (Africa/Johannesburg)
**Repo:** https://github.com/GrokForum/mediawatch-sa (PUBLIC).
**Owner ask:** owner GO `t1077u`, 5 Dec 2026, relayed by the orchestrator: draft the next data-source RFC for this portal. Standing mandate (2 Dec 2026): the portals keep growing, with new public sources and a complete record, until they cannot grow further.
**Numbering:** `CHG-MW-022` is the next free id on `origin/main` at the pre-change SHA. It is provisional if another open pull request takes the same id first.
**Builds on:** RFC-CHG-MW-019 (`data/source_register.json`, 17 sources, free-access probes) and RFC-CHG-MW-012 (ombud and press-council findings per publication, still in draft with open owner decisions). This RFC adds context and cross-check sources and does not touch the scoring model, the actor for/against method or the fact labels. The Press Council and BCCSA rulings stay with RFC-CHG-MW-012.

Rollback is git: close the pull request, or check out the pre-change SHA. Nothing live changes.

## Goal

MediaWatch scores outlets by what they publish. To grow toward a complete record it also needs, from outside the scoring, who owns and funds each outlet, how many people each outlet reaches, an independent count to check the sampling frame, and a way to keep quoted evidence checkable. This RFC proposes five such sources. None changes a score.

## What changes, what stays

- **Changes:** `changes/RFC-CHG-MW-022.md` (this file) and one row in `docs/STATUS.md`.
- **Stays:** every build input, host list, pin, schema, workflow, licence file, `robots.txt` (Disallow all), `noindex`, DRAFT markers and the live site. No source below is wired by this RFC.
- **Gates unchanged:** a new host, dataset or pin each needs a dedicated reviewed change and a named owner GO (it-project: no change without a name).

## How to read the cards

Probe method for every card: HTTPS with TLS verification on, one request per URL, an identifying User-Agent (project name, site URL, privacy contact), `robots.txt` read for the host before any further request, no login, no paywall bypass, no header spoofing. Checked 5 Dec 2026, Africa/Johannesburg. Nothing was downloaded into this repository.

Status vocabulary: `Proposed` (checked as far as the card says, nothing wired); `Blocked / needs access fix` (reachable only with a TLS or WAF problem; verified TLS is never relaxed and no scripted-access block is bypassed); `Unverified` (could not be reached from this network on the probe date; the card says what Phase 0 must do). A card never states a licence it did not read: where terms still have to be quoted, the card says so.

## Summary of proposals

| ID | Source | Adds | Access | Effort | Risk |
|---|---|---|---|---|---|
| MW-N1 | Competition Commission, Media and Digital Platforms Market Inquiry (MDPMI) final report | Official findings on news-media economics, ownership and platform payments | PDF | S | Low |
| MW-N2 | MDDA, Media Development and Diversity Agency annual reports and grant lists | Public funding of community and small commercial media, by outlet | PDF (links to confirm) | M | Medium |
| MW-N3 | GDELT DOC 2.0 API, article metadata for South African news domains | An independent count of coverage, to test MediaWatch's sampling frame | API (metadata) | S | Medium |
| MW-N4 | Reuters Institute Digital News Report, South Africa page | Annual audience reach and trust by brand, to weight outlets | HTML and PDF | S | Low to medium |
| MW-N5 | Internet Archive Wayback Machine, snapshots for quoted articles | Stable evidence copy so quoted lines survive edits and takedowns | Unverified | S | Unverified |

## Source cards

#### MW-N1 — Competition Commission, Media and Digital Platforms Market Inquiry (MDPMI) final report

| Field | Value |
|---|---|
| URL | https://www.compcom.co.za/media-and-digital-platforms-market-inquiry/ (HTTP 200); launch page https://www.compcom.co.za/final-report-launch/ (HTTP 200) linking the non-confidential final report https://www.compcom.co.za/wp-content/uploads/2025/11/CC_MDPMI-Final-Report_Non-Confidential-1.pdf and Annexures 1 to 4 (not fetched in this round) |
| What it adds | The only official, evidence-based account of who owns and funds South African news media and how platform money flows to outlets. It gives MediaWatch the ownership and funding context for each outlet in the register without any scoring opinion of its own, and a referenceable official source for statements on market structure. |
| Licence / terms of reuse | T-OFF. Published by the Commission on its own site; site terms to be quoted in Phase 0. Until then cite and link, quote single sentences with page numbers. |
| Access method | Direct PDF download. No API. |
| robots.txt and terms checked (5 Dec 2026) | `www.compcom.co.za/robots.txt` HTTP 200, `User-agent: *`, Disallow `/wp-admin/` only. The inquiry pages are allowed. |
| Refresh cadence | One-off report plus later implementation updates. Check monthly. |
| POPIA exposure | Companies and public bodies. The report names executives in some places; none is extracted. Cite by page. |
| Effort | S to M (read and cite; a typed outlet-ownership table checked against the annexures). |
| Risk | Low. Findings are the Commission's; MediaWatch records them as `Established` only for what the report states, never as a MediaWatch finding. |
| Status | Proposed (RFC only; not ingested; needs source-reviewer approval and an owner GO per phase) |

#### MW-N2 — MDDA, Media Development and Diversity Agency annual reports and grant lists

| Field | Value |
|---|---|
| URL | https://www.mdda.org.za/annual-reports (HTTP 200, 12,186 bytes) |
| What it adds | Which outlets receive public grant money, how much and when. It is the public-funding half of the ownership and funding context in MW-N1 and lets MediaWatch say which registered outlets carry a state grant. |
| Licence / terms of reuse | T-OFF; terms not read. To quote in Phase 0. |
| Access method | PDF annual reports from the page. The page text returned no report links to the script in this round, so exact file URLs are `to verify`; manual drop if links are not stable. |
| robots.txt and terms checked (5 Dec 2026) | `www.mdda.org.za/robots.txt` HTTP 200 but not a standard file as returned (an HTML response); not interpreted. Read by hand in Phase 0. |
| Refresh cadence | Annual. |
| POPIA exposure | Grant beneficiaries can be one-person publishers. Masking: publish an outlet name only where it is a registered outlet already in MediaWatch's register; one-person beneficiaries are not published by name. |
| Effort | M |
| Risk | Medium. Report formats vary; a grant is not an influence finding. Reported only as a fact with year and amount. |
| Status | Proposed, links unverified (page reachable; Phase 0 confirms report URLs and terms) |

#### MW-N3 — GDELT DOC 2.0 API, article metadata for South African news domains

| Field | Value |
|---|---|
| URL | https://api.gdeltproject.org/api/v2/doc/doc (HTTP 200). A single request on 5 Dec 2026 returned a JSON body; a second request seconds later returned the rate-limit text |
| What it adds | GDELT indexes news articles worldwide with domain, country, language and date. It gives MediaWatch a way to count how many articles an outlet published on a topic in a window, as a denominator for the sample (a completeness check), without reading or storing article text, and to spot outlets whose coverage the register misses. It is not a scoring input. |
| Licence / terms of reuse | GDELT's Terms of Use (https://www.gdeltproject.org/about.html, read 5 Dec 2026): all datasets are available for "unlimited and unrestricted use for any academic, commercial, or governmental use of any kind without fee"; GDELT may be redistributed, rehosted, republished and mirrored in any form, provided any use or redistribution includes a citation to the GDELT Project and a link to the GDELT website. Article text belongs to the publishers; only metadata is used. |
| Access method | REST API, JSON, article list mode. The service states: limit requests to one every 5 seconds; high-traffic users should use its ngrams or bulk files instead. One request per 5 seconds is a hard floor here. |
| robots.txt and terms checked (5 Dec 2026) | `api.gdeltproject.org/robots.txt` HTTP 404 (no restrictions published); the rate limit above is the operator's stated rule and is obeyed. |
| Refresh cadence | Weekly count run, outside the nightly job. |
| POPIA exposure | Article titles and URLs may name private people. Rule: store only the domain, date, language and a count per outlet and topic; no title, no URL and no text is kept in the repository. |
| Effort | S |
| Risk | Medium. GDELT's coverage and topic tagging are machine-made and uneven; a count is a rough cross-check, labelled `Established` only for what it measures (indexed articles), never a claim about the real total. |
| Status | Proposed (RFC only; not ingested; needs source-reviewer approval and an owner GO per phase) |

#### MW-N4 — Reuters Institute Digital News Report, South Africa page

| Field | Value |
|---|---|
| URL | https://reutersinstitute.politics.ox.ac.uk/digital-news-report/2026/south-africa (HTTP 200, 90,484 bytes) |
| What it adds | Survey-based reach, source of news and trust by brand for South Africa, annual. Lets MediaWatch show how many people a scored outlet reaches (a weight for influence), from an independent research source. |
| Licence / terms of reuse | Not read in this round. The Reuters Institute states its own reuse terms on the report pages; to quote in Phase 0. Until then cite and link; no chart is reproduced. |
| Access method | HTML page and the full report PDF. No API. |
| robots.txt and terms checked (5 Dec 2026) | `reutersinstitute.politics.ox.ac.uk/robots.txt` HTTP 200, `User-agent: *`, Disallow framework, admin and README paths only. The report page is allowed. |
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
| Licence / terms of reuse | Not read; terms and the availability API were not reachable. Phase 0 reads them. Archived copies remain the publisher's copyright; only the snapshot link and date would be stored, never the content. |
| Access method | Availability or index lookup for an existing snapshot, if the host is reachable with verified TLS. No bulk capture and no Save-Page-Now requests without a separate GO (that would be a request made on the owner's behalf). |
| robots.txt and terms checked (5 Dec 2026) | Not read: connection failed at TLS handshake (`unexpected eof`). |
| Refresh cadence | On demand, per quoted article. |
| POPIA exposure | Links only; the same article risks as the original. |
| Effort | S once reachable. |
| Risk | Unverified. If it stays unreachable with verified TLS, drop the card. TLS is never relaxed. |
| Status | Unverified (could not be reached from this network on 5 Dec 2026; Phase 0 retries from a second network) |

## Completeness check (expected universe and row counts)

Per the 26 Nov 2026 lesson, a source is not done until its output is compared with the expected universe, any shortfall is reported rather than dropped, and every published figure carries a per-source citation. Each phase below must ship these checks as a failing gate, not a note.

| Source | Expected universe | Expected rows or counts | Check that must fail the build |
|---|---|---|---|
| MW-N1 | Every outlet in `data/source_register.json` (17) and `data/publications.csv` | One ownership row per outlet, from the report's annexures, or `not stated in the report` | All 17 outlets appear; none dropped; each ownership statement cites a page |
| MW-N2 | Every registered outlet, against the MDDA grant lists for the years fetched | One row per outlet per year: grant amount or `not listed` | The outlet list is the register's list, not the MDDA's; an MDDA beneficiary not in the register is reported as `seen, not tracked` |
| MW-N3 | Outlets and topics in the current sampling frames | One weekly count per outlet and topic | Where MediaWatch's sample for an outlet is larger than the GDELT count, or the other way round by more than a threshold set in Phase 0, both numbers are printed and the gap is reported |
| MW-N4 | South African brands in the 2026 report's table | One reach and trust figure per brand, matched to register outlets | Unmatched brands and unmatched outlets both listed |
| MW-N5 | Every quoted article in the findings files | One archive reference or `none` per quote | Share of quotes with a snapshot reference printed; no quote is dropped for lack of one |

Across the RFC: every figure cites the exact page or request URL, and a source's year is printed beside every number.

## POPIA

No source here holds a private person's personal information as designed. MW-N3 and MW-N5 touch article titles and URLs, which may name private people: the plan keeps counts and snapshot links only, with no title or text stored. MW-N2 masks one-person beneficiaries. Journalists' own public posts remain governed by the existing rules of this portal. **POPIA verdict for this RFC text: PASS (no personal information in the file).** The POPIA reviewer's review is requested for MW-N2, MW-N3 and MW-N5 before implementation.

## Considered, not proposed

- **Press Council of South Africa site**: `presscouncil.org.za` and its `robots.txt` answer HTTP 403 to a scripted request with an identifying agent (5 Dec 2026). No workaround was attempted. This matters to RFC-CHG-MW-012, which needs ruling pages: it will need a written request or manual lookup.
- **Audited Bureau of Circulations** (`abc.org.za`, `robots.txt` allows everything, HTTP 200): not proposed in this round because its circulation figures are mostly member-restricted and terms were not read; revisit with a terms check.
- **Social-listening and paid media-monitoring data**: paid or terms-restricted; out of scope.
- **ICASA licence data** (`www.icasa.org.za`, HTTP 200): broadcast licensing is outside the publications MediaWatch scores; parked.

## Phases (each a separate reviewed pull request and a separate named owner GO)

| Phase | Content | New hosts or pins? |
|---|---|---|
| 0 | Quote Commission, MDDA and Reuters Institute terms; confirm MDDA file URLs; retry MW-N5 from another network; The POPIA reviewer reviews the masking; approve or decline each card | None |
| 1 | MW-N1: ownership table with page citations and the outlet-coverage gate | Pin the report PDF by size and SHA-256 |
| 2 | MW-N4 and MW-N2: reach and funding context | `reutersinstitute.politics.ox.ac.uk`, `www.mdda.org.za` |
| 3 | MW-N3: weekly counts as a read-only coverage report, at most one request per 5 seconds | `api.gdeltproject.org` |
| 4 | MW-N5 only if reachable and permitted | `web.archive.org` |

## Success (for this RFC)

- Every card has a URL, terms line, access method, robots and terms result, cadence, POPIA line, effort and risk.
- Every figure and date quoted here was read from the named source on the probe date, or is marked `to verify`.
- Reviewers can reproduce each probe with one request per URL.
- The completeness section names a universe and a count for every proposed source.
- No file other than this RFC and one STATUS row changes.

## Open questions for the owner

1. Approve or decline each of MW-N1 to MW-N5 and the order (proposed: MW-N1, MW-N4, MW-N2, MW-N3, MW-N5).
2. MW-N3: is a coverage cross-check from a machine-made index acceptable as a published figure, or an internal gate only?
3. The Press Council site refuses scripted requests: do you want a written request to the Press Council for a data route (this RFC does not send one)?

## Seen, not touched

- `docs/STATUS.md` shows `RFC-CHG-MW-021` merged; a recent branch list shows no other open `CHG-MW-02x` id, so 022 is used.
- The 17 outlets in `data/source_register.json` are fewer than the publications in `data/publications.csv`; that difference is not touched here.
- `www.mdda.org.za` returned a 12 KB page with no report links visible to a script; the card says so.

## Approval

This RFC grants no push of code, merge, deploy or ingest. The owner's GO of 5 Dec 2026 covers drafting only.

| Role | Name | Head approved | Date | Result |
|---|---|---|---|---|
| Author | author bot | | | |
| Reviewer A | reviewer | | | |
| Reviewer B | reviewer | | | |
| POPIA reviewer | reviewer | | | |
| Change authority | Owner | | | |
