# RFC-CHG-MW-030 — Data run 20 Nov–10 Dec 2026 (`neutral_random_v2`) (DEV)

**Status (CHG-MW-030c):** This content is carried by branch `dev/chg-mw-030c-data-run`, one fresh commit from `origin/main` at `a7374f8274b7893b52d99474974f4f850214cd90`. It replaces the CHG-MW-030b branch, whose history is not reused. It applies the owner's privacy rule of 10 Dec 2026 (see "CHG-MW-030c" below) and keeps the real fixes of the second-round reviews. Pushing, opening a PR, merging or deploying needs an owner GO naming the head.  
**History:** The first branch was `dev/chg-mw-030-data-run-2026-11-20-to-12-10`, created from `origin/main` at `02d996600689c5468b7a66ec184044b865f8d208`. `origin/main` later moved to `a7374f8274b7893b52d99474974f4f850214cd90` (CHG-MW-027b); it was merged forward into this branch (no rebase). Owner GO of 10 Dec 2026: "GO fresh data run from 20 Nov to today, draft PR, indexing off." A draft PR only. Not merged to `main`; not deployed. Merging, marking ready or deploying needs a separate owner GO naming the exact head.  
**Revision 2 (10 Dec 2026):** the owner replaced the "no paywalled content" rule with "code what a non-subscriber sees" (owner message, 10 Dec 2026). This revision adds forward commits only; nothing in it is pushed until a separate owner GO names the head. See "Revision 2" below.
**Environment:** DEV — this branch only.  
**Pre-change SHA (rollback base):** `a7374f8274b7893b52d99474974f4f850214cd90` for CHG-MW-030c (the first branch started at `02d996600689c5468b7a66ec184044b865f8d208`). Rollback: delete the branch, or, if ever merged, revert the squash commit. Git is the rollback.  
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

| Outlet | Candidates in window | Slots | URLs tried | Locked at source (first pass) | Skipped as not an article | Coded |
|---|---|---|---|---|---|---|
| The Citizen | 1,703 | 8 | 9 | 0 | 1 (site home page) | 8 |
| News24 | 966 | 8 | 48 | 40 (`paywall_access` locked; coded from the free portion in revision 2) | 0 | 8 free text + 40 free portion (8 in the `neutral_random` frame, one per slot: 1 free drawn + 7 locked drawn; 40 `replacement_after_locked`: 33 locked tries + 7 free-text replacement picks, see the second-review fix) |
| Daily Maverick | 742 | 8 | 8 | 0 | 0 | 8 |
| Newsday | 203 | 8 | 8 | 0 | 0 | 8 |
| Daily Investor | 196 | 8 | 8 | 0 | 0 | 8 |
| GroundUp | 68 | 8 | 8 | 0 | 0 | 8 |
| **Total** | **3,878** | **48** | **89** | **40** | **1** | **48** |

**Drawable rows (CHG-MW-030b note).** "Candidates in window" counts every collected row. The rows the sampler can actually draw are those with a date inside the window under `sample_neutral_random.row_date` (the row date, else the URL date). Daily Maverick's 742 is 467 dated and drawable plus 275 undated rows that can never be drawn; every other outlet's rows are all dated and drawable (Citizen 1,703, News24 966, Newsday 203, Daily Investor 196, GroundUp 68), so 3,603 of the 3,878 rows were drawable. 284 of News24's 966 rows carry a date only (from the URL, time 00:00), and those sort first within their day.

The draw reproduces byte for byte from the rule file and the pinned candidates file. The first pass replaced locked pages with the next URL, as in v1; revision 2 (below) keeps them and codes their free portion. Every coded page was read with no login, no paywall bypass and TLS verification on.

**News24 locked pages.** The Arc News24 pages serve the headline, a free summary (standfirst), captions and page chrome when an article is premium, with an empty article body, and mark it `"paywall_access":"locked"` in the page data. The first fetch pass counted that as full text; `scripts/fetch_draw.py` was corrected to detect it, and a bare home page is still rejected as not an article. In revision 2 the fetcher captures the visible portion of a locked page instead of rejecting it (see below). 40 of the 48 News24 URLs tried were locked.

**Out-of-window page dates.** Two Citizen slots (`A-CIT-NRV2-2026W48-1`, `-W48-2`) carry page dates of 2022 and 2024. They entered the pool by sitemap last-modified date, which the locked date order allows when a URL has no date. They were kept as drawn, coded clean and flagged with `out_of_window_note`. Both sit in The Citizen's v2 denominator (8 coded pages), and a CI test now requires that note on any v2 article dated outside the window. Two News24 opinion pages carry page metadata dates that do not match the date in their URL; the URL date is used and `published_at_precision` says so.

## Public posts

The tracked accounts' X timelines were read in full for the window with the X API (`sample_frame` `purposive`). Pieter du Toit: 33 posts, 4 coded (5 findings). @NewsdayZA: 204 posts, 2 coded. @DailyInvestorSA: 278 posts, none coded. Kyle Cowan, Bianke Neethling and Alishia Seckam: 0 posts in the window. Adriaan Basson's account is no longer on X (CHG-MW-027), so none of his posts could be read.

A post is judged on its own text and its attached link card, which is public (owner rule, 10 Dec 2026). A post never borrows the body of the locked article it links to. Considered but not coded: three replies by Pieter du Toit in a personal dispute with ActionSA leaders, and a quote of a locked Basson column whose target is not shown in the post. ActionSA leaders publicly accused News24 editors of favouring the DA in this window (Alleged). The register records that dispute as context only.

## Coding results (METHODOLOGY 0.5)

| Outlet | v2 articles | Coded clean | Article findings | Post findings |
|---|---|---|---|---|
| News24 (free text, first pass) | 8 | 8 | 0 | 5 (Pieter du Toit) |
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

**Site.** Findings on v2 articles and posts render as usual. The build adds 26 pages: 14 finding pages, 7 post pages and **5 article pages**, not 48. The generator makes an article page only for an article that carries a finding (or a v1 draw row), so of the 90 new article rows (48 v2 draw rows plus 42 locked or purposive pages) only the 5 with findings get a page: the 3 Basson columns and 2 Newsday articles. The site's sample lists and denominators still describe `neutral_random_v1` only. The coded-clean v2 articles are stored in the data (`v2_draw`, `balanced_controls`) but are not yet listed on the site. Showing a v2 sample block is left for a follow-up change.

## Privacy (POPIA)

Journalists, editors and politicians are named only in their public role. No private person is named in any new finding. One new headline matched the risky-headline pattern (`A-ND-NRV2-2026W47-2`, a private school rebuilt after wildfires; institutional, no child or person named). It was reviewed and listed in `tests/headline_reviewed_ids.txt`. The initiation-deaths headline (`A-CIT-NRV2-2026W50-2`) names no one. Nothing was held back in the first pass; revision 2 adds eight crime, private-person or child items from locked pages, below.

## Tests

`tests/test_v2_sample.py` checks the following:

- the 48 v2 articles match the fetch-status table;
- every v2 article is either coded clean or carries a finding;
- the ten new findings use allowed labels and carry both steelmans;
- each post quote is verbatim from the stored post text.

Indexing stays off: `test_every_page_noindex_and_robots` still asserts `Disallow: /` and `noindex`.

## Revision 2: paywalled pieces are in scope (owner rule, 10 Dec 2026)

**Rule.** Owner, 10 Dec 2026: "Recall that we live with paywalled content and your job is to identify by what they do show, be it free articles or summaries of paywalled content -- this is the view most of us have, therefore this is the view to show." He also said to keep the 8 free News24 articles with no paywall-limited note. This replaces the 17 Nov 2026 rule. `docs/METHODOLOGY.md` §5a, `docs/PAYWALLS.md` and `docs/FREE_ACCESS.md` are rewritten to match.

**What a locked page shows.** The headline, a free summary (standfirst and meta description), visible image captions and the byline. On News24's Arc pages the article body element is empty for locked pieces, so there are no free teaser paragraphs. That is the whole coding unit. Hidden page data, JSON-LD bodies, archives and caches are never read.

**`visible_scope`.** New field on findings and articles (`full_text` or `free_portion`, declared in `data/schema.json`).
- Every finding coded before this revision and not in `data/paywall_exclusions.csv` is set to `full_text` (the field is empty on the 20 excluded rows, which rest on a teaser or an archive copy and are left exactly as they were).
- A `free_portion` finding quotes visible text only (a unit test checks the quote against the stored visible portion), says so on its page ("Free portion only ... the full article may differ"), carries "the full article may differ" in the steelman for the outlet, and is never an omission finding.

**Exclusions file.** `data/paywall_exclusions.csv` is unchanged (20 rows). It now means: findings excluded under the 17 Nov rule that have not been re-opened. A locked piece is excluded under the current rule only where nothing usable is visible. No row was removed. Owner question 7 below asks whether to re-open those 20.

**Fetcher.** `scripts/fetch_draw.py` now has `--paywall-mode free_portion` (default): a locked page is kept as `free_portion` when a readable summary is shown, and is still reported as paywalled when nothing is readable. `--paywall-mode replace` keeps the v1 behaviour. The home-page rejection is unchanged. Five new unit tests cover the visible portion, hidden-body safety and the default mode.

**Coding.** The 40 locked News24 URLs tried in the v2 replacement sequence are now articles coded from their free portion (`v2_locked_try`; 7 are original draw slots, 33 are replacement-sequence tries), plus the two further locked pieces the owner named (du Toit's GNU column and the ANC–ActionSA politics piece, `A-N24-PUR2-*`, `sample_frame` purposive). The Basson "AuctionSA" column is one of the 40 (slot W48 #2, try 1). Of those 42 locked pages, 3 carry findings (all Basson columns) and 39 are clean; a fourth finding is on du Toit's post about one of the columns.

| Item | Result |
|---|---|
| Locked News24 pages coded | 42 (40 draw-sequence + 2 purposive) |
| Findings on free portions | 3 (Basson columns: ActionSA, ANC, ANC) |
| Findings on a post that quotes a locked column | 1 (du Toit, target shown by the free link card) |
| Coded clean from the free portion | 39 (incl. 1 guest column left clean for consistency with the Mavuso and Daily Maverick opinion pieces) |
| Held back as crime, private-person or child items | 8 (neutral heading, no stored visible text, in the withheld-headline register) |

News24 now has 8 free-text and 42 free-portion coded pages in this window. They are reported separately, never blended.

**Findings added (all News24).**

| Finding | Writer | Actor | Direction | Driver | Label |
|---|---|---|---|---|---|
| `F-N24-V2L-01` | Basson (column, free portion) | ActionSA | AGAINST | loaded_label | Not established |
| `F-N24-V2L-02` | Basson (column, free portion) | ANC | AGAINST | loaded_label | Not established |
| `F-N24-V2L-03` | Basson (column, free portion) | ANC | AGAINST | framing | Not established |
| `F-N24-V2X-PDT-06` | du Toit (X post quoting the locked Basson column) | ActionSA | AGAINST | loaded_label | Not established |

**Not coded.** Guest column on the DA and ANC (Shilowa, `A-N24-NRV2L-2026W49-1-5`): left clean as an attributed guest opinion, as the Mavuso and Daily Maverick guest pieces were. Omission is not coded from any free portion. Politics and business pieces whose visible portion is neutral attribution are clean. The free summary of a bail-opposition report in a murder case says the State, police and correctional services "failed to" keep an accused in custody. That is accountability reporting on institutions, in a crime item with named private people; it was left clean and is flagged for the owner (question 10).

**Scorecards.** News24 ANC rises from *n*=6 to 8 (provisional) and ActionSA from 2 to 4 (findings-only). No actor crosses a threshold. The RFC-CHG-MW-009 roll-up lines are regenerated, as its unit test requires.

**POPIA.** Eight locked pieces are crime, private-person, death or child items. Each has a neutral heading, `anonymised`, no stored visible text and a row in `tests/headline_withheld.sha256`. Under the owner rule of 10 Dec 2026 their full URLs stay in the data, and any page that shows them masks the link text (CHG-MW-030c, below). The matric pupil item is plain anonymised, not child-slug flagged.

**Stored visible text.** For the three coded columns the visible portion is stored so every quote can be checked. A visible caption that names a person on the private-names list is left out of the stored text and counted in `captions_withheld` (one column had two such captions). No quote relies on a withheld caption.

**Headline-free default.** The committed v2 sampling tables still blank the headline column; headlines live only on coded article rows under the headline-privacy tests.

**Hard limits kept.** No login, no bypass, no user-agent spoofing, no archive or cache copy, no CAPTCHA, TLS verification on. The fetcher used its normal polite user agent throughout.

**Tests.** `tests/test_free_portion.py` checks that every counted finding has `visible_scope`, that no exclusion row was removed, the free-portion rules above, the accounting of all 42 locked pages, the POPIA items, the site's free-portion notice, and the schema.


## History: CHG-MW-030b (superseded)

The privacy review of the revision 2 head failed it, and a rebuild (CHG-MW-030b) withheld 27, later 28, v2 URLs behind salted tokens, coarsened their dates to the ISO week and re-pinned the v2 hashes. The owner's privacy rule of 10 Dec 2026 replaces that approach, so this branch drops it and starts again from `origin/main`. The 030b history is not reused. These fixes from the rebuild are kept:
- **Caption.** A stored caption, a photographer credit whose surname is on the anonymised-surnames list, is left out and counted in `captions_withheld`.
- **Timestamps.** Seven X posts had a placeholder `fetched_at` of 12:00, later than the commits. Six now carry the time the API response was saved (`fetched_at_precision: second`). Du Toit's quote-post of the Basson column was read during revision 2 without a logged time, so it carries the upper bound 10:31 and `fetched_at_precision: approximate`. The same placeholder on 14 `created_at` values and the files' `updated_at_sast` is replaced by the commit time of the work.
- **Wording.** The steelman of `F-N24-V2X-PDT-05` called the post a reply; it is a quote-post.
- **Replacement frame.** The 33 replacement-sequence locked tries, their 30 clean controls and the 3 Basson findings (`F-N24-V2L-01`..`03`) are `sample_frame: replacement_after_locked`. They are kept out of the `neutral_random` counts, with their own frame note and roll-up weight 1.0; the selection effect is disclosed under owner question 2. Scorecard rows, roll-up lines and the scorecard table show free-text and free-portion counts separately (METHODOLOGY §5a.5). News24 ANC *n*=8 is 6 free text plus 2 free portion; ActionSA *n*=4 is 3 plus 1. In this window News24 has 0 `neutral_random` findings and 3 `replacement_after_locked` findings.
- **Attribution and target.** `F-N24-V2X-PDT-04` has `target_inferred: true`, with the quoted post's visible line as `target_context_quote`, matching `PDT-06`; its label and quote are unchanged. METHODOLOGY §5a.8 adds the rule: a headline or standfirst is the outlet's own words, unless the visible text says "writes <author>" or the headline carries a column byline. `F-N24-V2L-01`..`03` record `quote_attribution: writer` and the basis.
- **Cheap CI checks.** `tests/test_frozen_manifest.py` checks against `tests/frozen_manifest.json`, which is built by `scripts/build_frozen_manifest.py` and holds no URLs or quote text. It covers:
  - the v2 seed, window, k and rule text;
  - per finding, the quote and actor hashes, fact label, direction and driver;
  - fetch times on every public post and v2 fetch-status row;
  - an `out_of_window_note` on any v2 article dated outside the window;
  - that the visible-portion reader never reads scripts, JSON-LD or `articleBody`;
  - that no `seed/`, `data/fetched_articles/`, `drafts-local/`, `archive-walk/` or `*.local.*` path is tracked.

  One check is skipped: the seed directory's contents, which are never committed.

## CHG-MW-030c: owner privacy rule of 10 Dec 2026 (rule change and gate change)

**Rule (the owner's words, summarised in role terms).** It replaces the 5 Dec 2026 child-victim link rule and the URL-withholding approach. The owner answered "switch all three":
1. The deceased get no privacy protection, and dead adults may be named. A dead child victim is not named in our own text, and neither is the child's school. The item links the article with neutral "Outlet, date" text.
2. If a source article's URL breaks our privacy rules, we mask it on our side (the visible link text) but keep the link itself, the full URL.
3. POPIA and no-doxxing apply at the view level, meaning what our site shows in our own words. A source article is never left out just because the publication names people.

Also: places stay at town or police-station level, convicted people may be named, and accused people get initials or a description such as "a man, 34". Code and gate changes need an RFC and the owner's GO. METHODOLOGY §8 is updated to match.

**Data restored.** The 28 withheld v2 URLs are back in full, with their source URL, byline and real dates. That is 28 candidate rows, 3 draw rows, 3 fetch-status rows, 8 replacement-attempt rows and the 8 locked News24 article records. The 8 records keep their anonymous headings and are `anonymised`. The title column stays blank in every v2 sampling row, as pre-registered. The salted-token scheme, the ISO-week dates, the keyed `*_hmac_as_drawn` pins, `scripts/withhold_v2_urls.py` and its tests are dropped. The v2 register rows in `tests/headline_withheld.sha256` are plain sha256 rows again, like the v1 rows. The pins are plain hashes again: v2 `candidates_sha256` is `9915a6c53b55a0e8d9c0666b36ba2d29ca055374a41e9ab3c2118b78146096df` and `draw_sha256` is `987dbab4621bdc3d0f8792b64006334f90b283d27d4b502745a7dc65801c1f42`. These are the values registered before the draw, and the draw reproduces from them.

**Candidate and replacement tables leave the public repository (owner, 10 Dec 2026, option A).** The owner's words: "candidate tables leave the public repo and stay private or local, every finding and article page keeps its full source link with only our link text masked, re-pin stays at 132469fa, no history rewrite."
- `data/sampling/neutral_random_candidates_v1.csv`, `neutral_random_candidates_v2.csv`, `neutral_random_v1_replacement_attempts.csv` and `neutral_random_v2_replacement_attempts.csv` are no longer tracked. `.gitignore` keeps them out (`data/sampling/*candidates*`, `data/sampling/*replacement_attempts*`). They are kept locally and in a private backup.
- The drawn picks (`neutral_random_draw_v1.csv`, `neutral_random_draw_v2.csv`), the fetch-status tables and all findings stay public.
- **v1 pins.** `candidates_sha256` stays at `132469facd6fc6bf520300a1ff7d97c2286d43297bfec296a9b421edfe6d515f`, the token version of the v1 candidates table from CHG-MW-032. That exact table is kept locally, so the pin can still be checked. The full-URL table as collected is also kept locally, and its own hash is recorded as `candidates_full_urls_local_sha256` (`40af6688…`, the pre-CHG-MW-032 pin). `draw_sha256` is unchanged.
- **Tests.** Tests that read these tables skip with a stated reason where the local copies are absent, as in CI and on a fresh clone. Where the copies exist, the tests check the pins. A test fails if any candidate or replacement table is tracked.
- **History is not rewritten (accepted by the owner).** Earlier commits on `main` still contain the full-URL v1 candidates table and the v1 replacement attempts, and earlier branches hold v2 tables. This change does not remove them from history.

**View-level masking (code change, `scripts/build_site.py`).**
- Every source link is now an `<a>` to the full publisher URL. The attribution-only (unlinked) path, the one-item child-slug href allowlist (`tests/child_slug_href_allowlist.txt`) and the owner-accepted-risk check are removed; that item is now masked like any other.
- `link_text_is_masked(item)` is true for items that are `anonymised`, flagged `child_identifying_slug`, or flagged `link_text_masked`. Those links show `Outlet, D Mon YYYY` as visible text.
- A review of every unmasked rendered source link (424 distinct URLs) found one more slug and headline naming an unconvicted accused, a Daily Maverick v1 draw row about a US murder case. Its heading is now an anonymous summary (`anonymised`, register row added). Its old headline cell in the v1 phase-2 fetch-status table is blanked, the same way earlier anonymised items were. One GroundUp slug names a dead adult murder victim, which the rule allows, so it is left as is.
- 7 rendered pages now carry masked link text; everything else shows the URL.

**Gate change.**
- **Slug gate.** `tests/test_headline_privacy.py` no longer uses `tests/headline_slug_allowlist.txt`, which is removed. A withheld item's slug may sit in any URL cell in `data/` (`url`, `source_url`, `original_url`, `final_url`, a stored-text path, or any http(s) value) and in a source-link href. It fails in any other data cell, in any other tracked file, or in visible page text.
- **Names gate.** `scripts/view_privacy_scan.py` replaces the tracked-file names scan and the CHG-MW-032 attestation script on this branch. It scans our own text (every non-URL data cell, and every other tracked file with bare URLs removed) and the built site with href and src values removed. It uses the shared `scripts/name_match.py` and both local lists. There is no ceiling for the v1 candidate table any more, because that table is untracked and URL cells are not our text.
- **CI.** CI checks `tests/view_scan_attestation.json`. It fails, never skips, if any tracked file or path changed after the last local scan. That is a freshness check, not proof that the scan was honest.
- **Masking tests.** New tests check that:
  - every rendered masked item has `Outlet, date` text, its full href, and no slug in visible text;
  - the child-identifying item is masked, not unlinked;
  - `source_cell` always links.
- **Unchanged.** The staged-denylist check (private-names list) and the kit are unchanged.

**Relation to CHG-MW-032.** That change scrubs v1 slugs with salted tokens. Under this rule the v1 candidates table is private instead. Its token version is the one pinned at 132469fa, so its re-pin is kept, but its tracked-file attestation and scrub tooling are not carried here.

**CHG-MW-032 is dropped and will not be merged.** This change therefore owns the v1 pin: `candidates_sha256` stays at `132469facd6fc6bf520300a1ff7d97c2286d43297bfec296a9b421edfe6d515f`, verified against the local copy of that table. There is no reconciliation with 032's attestation or scrub tooling to do.

**CHG-MW-029b will be rebuilt on top of this change.** Its fixes to `tests/test_free_portion.py` (lines 41, 45 and 65) and COL-02's `visible_portion`/sha belong in that rebuild, not here. This change does not touch them.

## CHG-MW-030c: second-review fix (forward commit on `48f2dc1`)

**Finding 3: replacement picks tagged `neutral_random`.** Of the 8 free-text News24 v2 articles, 7 are replacement picks (depths 3, 5, 5, 10, 3, 4 and 10), and only `A-N24-NRV2-2026W47-1` is an original drawn pick. In each of those 7 slots the original drawn pick was locked and is also coded, from its free portion (`A-N24-NRV2L-…-0`, `neutral_random`). So News24 showed 15 `neutral_random` v2 article rows for 8 slots. The 7 free-text replacement picks and their 7 coded-clean controls are now `replacement_after_locked`.

| News24 v2 coded pages (48) | `neutral_random` | `replacement_after_locked` |
|---|---|---|
| Free text (8) | 1 (original drawn pick) | 7 (replacement picks) |
| Free portion, locked tries (40) | 7 (original drawn picks) | 33 (replacement-sequence tries) |
| **Total** | **8 (one per slot)** | **40** |

- **Findings: no change.** The 7 retagged articles are all coded clean. No finding row, quote, label or score changes. The 3 Basson findings stay `replacement_after_locked`.
- **Controls:** 7 coded-clean controls move from `neutral_random` to `replacement_after_locked`.
- **Other outlets:** one Citizen v2 slot (`A-CIT-NRV2-2026W50-1`, depth 1) is also a replacement pick, but its original drawn pick was the outlet's home page and is not coded. The replacement fills the slot under the v1 replacement rule, so it stays `neutral_random`. The v1 replacements (38 articles) also stay `neutral_random`.
- The slot of each coded v2 page is read from public files only: the v2 draw for original picks and the v2 fetch-status table for the slot of free-text picks; locked tries carry the slot in their id.

**Finding 8: semantic CI tests.** New `tests/test_semantic_ci.py`, which runs without local files and reads only tracked files:
- a v2 replacement pick re-tagged as `neutral_random` fails;
- a v2 draw row edited fails against the committed `draw_sha256` in `neutral_random_v2.json` (the public draw output's pin; the private tables are not used);
- `F-N24-V2X-PDT-04` with `target_inferred` reverted fails;
- `quote_attribution` removed from a Basson free-portion finding fails.

**Finding 11: `detect_paywalled`.** Before, a `free_portion` finding with no `access_limit` skipped every later check. Now only the article access label `free_portion` is not treated as a paywall reason (owner rule: free portion is in scope). The paywall-register and access-note checks still run. If such a finding is listed in `data/paywall_register.csv`, the build raises `BuildError` instead of silently including or excluding it. Tests cover the in-scope case, the register conflict (fails loudly) and a paywall access note. None of the 3 current free-portion findings is in the register, so the built site is unchanged.

**Finding 4: averaging the score over free text plus free portion.** §5a.5 says free-text and free-portion **counts** are "never blended". It does not say whether a publication×actor **score** may average both. The site shows one score per row today, so it does average both. It cannot be told from §5a.5 whether that is intended; it is owner question 11. No score behaviour is changed.

**Privacy review of `48f2dc1` (PASS_WITH_CONCERNS), folded into the same forward commit.**

- **Locator test (concern 2).** `is_locator()` in `scripts/view_privacy_scan.py` skipped any data cell that *started* with `http`, so a listed name after a leading URL was never scanned. It now uses `fullmatch`: only a cell that is wholly one URL or one `fetched_articles/` path is a locator. `test_locator_is_only_a_whole_url_or_path` builds a throwaway git tree with such cells in JSON and CSV and checks they are scanned, while URL-only cells are not. Mutation (old `startswith` restored): that test fails.
- **CI names check (concern 1).** Plainly: the CI names check is only a freshness fingerprint. The attestation is a plain hash over the tracked files. The reviewer added a listed name to `docs/STATUS.md`, recomputed the fingerprint by hand and wrote it into the attestation, and the CI view still passed. CI catches an honest forgotten re-scan, not a dishonest or careless one. The real names gate is the local run with both lists present. Moving the lists into a repository secret is a settings change and needs the owner; it is not done here.
- **Slug tests and URLs (concern 4).** `test_withheld_text_absent_from_data` skipped a whole cell that started with `http`, and the slug test treated such a cell as a locator; both failed when a locked item's full URL sat in the middle of a text cell, which rule 2 allows. Now both remove http(s) URLs from a cell and scan the rest. A URL cell or stored-text path that is wholly a locator is still allowed. Mutation (locked item's full URL in the middle of a finding note): both tests pass. Mutation (leading URL followed by the slug words in a note): both tests fail.
- **Public role of the person in the older commission row (concern, audit).** The older v1 row `A-DM-NRV1-2026W24-2` (Daily Maverick, 11 Jun 2026) names in its headline and slug a former senior police officer, a Major General who was deputy head of SAPS Crime Intelligence, in connection with the Madlanga Commission of Inquiry. Sources: the commission's own witness page, which lists that office, and the Wikipedia article on the officer. This is a public role, so our text is left as is. Two caveats for the owner: the officer has since been dismissed and is charged in court (not convicted), and the owner rule says accused people get initials in our text. The row is unchanged from `origin/main` and is outside this diff. Owner question 12 asks whether the rule on accused people applies to a former senior public official.
- **Restored candidate rows: 28 or 27 (concern 9).** Both counts are right against different 030b commits. The 030b rebuild (`42c87d4`) replaced 27 v2 candidate URLs (its commit message says "27 v2 URLs"). The 030b fix commit (`e819224`) then switched to `withheld-<16 hex>` tokens and withheld 28 candidate rows (its message says "28 rows withheld"). The local restored candidates table is identical to the pre-withholding table (`eba39ea`). Compared with `42c87d4` it differs in 27 rows; compared with `e819224` it differs in 28. The "28" in this RFC and STATUS counts against the final 030b state (`e819224`). The other restored counts (3 draw, 3 fetch-status, 8 replacement-attempt rows, 8 article records) are unchanged.
- **Kit.** The kit run recorded for this commit uses both local name lists, `--site-dir` and `--scan-tree` (file `CHG-MW-030c-kit-r2.txt`).

## Questions for the owner

1. Approve `neutral_random_v2` as registered and the News24 switch to Arc dated sitemaps, which list about 100 URLs per day.
2. **Decided (owner, 10 Dec 2026):** all 40 locked News24 pages count in the sample: the 8 original draw slots (7 of them locked) and the 33 other locked tries from the replacement sequence. **Selection effect (disclosed in the fix commit):** the replacement sequence is not a random draw. Within a stratum it walks the remainder in (date, URL) order, and News24 rows that carry only a URL date (time 00:00) sort first in their day. So 40 of the 48 News24 tries are date-only rows, 38 of the 48 fall on a Monday, and all 3 free-portion Basson findings (`F-N24-V2L-01`..`03`) come from those tries. The 33 extra tries and their findings are therefore tagged `replacement_after_locked` and kept out of the `neutral_random` scorecard counts; they still count, at roll-up weight 1.0, with their own frame note.
3. Keep the two Citizen pages dated 2022 and 2024 as drawn, or change the date rule in a later version?
4. Newsday DA crosses to provisional on this run. Publish as is?
5. Newsday's desk posts lean on DA voices on coalition stories. Is this a sourcing pattern worth a purposive check?
6. Add a v2 sample block to the site in a follow-up?
7. Re-open the 20 findings excluded under the 17 Nov rule? Their basis is a headline, standfirst or social card, which the new rule accepts, except one that rests on an archive copy and one that rests on an ombud ruling. They stay excluded until you name them.
8. **Superseded (CHG-MW-030c):** under the owner rule of 10 Dec 2026, full URLs are kept and only our link text is masked. The candidate and replacement tables are private.
9. News24 ANC is at *n*=8 (provisional; free text 6, free portion 2, and both free-portion findings are `replacement_after_locked`). Two more ANC findings would make it a scored figure. No finding was added to move a threshold. Is that acceptable to publish?
10. Should a free summary that says the State, police or prison service "failed" in a crime case be coded FOR/AGAINST those institutions, or stay accountability reporting? It was left clean here, with no private names stored.
11. **Open (CHG-MW-030c, second review):** under §5a.5, may a publication×actor score average free-text and free-portion findings together, or should scores be split by `visible_scope` as the counts are? The site shows one score per row today. §5a.5 does not settle it.
12. **Open (privacy review of `48f2dc1`):** the older v1 row `A-DM-NRV1-2026W24-2` names a former senior police officer (former deputy head of SAPS Crime Intelligence) who is now charged. He held a public role, but the rule says accused people get initials. Does that rule apply to former senior public officials? Left as is until you decide.

## Rollback

Delete the CHG-MW-030c branch. The CHG-MW-030b branch, the first branch and its draft PR are left for the owner to close or delete. If it is ever merged, revert the squash commit. The base for rollback is `02d996600689c5468b7a66ec184044b865f8d208`, or `a7374f8274b7893b52d99474974f4f850214cd90` as merged forward.
