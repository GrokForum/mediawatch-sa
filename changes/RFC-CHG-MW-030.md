# RFC-CHG-MW-030 — Data run 20 Nov–10 Dec 2026 (`neutral_random_v2`) (DEV)

**Status:** Branch `dev/chg-mw-030-data-run-2026-11-20-to-12-10`, created from `origin/main` at `02d996600689c5468b7a66ec184044b865f8d208`. `origin/main` later moved to `a7374f8274b7893b52d99474974f4f850214cd90` (CHG-MW-027b); it was merged forward into this branch (no rebase). Owner GO of 10 Dec 2026: "GO fresh data run from 20 Nov to today, draft PR, indexing off." A draft PR only. Not merged to `main`; not deployed. Merging, marking ready or deploying needs a separate owner GO naming the exact head.  
**Environment:** DEV — this branch only.  
**Pre-change SHA (rollback base):** `02d996600689c5468b7a66ec184044b865f8d208`. Rollback: close the draft PR and delete the branch, or, if ever merged, revert the squash commit. Git is the rollback.  
**Date:** 10 Dec 2026 (Africa/Johannesburg)  
**Repo:** https://github.com/GrokForum/mediawatch-sa (PUBLIC). This RFC does not change GitHub Pages settings, DNS, or indexing. `robots.txt` stays `Disallow: /` and every generated page keeps `noindex`.

---

## Environment plan

| Env | What it is | Points at production? |
|-----|------------|------------------------|
| DEV | This branch and its draft PR. | No. |
| TEST | Not stood up. | — |
| PROD | GitHub Pages, deploying from `main`. | Only after a later owner GO naming the exact head. |

---

## Goal

Run the register's existing pipeline for articles and public posts published **20 Nov 2026 to 10 Dec 2026** (Africa/Johannesburg), across the outlets already configured in `data/collectors.json` (News24, Daily Investor, Newsday, Daily Maverick, GroundUp, The Citizen) and the tracked journalists' and desks' public X posts in `data/people.csv`, and code new findings under METHODOLOGY 0.5. Outlets that are parked in `docs/LATER.md` or have no collector (IOL and EWN stay a watch; Mail & Guardian, the broadcasters, the Arena and Media24 Afrikaans titles) are not added in this change.

## Pre-registration (`neutral_random_v2`)

`neutral_random_v1` states that a later end date is a new algorithm version, not an edit of the v1 seed. This change registers `neutral_random_v2` in `data/sampling/neutral_random_v2.json`:

- Window `2026-11-20` to `2026-12-10` inclusive, seed `20261210`, k = 2 per outlet per ISO week, same sort, draw and replacement rules as v1.
- The window overlaps v1 on 20 Nov 2026 only. Any URL already in a v1 draw, fetch-status or replacement table is dropped before the draw, so no article is sampled twice.
- Known paywall URLs and private-names denylist hits are dropped before the draw, as in v1.
- **Headline-free tables.** The committed v2 candidate, draw and fetch-status tables keep the title/headline column but leave it blank. Headlines appear only on coded article rows, where the CHG-MW-022 headline privacy tests apply.
- The rule file pins the sha256 of the candidates file and is committed before the draw is run.

## News24 collector source

The v1 dated sitemap pattern (`/news24/sitemapindex/0/{y}/{m}/{d}`) now redirects to a 404 for every day in the window (21 errors logged in `data/collector_errors.csv`, run `collect-030-2026-12-10`). News24's `robots.txt` now lists Arc outbound sitemaps. `data/collectors.json` switches the News24 `dated_sitemap_pattern` to the dated Arc sitemap (`/arc/outboundfeeds/sitemap/{YYYY-MM-DD}/?outputType=xml`) and keeps the old pattern as `dated_sitemap_pattern_v1` for the record. Each dated Arc file lists about 100 URLs by last-modified day and no pagination was found, so the News24 universe may be smaller than the full output for a day; this is recorded as a limit. The locked v1 candidates file is not touched. TLS verification stays on; the two standing TLS watch errors (SAPS, `feeds.24.com`) were logged again and the runs continued.

## Collection and draw

| Outlet | Candidates in window | Slots | URLs tried | Skipped as paywalled | Skipped as not an article | Coded |
|---|---|---|---|---|---|---|
| The Citizen | 1,703 | 8 | 9 | 0 | 1 (site home page) | 8 |
| News24 | 966 | 8 | 48 | 40 (`paywall_access` locked) | 0 | 8 |
| Daily Maverick | 742 | 8 | 8 | 0 | 0 | 8 |
| Newsday | 203 | 8 | 8 | 0 | 0 | 8 |
| Daily Investor | 196 | 8 | 8 | 0 | 0 | 8 |
| GroundUp | 68 | 8 | 8 | 0 | 0 | 8 |
| **Total** | **3,878** | **48** | **89** | **40** | **1** | **48** |

The draw reproduces byte for byte from the rule file and the pinned candidates file. Every coded article was read as free full text with no login, no paywall bypass and TLS verification on.

**News24 locked pages.** The Arc News24 pages serve a teaser plus page chrome when an article is premium, and mark it `"paywall_access":"locked"` in the page data. The first fetch pass counted those teasers as full text. `scripts/fetch_draw.py` now treats `paywall_access` locked as paywalled and a bare home page as not an article (three new unit tests). The v2 fetch was rerun from scratch. Nothing was coded from a teaser. 40 of the 48 News24 URLs tried were locked, so the News24 v2 sample is mostly free business, opinion and service pieces. Its politics and editors' columns in the window were locked.

**Out-of-window page dates.** Two Citizen slots (`A-CIT-NRV2-2026W48-1`, `-W48-2`) carry page dates of 2022 and 2024. They entered the pool by sitemap last-modified date, which the locked date order allows when a URL has no date. They were kept as drawn, coded clean and flagged with `out_of_window_note`. Two News24 opinion pages carry page metadata dates that do not match the date in their URL; the URL date is used and `published_at_precision` says so.

## Public posts

The tracked accounts' X timelines were read in full for the window with the X API (`sample_frame` `purposive`). Pieter du Toit: 33 posts, 4 coded (5 findings). @NewsdayZA: 204 posts, 2 coded. @DailyInvestorSA: 278 posts, none coded. Kyle Cowan, Bianke Neethling and Alishia Seckam: 0 posts in the window. Adriaan Basson's account is no longer on X (CHG-MW-027), so none of his posts could be read.

A post is judged on its own text. No post was coded from the paywalled article it links to. Considered but not coded: three replies by Pieter du Toit in a personal dispute with ActionSA leaders, and a quote of a locked Basson column whose target is not shown in the post. ActionSA leaders publicly accused News24 editors of favouring the DA in this window (Alleged). The register records that dispute as context only.

## Coding results (METHODOLOGY 0.5)

| Outlet | v2 articles | Coded clean | Article findings | Post findings |
|---|---|---|---|---|
| News24 | 8 | 8 | 0 | 5 (Pieter du Toit) |
| Daily Investor | 8 | 8 | 0 | 0 |
| Newsday | 8 | 6 | 3 (desk) | 2 (desk) |
| Daily Maverick | 8 | 8 | 0 | 0 |
| GroundUp | 8 | 8 | 0 | 0 |
| The Citizen | 8 | 8 | 0 | 0 |

| Finding | Actor | Direction | Driver | Label |
|---|---|---|---|---|
| `F-ND-NRV2-01` | ActionSA (target inferred) | AGAINST | headline_body_gap | Alleged |
| `F-ND-NRV2-02` | ANC | AGAINST | missing_right_of_reply | Alleged |
| `F-ND-NRV2-03` | Panyaza Lesufi | AGAINST | missing_right_of_reply | Alleged |
| `F-ND-V2X-01` | ANC | AGAINST | framing | Alleged |
| `F-ND-V2X-02` | DA | FOR | framing | Alleged |
| `F-N24-V2X-PDT-01` | ActionSA | AGAINST | framing | Not established |
| `F-N24-V2X-PDT-02` | ActionSA | AGAINST | framing | Not established |
| `F-N24-V2X-PDT-03` | ANC | AGAINST | framing | Not established |
| `F-N24-V2X-PDT-04` | Panyaza Lesufi | AGAINST | framing | Established (borderline) |
| `F-N24-V2X-PDT-05` | Jacob Zuma | AGAINST | framing | Established (borderline) |

Each finding quotes the exact line, links the source and carries both steelmans. ActionSA and Panyaza Lesufi are new actors and are not in `data/actor_axis_map.csv`, so they add to the scorecards but not to the lean roll-up. No corrections by an outlet were seen in the window.

**Scorecard effect.** News24 ANC rises from *n*=5 to 6 (provisional). Newsday ANC rises from 7 to 9 (provisional). **Newsday DA rises from 4 to 5 and so moves from findings-only to provisional** on `F-ND-V2X-02`. That finding was coded on its merits; the threshold crossing is flagged for the owner. The roll-up lines in RFC-CHG-MW-009 are regenerated, as its unit test requires.

**Site.** Findings on v2 articles and posts render as usual. The site's sample lists and denominators still describe `neutral_random_v1` only. The 45 coded-clean v2 articles are stored in the data (`v2_draw`, `balanced_controls`) but are not yet listed on the site. Showing a v2 sample block is left for a follow-up change.

## Privacy (POPIA)

Journalists, editors and politicians are named only in their public role. No private person is named in any new finding. One new headline matched the risky-headline pattern (`A-ND-NRV2-2026W47-2`, a private school rebuilt after wildfires; institutional, no child or person named). It was reviewed and listed in `tests/headline_reviewed_ids.txt`. The initiation-deaths headline (`A-CIT-NRV2-2026W50-2`) names no one. Nothing was held back.

## Tests

`tests/test_v2_sample.py` checks the following:

- the 48 v2 articles match the fetch-status table;
- every v2 article is either coded clean or carries a finding;
- the ten new findings use allowed labels and carry both steelmans;
- each post quote is verbatim from the stored post text.

Indexing stays off: `test_every_page_noindex_and_robots` still asserts `Disallow: /` and `noindex`.

## Questions for the owner

1. Approve `neutral_random_v2` as registered and the News24 switch to Arc dated sitemaps, which list about 100 URLs per day.
2. News24's v2 sample is 8 free items out of 48 tried. Keep it, or record News24 as paywall-limited for this window?
3. Keep the two Citizen pages dated 2022 and 2024 as drawn, or change the date rule in a later version?
4. Newsday DA crosses to provisional on this run. Publish as is?
5. Newsday's desk posts lean on DA voices on coalition stories. Is this a sourcing pattern worth a purposive check?
6. Add a v2 sample block to the site in a follow-up?

## Rollback

Close the draft PR and delete the branch. If it is ever merged, revert the squash commit. The base for rollback is `02d996600689c5468b7a66ec184044b865f8d208`, or `a7374f8274b7893b52d99474974f4f850214cd90` as merged forward.
