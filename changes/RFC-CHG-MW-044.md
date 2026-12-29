# RFC-CHG-MW-044: TrustWatch pilot pages under /trust/

**Status:** DEV draft. Branch dev/chg-mw-044-trustwatch-pilot. Not pushed, merged or deployed.
**Base:** origin/main f200d63ee494a69923c6d09c720476498285282f.
**Date:** 29 Dec 2026 (Africa/Johannesburg).
**Environment:** DEV only. robots.txt stays Disallow: /, every page keeps noindex, nofollow, and the site keeps its DRAFT banner and indexable: false.

## 1. Decision

Owner decision (29 Dec 2026): GO TRUST-001.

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
- data/trust/scores.csv: outlet_id, criterion, score, fact, source_url, source_url_2, checked_on.
- More outlets can be added by adding rows to these files. scripts/trust_pages.py builds one page per outlet row.

### Scoring rules

- Each criterion scores 0, 1 or 2. Where the evidence is missing or does not settle the criterion, the score is "unknown". Unknown is never guessed and never counted as 0.
- The page shows the known score (points on known criteria), the number of unknown criteria, and the possible total out of 20, from the known points to the known points plus 2 for each unknown criterion.
- A provisional band is given only when the whole possible range falls in one band. If the range crosses bands, the band is shown as not settled. If fewer than 6 criteria are known, the result is insufficient evidence.
- All totals and bands are provisional until the pilot is calibrated.
- Every score of 0 or 1 is shown with the fact it rests on, in neutral wording.

### Tier proposals

Tier proposals are advice only. A proposal does not add an outlet to any source list. Nothing in this change adds an outlet to the collector configuration, the publication register or any source list.

### Pilot results (sources checked 29 Dec 2026)

| Outlet | Known score | Unknown criteria | Possible total | Provisional band | Tier proposal (advice only) |
|---|---|---|---|---|---|
| Grocott's Mail | 18 of 18 on 9 known criteria | 1 | 18 to 20 of 20 (90% to 100%) | high trust | tier 2 (local) |
| Journal News | 7 of 12 on 6 known criteria | 4 | 7 to 15 of 20 (35% to 75%) | not settled (range from low trust to generally trustworthy) | none |

## 3. Files

- data/trust/outlets.csv, data/trust/scores.csv: new.
- scripts/trust_pages.py: new; loads and checks the data and renders the /trust/ pages.
- scripts/build_site.py: navigation link, Method section, page writing, manifest entry and llms.txt link.
- tests/test_trustwatch_044.py: new tests.
- tests/test_site.py: the output allowlist accepts the new top-level trust/ directory.
- changes/RFC-CHG-MW-044.md: this record.
- tests/view_scan_attestation.json: refreshed in a separate final commit.

## 4. What stays

All coded data, findings, bias scores, thresholds, method flags, collector settings and the publication register are unchanged. No collection or draw is run.

## 5. Privacy and sources

Only outlets and their editors in their public roles are named. No personal phone numbers or personal email addresses are published. Sources were read from public pages with a normal user agent and TLS verification on, without logins or paywall bypass.

## 6. Right of reply and corrections

An outlet, or anyone named on the TrustWatch pages, may respond to a score or ask for a correction at privacy@grokforum.site. Confirmed errors are corrected.

## 7. Rollback

A forward commit that removes the /trust/ pages, the data files and the navigation link. No data migration is involved.
