# RFC-CHG-MW-044: TrustWatch pilot pages under /trust/

**Status:** Merged into main through PR #34 (https://github.com/GrokForum/mediawatch-sa/pull/34), squash commit e74311eec760bf6b83ca0bcce91473853311fb61.
**Base:** origin/main f200d63ee494a69923c6d09c720476498285282f.
**Date:** 29 Dec 2026 (Africa/Johannesburg).
**Environment:** DEV only. robots.txt stays Disallow: /, every page keeps noindex, nofollow, and the site keeps its DRAFT banner and indexable: false.

## 1. Decision

Owner decision (29 Dec 2026): the project owner approved TRUST-001.

TrustWatch is built as a /trust/ module of the MediaWatch SA site. It rates how far a news outlet meets published criteria for transparency and journalistic practice, regardless of bias. It does not change any MediaWatch bias score.

## 2. Change

### Pages

- /trust/ explains the method, lists the ten criteria and the proposed bands (labelled provisional), shows the pilot outlets, states that tier proposals are advice only, and gives the right of reply and corrections note.
- /trust/grocotts-mail/ and /trust/journal-news/ show a table of the ten criteria. Each row gives the score, the fact it rests on, the source link and the date checked. Below the table the page shows the known score, the number of unknown criteria, the possible total out of 20 and the provisional band.
- The Method page gains a TrustWatch section linking to /trust/.
- The site navigation gains a TrustWatch link, and llms.txt lists /trust/.
- manifest.json gains a "trust" entry with the data file hashes and, for each outlet, the known points, unknown count, possible total range, provisional band and tier proposal.

### Data

- data/trust/outlets.csv: outlet_id, name, slug, base, tier_proposal, advertising_note.
- data/trust/scores.csv: outlet_id, criterion, score, fact, source_url, source_url_2, checked_on, and optional source_url_3 for a third source.
- More outlets can be added by adding rows to these files. scripts/trust_pages.py builds one page per outlet row.

### Scoring rules

- Each criterion scores 0, 1 or 2. Where the evidence is missing or does not settle the criterion, the score is "unknown". Unknown is never guessed and never counted as 0.
- Unknown criteria are not counted as 0. This replaces the earlier rule that said unknown scores count as 0 ("Unknown scores 0"). If every unknown were counted as 0, Journal News would have shown 7 of 20, about 35% (met few criteria checked). This method instead shows its possible range, 7 to 17 of 20, and gives the result as insufficient evidence because only 5 criteria are known.
- Every outlet must have one row for each of the ten criteria; a missing row fails the build. Each outlet must have a unique slug; duplicate slugs fail the build.
- Criterion 5 (corrections practice): A published corrections policy together with visible corrections scores 2; only one of the two scores 1; if the outlet confirms, or other evidence shows, that the outlet had no corrections policy and made no corrections as at the date checked, the score is 0; otherwise, if neither was found on the sources checked, the score is unknown.
- The page shows the known score (points on known criteria), the number of unknown criteria, and the possible total out of 20, from the known points to the known points plus 2 for each unknown criterion.
- A provisional band is given only when the whole possible range falls in one band. If the range crosses bands, the band is shown as not settled. The text then gives only the number of unknown criteria and the possible total, and names no band. The existing minimum is 6 known criteria: if fewer than 6 criteria are known, the result is insufficient evidence, and neither a band nor a tier is shown.
- The build fails if a tier proposal is not allowed by the outlet's settled provisional band. Tier 2 requires "met most criteria checked" or "met many criteria checked" and criteria 1 to 3 met. Tier 3 requires "met many criteria checked" with gaps in criteria 1 to 3, or "met some criteria checked". "met few criteria checked", insufficient evidence and not settled allow no tier. Tier 1 and any other tier value fail the build.
- Where something was not found, the fact names the list or pages checked and the date checked. Not finding something on the named sources does not show that it does not exist.
- All totals and bands are provisional until these first ratings are calibrated.
- Every score of 0 or 1 is shown with the fact it rests on, in neutral wording.

### Tier proposals

Tier proposals are advice only. A proposal does not add an outlet to any source list. Nothing in this change adds an outlet to the collector configuration, the publication register or any source list.

### Results for the first outlets rated (sources checked 29 Dec 2026)

| Outlet | Known score | Unknown criteria | Possible total | Provisional band | Tier proposal (advice only) |
|---|---|---|---|---|---|
| Grocott's Mail | 16 of 16 on 8 known criteria | 2 | 16 to 20 of 20 (80% to 100%) | met most criteria checked (provisional) | tier 2 (local) |
| Journal News | 7 of 10 on 5 known criteria | 5 | 7 to 17 of 20 (35% to 85%) | insufficient evidence | none |

Grocott's Mail's rulings-record criterion is unknown because only the titles of Press Council rulings were checked. Journal News's ethics and complaints criterion is unknown because not finding a complaints route on the sources checked does not show that none exists.

Each tier proposal is described as an internal suggestion, not an endorsement, accreditation or recommendation. A tier is shown only on Grocott's Mail among these first outlets.

The TrustWatch pages show the date their sources were checked (29 December 2026) in their banner and data-date line. Other pages keep the main site's data date. The llms.txt file and the trust entry in manifest.json give the same bands, tier descriptions and notices as the pages. The llms.txt file lists each criterion's fact, source and date checked.

### Public wording

Published pages, manifest.json and llms.txt describe these as the first outlets rated, with provisional ratings, instead of using the build-stage word "pilot". The Method and Coverage plan pages use reader-facing wording for the earlier set of articles and outlets with the same meaning. A test scans the built site for this word. It permits only three existing input-file paths in the manifest (data/news24_pilot_findings.json, data/dailyinvestor_pilot_findings.json and data/newsday_pilot_findings.json), which name actual files. Change records in changes/ may retain the word.

## 3. Files

- data/trust/outlets.csv, data/trust/scores.csv: new.
- scripts/trust_pages.py: new; loads and checks the data and renders the /trust/ pages.
- scripts/build_site.py: reader-facing wording on the Method and Coverage plan pages, navigation link, Method section, page writing, dates on /trust/ pages, manifest entry and llms.txt section.
- tests/test_trustwatch_044.py: new tests.
- tests/test_site.py: the output allowlist accepts the new top-level trust/ directory; the data-date test expects the TrustWatch check date on /trust/ pages only.
- changes/RFC-CHG-MW-044.md: this record.
- tests/view_scan_attestation.json: refreshed in a separate final commit.

## 4. What stays

All coded data, findings, bias scores, thresholds, method flags, collector settings and the publication register are unchanged. No collection or draw is run.

## 5. Privacy and sources

Only outlets and their editors in their public roles are named. No personal phone numbers or personal email addresses are published. Sources were read from public pages with a normal user agent and TLS verification on, without logins or paywall bypass.

## 6. Right of reply and corrections

Right of reply: an outlet, or anyone named on these pages, may respond to a score, give further information, or ask for a correction by writing to privacy@grokforum.site. We will consider every response. If the outlet asks, we will publish its response alongside the score, and we will re-check any score the response affects.

Corrections: if a score rests on a fact that turns out to be wrong or out of date, the score is re-checked and corrected, and the change is recorded on the corrections page with the date. Report errors to privacy@grokforum.site.

The corrections page is /corrections/. The Method section of /trust/ contains the following statement, linked from each outlet page:

About these ratings. TrustWatch checks whether a news outlet meets ten published criteria for transparency and journalistic practice, using public sources. Each score is shown with the fact it rests on, the source and the date checked. Where a fact says something was "not found", that means it was not found in the sources named, on the date checked. It does not mean the thing does not exist. Scores, totals and bands are our assessment of how far the outlet met these criteria on that evidence. They are not findings about the outlet's honesty, motives or the truth of its reporting. Bands are provisional until these first ratings are calibrated. Outlets can respond or ask for a correction at privacy@grokforum.site.

## 7. Rollback

A forward commit that removes the /trust/ pages, the data files and the navigation link. No data migration is involved.
