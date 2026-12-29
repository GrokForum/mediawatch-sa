# RFC-CHG-MW-038: Publications view after the pilot, and a source-expansion plan (DEV)

**Status:** DRAFT. Local branch `dev/chg-mw-038-publications-post-pilot`. Nothing has been pushed, opened as a pull request, merged or deployed. This is a code, view and docs change, so it needs the owner's GO on the exact head, passed through the project manager.
**Pre-change SHA (rollback base):** `96c320b5a2a2ad8df28614e58068c4b81c3aed34` (`origin/main`, CHG-MW-037, fetched 29 Dec 2026).
**Date:** 29 Dec 2026 (Africa/Johannesburg).
**Environment:** DEV only. `robots.txt` stays `Disallow: /`, every page keeps `noindex, nofollow`, and `manifest.json` keeps `indexable: false`.

## Owner request

29 Dec 2026: "rfc: this view needs to be updated; we are past pilot and there must be more sources." The request came with a screenshot of the Publications page (`/`).

## 1. The current view and why it is out of date

On `origin/main` the Publications page splits outlets into three pilot-era groups:

- **"Pilot publications"**: News24, Daily Investor and Newsday. The columns count only the locked `neutral_random_v1` sample (1 May to 20 Nov 2026).
- **"Phase 2 (not yet past the coverage gate)"**: Daily Maverick, GroundUp and The Citizen, again with v1 counts only.
- **"Error watch (outside the pilot sample)"**: IOL and EWN.

Since then, four later draws have coded all six collector outlets: `neutral_random_v2` (20 Nov to 10 Dec, CHG-MW-030c), `v4` (10 to 15 Dec, CHG-MW-034), `v5` (15 to 22 Dec, CHG-MW-036) and `v6` (22 to 29 Dec, CHG-MW-037). The page shows none of these. For example, it shows Daily Maverick as 60 coded and 60 clean, but Daily Maverick now has 78 coded articles, and its 4 findings all come from v5 and v6. The heading reads "register (pilot)". The publication register (`data/publications.csv`) lists 22 outlets, but the page shows only 8.

## 2. Inventory (computed from the data on `origin/main`)

Counting rules, the same ones the new page uses:
- **Articles coded**: article rows coded in the sample. Paywalled rows recorded as metadata only, with no shown finding, are not counted. News24 has 8 such rows.
- **Coded clean**: coded articles with no finding recorded.
- **Findings shown**: findings rendered on the site. Paywalled findings are excluded.
- **Excluded**: findings excluded because they rested on a paywalled piece.

| Outlet | Samples with coded data | Articles coded | Coded clean | Findings shown | Excluded (paywalled) | Status on the new page |
|---|---|---|---|---|---|---|
| News24 | earlier coding, v1, v2 (incl. 40 locked tries), v4, v5, v6, public posts | 157 | 140 | 49 (42 on public posts) | 20 | Scored |
| Daily Investor | earlier coding, v1, v2, v4, v5, v6, public posts | 96 | 80 | 20 (3 on public posts) | 0 | Scored |
| Newsday | earlier coding, v1, v2, v4, v5, v6, public posts | 92 | 69 | 36 (7 on public posts) | 0 | Scored |
| Daily Maverick | v1, v2, v4, v5, v6 | 78 | 76 | 4 | 0 | Scores held by the coverage gate |
| The Citizen | v1, v2, v4, v5, v6 | 80 | 78 | 2 | 0 | Scores held by the coverage gate |
| GroundUp | v1, v2, v4, v5 (0 candidates in v6) | 74 | 74 | 0 | 0 | Scores held by the coverage gate |
| IOL | error watch (purposive) | 1 | 0 | 1 | 0 | Findings-only below threshold |
| EWN | error watch (purposive) | 1 | 0 | 1 | 0 | Findings-only below threshold |
| **Total** | | **579** | **517** | **113** | **20** | |

Per-sample breakdown (articles coded / coded clean / findings shown / excluded):

| Outlet | Earlier | v1 | v2 | v4 | v5 | v6 | Error watch | Public posts (findings) |
|---|---|---|---|---|---|---|---|---|
| News24 | 37/23/4/20 | 60/60/0/0 | 48/45/3/0 | 4/4/0/0 | 4/4/0/0 | 4/4/0/0 | none | 42 |
| Daily Investor | 16/2/15/0 | 60/58/2/0 | 8/8/0/0 | 4/4/0/0 | 4/4/0/0 | 4/4/0/0 | none | 3 |
| Newsday | 20/6/18/0 | 52/46/7/0 | 8/6/3/0 | 4/4/0/0 | 4/3/1/0 | 4/4/0/0 | none | 7 |
| Daily Maverick | none | 60/60/0/0 | 8/8/0/0 | 4/4/0/0 | 4/3/1/0 | 2/1/3/0 | none | none |
| The Citizen | none | 60/58/2/0 | 8/8/0/0 | 4/4/0/0 | 4/4/0/0 | 4/4/0/0 | none | none |
| GroundUp | none | 60/60/0/0 | 8/8/0/0 | 4/4/0/0 | 2/2/0/0 | none | none | none |
| IOL | none | none | none | none | none | none | 1/0/1/0 | none |
| EWN | none | none | none | none | none | none | 1/0/1/0 | none |

**Collector coverage.** `data/collectors.json` covers six outlets: News24, Daily Investor, Newsday, Daily Maverick, GroundUp and The Citizen. All six have coded data, so no outlet is "collected, not yet coded" today.

**Registered but not collected (14).** These are in `data/publications.csv` but have no collector and no coded data:
- Netwerk24, Rapport, TimesLIVE, Sunday Times, Mail & Guardian, Business Day, eNCA, SABC News, Maroela Media, Moneyweb, Sowetan, BizNews and Newzroom Afrika.
- City Press, which closed on 10 May 2026 and is archive only.

**Not in the register at all.** The South African, Briefly News and Daily Dispatch are named only as reach-test candidates in RFC-CHG-MW-012. Politicsweb is drafted as an opinion outlet in RFC-CHG-MW-011 and listed in the RFC-CHG-MW-019 source register, but it is not in `publications.csv`.

## 3. Proposed post-pilot Publications view (implemented on this branch)

- **Heading.** "South African media bias register", with "(pilot)" removed.
- **Intro.** Gives the data-as-of date and says the page lists all 22 registered outlets, 8 of them with coded data summed over every sample.
- **Table 1, "All outlets with coded data".** One row per outlet, with columns Publication, Owner group, Articles coded, Coded clean, Findings shown, Excluded (paywalled) and Status, plus a totals row.
- **Status key.** It explains the three statuses and says the coverage gate is an open owner decision.
- **Table 2, "Breakdown by sample".** One row per outlet and sample. A note discloses that the News24 v2 replacement sequence is not a random draw.
- **Table 3, "Registered outlets without coded data yet".** Shows whether each outlet is in the collector, and its status: Not yet collected, Collected, not yet coded, or Closed; archive only.
- **Generated counts.** Every count and status is computed at build time from `data/*findings*.json`, `data/paywall_exclusions.csv`, `data/publications.csv` and `data/collectors.json`. Nothing is hand-typed.
- **Stale phase-2 sentence.** On the phase-2 publication and writer pages, "Findings from the locked v1 sample are shown" becomes "Findings from the coded samples are shown", because later draws have since added findings. The gate itself and the "Scores not published" block are unchanged.

## 4. How scoring thresholds apply now (no method change)

- **n thresholds (METHODOLOGY, sample sizes).** A publication-by-actor score needs *n* of at least 10. From 5 to 9 the score is provisional. Below 5, only findings are shown. This change does not alter these thresholds.
- **"Scored" status.** An outlet is "Scored" when at least one named actor on its scorecard reaches provisional or full. News24, Daily Investor and Newsday qualify.
- **"Findings-only below threshold".** IOL and EWN each have *n* = 1.
- **Coverage gate (RFC-CHG-MW-010).** Daily Maverick, GroundUp and The Citizen still show findings but no scores until the owner signs off that the pilot has been reviewed. No such sign-off is recorded. The gate stays in force on this branch, and the page says it is an open owner decision.
- **Decision L (RFC-CHG-MW-012, closed by RFC-CHG-MW-016 on 29 Nov 2026).** Keep all 22 registered outlets, with nine owner-named under R4. Table 3 follows this by listing every registered outlet.

## 5. Owner decisions needed (not implemented as decided)

1. **Coverage gate.** Should the phase-2 coverage gate be retired, so Daily Maverick, GroundUp and The Citizen are scored under the normal *n* thresholds?
   - (a) Keep the gate until a named pilot review.
   - (b) Retire the gate and apply the *n* thresholds.
   - (c) Retire the gate only for outlets whose neutral-random sample reaches a set size.
   - Current behaviour, kept here: (a).
2. **Status wording.** Is "Scored" right for an outlet that has only provisional actor scores, or should it read "Scored (provisional)"?
   - (a) "Scored" for any provisional or full actor score.
   - (b) Separate "Scored" and "Scored (provisional)".
   - Current behaviour: (a).
3. **Outlets without coded data.** Should the Publications page list registered outlets that have no coded data yet?
   - (a) List them, as on this branch.
   - (b) Show only outlets with coded data.
4. **Next collector outlets.** Which outlets should be added to the weekly collector for `neutral_random_v7` onward? See the plan in section 6.
   - (a) The free-observed group first: IOL, Mail & Guardian, EWN, Maroela Media.
   - (b) (a) plus the mixed group: Sowetan, BizNews, Moneyweb, Politicsweb.
   - (c) A different set named by the owner.
5. **Paywalled outlets.** Should mostly paywalled outlets (TimesLIVE, Sunday Times, Business Day, Netwerk24, Rapport) be sampled on the free portion only?
   - (a) Yes, with free-portion counts reported separately (METHODOLOGY 5a.5).
   - (b) Wait.
6. **Candidates outside the register.** Should The South African, Briefly News, Daily Dispatch or Politicsweb be added to `publications.csv`?
7. **Broadcasters.** eNCA, SABC News and Newzroom Afrika need a rule for transcripts and clips (coverage plan phase 3). SABC News also failed TLS verification on 3 Dec 2026. Should a transcript rule be drafted?

## 6. Source-expansion plan (proposal only; no collector change on this branch)

Access facts come from the RFC-CHG-MW-019 source register, probed on 3 Dec 2026. Each outlet must be re-probed before it is added.

| Order | Outlet | Access (3 Dec 2026) | Working source | Notes |
|---|---|---|---|---|
| 1 | IOL | free observed | RSS `https://iol.co.za/rss/`, sitemap | robots allows articles. The www host redirects. |
| 1 | Mail & Guardian | free observed; metering beyond the sample Not established | RSS `https://mg.co.za/rss/` | Per-item free check. |
| 1 | EWN | free observed | sitemap (latest 60 items) | Needs at least a daily collection or items are missed. |
| 1 | Maroela Media | free observed | RSS `https://maroelamedia.co.za/feed/` | Afrikaans, so it needs an Afrikaans-capable coder. robots has ai-train=no; we analyse only and do not train. |
| 2 | Sowetan | mixed | RSS / news sitemap | Some items are locked. |
| 2 | BizNews | mixed | news sitemap | Premium items are skipped. |
| 2 | Moneyweb | mixed, metered | RSS | Expect low free yield. |
| 2 | Politicsweb | mixed, opinion | RSS | Needs the RFC-CHG-MW-011 OPINION label decision. |
| 3 | TimesLIVE, Sunday Times, Business Day, Netwerk24, Rapport | mostly paywalled | RSS / dated sitemaps | Free portion only, if the owner agrees (decision 5). |
| hold | SABC News | blocked (TLS chain did not verify) | none | Never disable verification. Retry at each review. |
| hold | eNCA, Newzroom Afrika | not in the source register | none | Needs the broadcaster transcript rule. |
| none | City Press | closed | none | Archive only. |

Rules for every addition:
- Read robots.txt first and obey it.
- Use the outlet's public RSS feed or sitemap.
- Code only free content, or the free portion a non-subscriber sees.
- Use the project's own collector User-Agent, with no spoofing.
- No login, subscription or archive workaround.
- Keep TLS verification on, and log errors.
- Apply the private-names filter before each draw.
- Each addition is its own reviewed change. Weekly samples from v7 onward then draw from the wider set, with the same k per outlet per ISO week unless the owner decides otherwise.

## 7. Files changed

- `scripts/build_site.py`: Publications view helpers and the new home page. The phase-2 sentence now says "coded samples".
- `tests/test_publications_view.py` (new): checks that cumulative and per-sample counts match an independent recount from the data, that the breakdown sums to the cumulative totals, that every registered outlet is listed once, that statuses follow the existing rules and the gate, that the outdated pilot phrases are gone, that counts change when the data changes, and that robots and noindex stay off.
- `tests/test_site.py`: two home-page assertions updated to the new headings. The publication-page and gate checks are unchanged.
- `tests/view_scan_attestation.json`: re-attested after the view scan found 0 hits.
- `changes/RFC-CHG-MW-038.md`: this record.
- `docs/STATUS.md`: one row.

No data file, method text, collector or scoring code changes.

## 8. Success criteria

- The Publications page shows one cumulative table, the per-sample breakdown, a status per outlet and the data-as-of date, with all counts generated from data.
- Phase-2 scores stay unpublished, and scorecards are unchanged.
- The full test suite, gitleaks and the review kit pass.
- Indexing stays off.

## 9. Rollback

Rollback is git. Revert the change commit on the branch, or, after a merge, revert the squash commit on `main` with a new forward commit. The base is `96c320b5a2a2ad8df28614e58068c4b81c3aed34`. No data migration is involved.

## 10. Seen, not touched

- The manifest `counts.publications` still reports 3 (the pilot count) and `phase2_publications` reports 3. `data_window` still reads 1 May to 20 Nov 2026.
- The coverage plan page still describes the pilot phases.
- `validate_schema.py` does not cover the three phase-2 files (known issue from CHG-MW-037).
- Seven broken internal links point to one missing Daily Investor writer page (known issue).
- Some Citizen v1 sample rows carry dates before May 2026, a lastmod artefact already flagged in CHG-MW-010.

## Result

Pending review.

## Review fix (attestation)

The first review found that the committed view-scan attestation did not match the committed tree, so the attestation test (and the deploy workflow's test step) would have failed. The privacy scan itself was clean (0 hits). The attestation was regenerated as the last step. Note: the local private-name list had lost one term when copied into this worktree; it was restored before re-attesting, so the attested term count is back to 50; no published text depends on that count.

Known issues carried to the follow-up change (CHG-MW-039): the cumulative tables blend free-text and free-portion counts, which §5a.5 says must be reported separately (for example, 52 of News24's 157 coded articles and 3 of the 113 shown findings are free-portion); the per-sample breakdown iterates a fixed sample list, so a later sample would appear in the cumulative totals but not in the breakdown; two News24 rows share one URL (pre-existing, no findings).
