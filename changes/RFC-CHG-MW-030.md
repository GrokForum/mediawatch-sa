# RFC-CHG-MW-030 — Data run 20 Nov–10 Dec 2026 (`neutral_random_v2`) (DEV)

**Status:** Branch `dev/chg-mw-030-data-run-2026-11-20-to-12-10`, created from `origin/main` at `02d996600689c5468b7a66ec184044b865f8d208`. Owner GO of 10 Dec 2026: "GO fresh data run from 20 Nov to today, draft PR, indexing off." A draft PR only. Not merged to `main`; not deployed. Merging, marking ready or deploying needs a separate owner GO naming the exact head.  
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
