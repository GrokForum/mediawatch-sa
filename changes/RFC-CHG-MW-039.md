# RFC-CHG-MW-039: Post-pilot recommendations, coverage gate retirement, §5a.5 count separation and v7 collector expansion (DEV)

**Status:** DRAFT. Local branch `dev/chg-mw-039-post-pilot-decisions`, stacked on CHG-MW-038 head `ee17398475972ddb326fa7dc6c11cff559a65372` (merged with `--no-ff`). Nothing has been pushed, opened as a pull request, merged or deployed. This is a code, view, collector, data and docs change, so it needs the owner's GO on the exact head, passed through the project manager.
**Pre-change SHA (rollback base):** `ee17398475972ddb326fa7dc6c11cff559a65372` (CHG-MW-038). CHG-MW-038 was later squash-merged to `main` as `origin/main` `70d1e6b6d68a86dff8502d8c4e4970c7161a9965`, and that commit was merged into this branch with `--no-ff` (no rebase).
**Date:** 29 Dec 2026 (Africa/Johannesburg).
**Environment:** DEV only. `robots.txt` stays `Disallow: /`, every page keeps `noindex, nofollow`, and `manifest.json` keeps `indexable: false`.

---

## 1. Recommendations controlled by approval flags

Each item below was proposed by the project manager on 29 Dec 2026 (07:16 SAST) following the owner's direction ("we are past pilot and there must be more sources") and his free-content rule. They are implemented on this DEV branch for review only. The seven items are project-manager recommendations pending the owner's explicit GO, passed through the project manager. They are not decisions, and none of them is approved yet.

**Approval required.** Recommendations 1 and 2 are **METHOD changes**: retiring the phase-2 coverage gate, and splitting outlet status into **Scored**, **Scored (provisional)** and **Findings-only below threshold**. Each takes effect only when the owner gives an explicit GO that names that method change. The other project-manager recommendations also take effect only with the owner's explicit GO naming them: recommendation 3 (keeping registered outlets with no coded data listed), recommendation 4 together with recommendation 5 (the 13 collector outlets: IOL, Mail & Guardian, EWN, Maroela Media, Sowetan, BizNews, Moneyweb, Politicsweb, TimesLIVE, Sunday Times, Business Day, Netwerk24 and Rapport), recommendation 5 (free-portion sampling of the mostly paywalled outlets), recommendation 6 (the 4 new register entries: The South African, Briefly News, Daily Dispatch and Politicsweb) and recommendation 7 (the broadcaster transcript and clip draft). Until that GO is recorded, the coverage gate and the earlier status labels remain the approved method, and no v7 draw from the wider collector set may run.

1. **Retire the phase-2 coverage gate** (*project-manager recommendation, 29 Dec 2026; METHOD change, takes effect only with the owner's explicit GO naming it*). Daily Maverick, GroundUp and The Citizen are now scored under the normal *n* thresholds in `docs/METHODOLOGY.md` §6.4 (*n* ≥ 10 full score, 5 ≤ *n* < 10 provisional, *n* < 5 findings only). The thresholds themselves are unchanged. Updated `docs/METHODOLOGY.md`, `scripts/build_site.py` (publication pages, writer pages, Publications home page, Coverage plan page) and tests.
2. **Split "Scored" into "Scored" and "Scored (provisional)"** (*project-manager recommendation, 29 Dec 2026; METHOD change, takes effect only with the owner's explicit GO naming it*). Outlets with at least one actor at *n* ≥ 10 carry status **Scored**; outlets with no actor at *n* ≥ 10 and at least one actor at 5 ≤ *n* < 10 carry **Scored (provisional)**; outlets with all actors below *n* = 5 carry **Findings-only below threshold**. Applied on both the Publications page and each outlet's publication page.
3. **Keep listing registered outlets without coded data** (*project-manager recommendation, 29 Dec 2026; takes effect only with the owner's explicit GO naming it*). Retained Table 3 (`outlets-not-coded`) on the Publications page.
4. **Collector expansion for `neutral_random_v7` onward — free and mixed outlets** (*project-manager recommendation, 29 Dec 2026; takes effect only with the owner's explicit GO naming it*). Added IOL, Mail & Guardian, EWN, Maroela Media, Sowetan, BizNews, Moneyweb and Politicsweb to `data/collectors.json` after fresh 29 Dec 2026 access checks (section 3). Maroela Media is Afrikaans; the coder must handle Afrikaans and quote the original Afrikaans verbatim alongside an English translation (recorded in `docs/METHODOLOGY.md` and `data/collectors.json`). No sample draw was run on this branch. A v7 draw from the wider set may run only after the owner's explicit GO naming the collector expansion.
5. **Mostly paywalled outlets as `free_portion`-only sources** (*project-manager recommendation, 29 Dec 2026; takes effect only with the owner's explicit GO naming it*). Added TimesLIVE, Sunday Times, Business Day, Netwerk24 and Rapport to `data/collectors.json` with `visible_scope: "free_portion"` after fresh 29 Dec 2026 access checks (section 3). Free-text and free-portion counts are reported in separate columns on the site per `docs/METHODOLOGY.md` §5a.5, and free-portion-only collector outlets are marked "Yes (free portion)" in Table 3.
6. **Add four outlets to `data/publications.csv`** (*project-manager recommendation, 29 Dec 2026; takes effect only with the owner's explicit GO naming it*). Registered The South African (Blue Sky Publications (Pty) Ltd, Established), Briefly News (Legit Media Group, formerly GMEM, Established), Daily Dispatch (Ubuntu Media Holdings, acquired from Arena Holdings 1 May 2026, Established), and Politicsweb (Independent, founded by James Myburgh, Established). Register total moves from 22 to 26 outlets. Politicsweb is also added to `data/collectors.json` under recommendation 4.
7. **Broadcaster transcript and clip rule (draft only, no code)** (*project-manager recommendation, 29 Dec 2026; takes effect only with the owner's explicit GO naming it*). Drafted `docs/BROADCASTER_TRANSCRIPT_RULE_DRAFT.md` for eNCA, SABC News and Newzroom Afrika, marked **DRAFT FOR OWNER APPROVAL**. Recorded SABC News's TLS certificate verification failure (first seen 3 Dec 2026, re-checked 29 Dec 2026 with verification on — still failing `CERTIFICATE_VERIFY_FAILED`) as a known issue in the draft rule, `data/source_register.json` and `data/collectors.json` `tls_watch`.

### Approval flags

`data/method_flags.json` holds five separate boolean flags. All five are **false** in this commit, so the site, collector and draws keep the behaviour on `main` for these items. Each flag may be flipped to `true` only after the owner's explicit GO naming that item, passed through the project manager. A missing flag file or a missing flag is treated as `false`; an unknown flag or a non-boolean value stops the run.

| Flag | Default (`false`) | When `true` |
|---|---|---|
| `coverage_gate_retired` | Daily Maverick, GroundUp and The Citizen, and writers of their findings, show findings but no scores | Those outlets and writers use the normal *n* thresholds |
| `status_split` | An outlet with a provisional or full score is labelled **Scored** | Provisional-only outlets are labelled **Scored (provisional)** |
| `new_register_entries_active` | The South African, Briefly News, Daily Dispatch and Politicsweb stay in `data/publications.csv` but are hidden from public pages | The four entries appear on public pages |
| `collector_expansion_active` | The eight new free and mixed collector outlets stay in `data/collectors.json` but are not collected, drawn or fetched | Those eight outlets are active |
| `free_portion_sampling_active` | TimesLIVE, Sunday Times, Business Day, Netwerk24 and Rapport stay in `data/collectors.json` but are not collected, drawn or fetched | Those five outlets are active, sampled on the free portion only |

`scripts/collect.py`, `scripts/sample_neutral_random.py` and `scripts/fetch_draw.py` all enforce the collector flags. With both collector flags false, only the six original collector outlets are active. The fetcher's free-portion-only storage guard applies to free-portion outlets regardless of the flags. The two collector flags are independent: each enables only the outlets named in its row. Listing registered outlets with no coded data (recommendation 3) was already the behaviour on `main`, and the broadcaster rule (recommendation 7) remains a docs-only draft. Coverage and method pages, the status key and the publication and writer banners render the text that matches the flags.

---

## 2. Outlet scored status if the coverage gate is retired

The table below shows the result **only if** `coverage_gate_retired` and `status_split` are both set to `true` after the owner's explicit GO. With the default flags, the counts are the same, but Daily Maverick, The Citizen and GroundUp show **Scores held by the coverage gate**, and Daily Investor shows **Scored** under the earlier single label. Under the proposed settings, the 8 outlets with coded data stand as follows (all counts generated from data; free-text and free-portion kept separate):

| Outlet | Free-text coded | Free-portion coded | Coded clean (free text) | Coded clean (free portion) | Findings (free text) | Findings (free portion) | Excluded (paywalled) | Status | Scored / provisional actors (*n*, score) |
|---|---|---|---|---|---|---|---|---|---|
| News24 | 84 | 52 | 80 | 49 | 46 | 3 | 20 | **Scored** | AfriForum *n*=10 full (−1.15); ANC *n*=8 provisional (−1.06, 6 ft / 2 fp); Solidarity *n*=5 provisional (−1.10) |
| Newsday | 92 | 0 | 69 | 0 | 36 | 0 | 0 | **Scored** | ANC *n*=10 full (−1.15); AfriForum *n*=5 provisional (+0.70); DA *n*=5 provisional (+0.05) |
| Daily Investor | 96 | 0 | 80 | 0 | 20 | 0 | 0 | **Scored (provisional)** | ANC *n*=5 provisional (−1.35); Ramaphosa *n*=5 provisional (0.00) |
| Daily Maverick | 78 | 0 | 76 | 0 | 4 | 0 | 0 | **Findings-only below threshold** | None (Trump / US government *n*=2; Ernst Roets *n*=1; Lex Libertas *n*=1) |
| The Citizen | 80 | 0 | 78 | 0 | 2 | 0 | 0 | **Findings-only below threshold** | None (ANC *n*=1; Jacob Zuma *n*=1) |
| GroundUp | 74 | 0 | 74 | 0 | 0 | 0 | 0 | **Findings-only below threshold** | None (0 findings) |
| IOL | 1 | 0 | 0 | 0 | 1 | 0 | 0 | **Findings-only below threshold** | None (SAPS *n*=1) |
| EWN | 1 | 0 | 0 | 0 | 1 | 0 | 0 | **Findings-only below threshold** | None (SAPS *n*=1) |
| **Total** | **506** | **52** | **457** | **49** | **110** | **3** | **20** |  |  |

On current data, retiring the gate would publish no new numeric scores because Daily Maverick, The Citizen and GroundUp are all below *n* = 5 on every named actor. An outlet or writer reaching *n* = 5 would get a provisional score if the gate were retired; while `coverage_gate_retired` is false, that score stays withheld, as on `main`.

---

## 3. Fresh live access checks (29 Dec 2026)

Every check below was run on **29 Dec 2026** using standard TLS verification ON (`ssl.create_default_context()`) and the project collector User-Agent (`MediaWatch-SA-collector/0.1`). No User-Agent spoofing, login, paywall bypass, archive workaround or weakened TLS was used.

| Outlet | Group | TLS | `robots.txt` | Public RSS / Sitemap verified 29 Dec 2026 | Access / scope | Result |
|---|---|---|---|---|---|---|
| IOL | Recommendation 4 | OK | 200 (allows articles) | RSS `https://iol.co.za/rss/` (200, 30 items); sitemap `https://iol.co.za/sitemap/iol/news/` (200, 200 URLs) | Free (`full_text`) | **Added** |
| Mail & Guardian | Recommendation 4 | OK | 200 (allows articles) | RSS `https://mg.co.za/rss/` (200, 50 items); sitemap index `https://mg.co.za/sitemap.xml` (200, 27 child sitemaps) | Free observed (`full_text`; per-item free check) | **Added** |
| EWN | Recommendation 4 | OK | 200 (allows articles) | Flat sitemap `https://www.ewn.co.za/sitemap.xml` (200, 60 latest URLs; needs daily collection) | Free (`full_text`) | **Added** |
| Maroela Media | Recommendation 4 | OK | 200 (allows articles; `ai-train=no` — register analyses only, no training) | RSS `https://maroelamedia.co.za/feed/` (200, 20 items); news sitemap `https://maroelamedia.co.za/news-sitemap.xml` (200, 47 URLs) | Free (`full_text`, Afrikaans: quote verbatim + translation) | **Added** |
| Sowetan | Recommendation 4 | OK | 200 (allows `User-Agent: *`) | RSS `https://www.sowetan.co.za/arc/outboundfeeds/rss/?outputType=xml` (200, 36 items); news sitemap index (200, 2 sitemaps) | Mixed (`full_text` + `free_portion`) | **Added** |
| BizNews | Recommendation 4 | OK | 200 (allows `User-agent: *`) | News sitemap `https://www.biznews.com/news_sitemap.xml` (200, valid urlset; `/feed` and `/stories.rss` returned 0 items today) | Mixed (`full_text` + `free_portion`) | **Added** |
| Moneyweb | Recommendation 4 | OK | 200 (allows `User-agent: *`) | RSS `https://www.moneyweb.co.za/feed/` (200, 10 items); dailynews sitemap index (200, 2 sitemaps) | Mixed / metered (`full_text` + `free_portion`) | **Added** |
| Politicsweb | Recommendation 4 & 6 | OK | 200 (allows `User-agent: *`; `ai-train=no` note — no training) | RSS `https://www.politicsweb.co.za/rss.xml` (200, 50 items); `sitemap.xml` 404 | Mixed, opinion outlet | **Added** |
| TimesLIVE | Recommendation 5 | OK | 200 (allows `User-Agent: *`) | RSS `https://www.timeslive.co.za/arc/outboundfeeds/rss/?outputType=xml` (200, 83 items); news sitemap index (200, 2 sitemaps) | Mostly paywalled (`free_portion` only) | **Added** |
| Sunday Times | Recommendation 5 | OK | 200 on `www.sundaytimes.timeslive.co.za` (allows `User-Agent: *`) | RSS `https://www.sundaytimes.timeslive.co.za/arc/outboundfeeds/rss/?outputType=xml` (200, 8 items); news sitemap index (200, 2 sitemaps) | Mostly paywalled (`free_portion` only) | **Added** |
| Business Day | Recommendation 5 | OK | 200 on `www.businessday.co.za` (allows `User-Agent: *`) | RSS `https://www.businessday.co.za/arc/outboundfeeds/rss/?outputType=xml` (200, 50 items); news sitemap index (200, 2 sitemaps) | Mostly paywalled (`free_portion` only) | **Added** |
| Netwerk24 | Recommendation 5 | OK on `www.netwerk24.com`; `feeds.24.com` RSS fails TLS `UNEXPECTED_EOF` | 200 (`Allow: /`) | Dated sitemap `https://www.netwerk24.com/netwerk24/sitemapindex/0/{year}/{month}/{day}` (200, 35–143 URLs/day for 20–29 Dec 2026) | Mostly paywalled (`free_portion` only, Afrikaans); `feeds.24.com` logged in `tls_watch` | **Added** |
| Rapport | Recommendation 5 | OK on `www.netwerk24.com`; `feeds.24.com` RSS fails TLS `UNEXPECTED_EOF` | 200 (`Allow: /`) | Dated sitemap on `www.netwerk24.com` (200, Sunday items also surface under `/nuusflitse/`); `feeds.24.com` logged in `tls_watch` | Mostly paywalled (`free_portion` only, Afrikaans) | **Added** |
| SABC News | Recommendation 7 | **FAILED** (`CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate`) | Failed TLS | All endpoints (`/`, `/robots.txt`, `/sabcnews/feed/`, `/sitemap.xml`) failed TLS verification | Blocked (TLS known issue) | **Skipped** (logged in `tls_watch` and draft rule) |

Collector total moves from 6 to **19 outlets**.

---

## 4. Items carried over from CHG-MW-038 review

The following review items from CHG-MW-038 are resolved on this branch:

1. **Paywall teaser-only and Wayback shell News24 rows counted as coded/clean:** `article_is_excluded_paywalled()` in `scripts/build_site.py` now excludes all pre-10-December paywalled, teaser-only (including the 6 `paywall:` rows in `data/paywall_register.csv`) and Wayback/archive rows (including the `partial_wayback_og` "Wayback paywall shell" rows) that have no shown finding. Only live free full-text rows and live 10 Dec `visible_scope="free_portion"` rows count as coded. This removes 20 pre-10-Dec paywalled/Wayback rows from News24's coded count (on top of the 8 `paywalled_meta_only` rows already excluded in CHG-MW-038).
2. **Table-note wording (`scripts/build_site.py`):** The note beneath Table 1 (`outlets-coded`) now states explicitly that free-text and free-portion counts stay in separate columns, that one article can carry several findings, that every counted coded article is either coded clean or has one or more shown findings (with public-post findings counted under findings shown, not coded articles), and that "Excluded (paywalled)" counts **findings** (not articles) excluded under the pre-10-December paywall rule.
3. **Duplicate News24 URL:** `A-N24-NEUT-2026-10-22-WP` and `A-N24-FAV-2026-10-22-BOLDRESET` in `data/news24_pilot_findings.json` share the same canonical URL (`https://www.news24.com/politics/this-cant-continue-ramaphosa-punts-new-govt-paper-as-bold-reset-for-failing-councils-20261022-1045`; both are clean controls with 0 findings). `outlet_sample_counts()` now deduplicates coded articles by canonical URL within an outlet (skipping a duplicate URL with no shown findings) while keeping both historical article IDs intact in the JSON file.
4. **Fixed `SAMPLE_ORDER` and coded-by-file-existence:** `scripts/build_site.py` now derives `samples_present` dynamically from the data keys using `sample_sort_key()` so `neutral_random_v7` and later draws appear automatically in numeric order. Outlets enter `coded_ids` by actual coded count (`outlet_has_coded_data()`), not by whether a findings file exists in `FINDINGS_FILES`.
5. **Separating free-text and free-portion counts per METHODOLOGY §5a.5:** Table 1 (`outlets-coded`), Table 2 (`outlets-by-sample`) and individual publication pages now report free-text coded articles and free-portion coded articles separately, and free-text findings and free-portion findings separately, never as one blended number (News24: 84 free-text coded, 52 free-portion coded; 46 free-text findings, 3 free-portion findings).
6. **Manifest `publications` count and `data_window`:** `manifest.json` now computes `data_window.end` dynamically from `data_date` (`2026-12-28`, `1 May–28 Dec 2026`), sets `counts.publications` to `len(coded_ids)` (8), adds `counts.registered_publications` (26) and `counts.collector_outlets` (19), and sets `counts.phase2_publications` to 0.
7. **Coverage plan page pilot wording:** `/coverage/index.html` (and the `llms.txt` intro line) now reflect the post-pilot weekly cadence, the current state of each approval flag (including whether the coverage gate is still in force), the 19-outlet v7 collector (including free-portion-only and Afrikaans outlets), and the broadcaster transcript draft rule + SABC News TLS known issue.

---

## 5. Files changed

- `data/method_flags.json` and `scripts/method_flags.py` (new): five approval flags, all false by default.
- `scripts/collect.py` and `scripts/sample_neutral_random.py`: collect and draw only outlets whose flags are active.
- `tests/test_method_flags.py` (new): both settings of every flag, and main-equivalent withholding of scores with all flags false.
- `scripts/build_site.py`: coverage gate and `Scored` vs `Scored (provisional)` status controlled by approval flags; separate free-text and free-portion counts (§5a.5); consistent paywall/Wayback exclusion and URL deduplication; dynamic sample ordering and coded-by-count selection; updated table note, coverage plan page, `llms.txt` intro, and `manifest.json` counts/window.
- `data/publications.csv`: add The South African, Briefly News, Daily Dispatch and Politicsweb (26 outlets total).
- `data/collectors.json`: add 8 free/mixed outlets and 5 `free_portion` outlets (19 outlets total), plus SABC News and `feeds.24.com` (Netwerk24/Rapport) to `tls_watch`.
- `data/source_register.json`: sync `in_publications_csv` and `in_collectors_json`, and record the 29 Dec 2026 SABC News TLS re-check.
- `docs/METHODOLOGY.md`: record coverage gate retirement, outlet status split, Afrikaans coding rule, and link to broadcaster draft rule (thresholds unchanged).
- `docs/BROADCASTER_TRANSCRIPT_RULE_DRAFT.md` (new): draft transcript and clip rule for eNCA, SABC News and Newzroom Afrika, marked DRAFT FOR OWNER APPROVAL, with SABC News TLS known issue.
- `tests/test_publications_view.py`, `tests/test_site.py`, `tests/test_collectors.py`: updated and expanded tests covering all CHG-MW-039 behaviours.
- `scripts/fetch_draw.py`: enforce outlet `visible_scope` from `data/collectors.json` (privacy review follow-up).
- `docs/LATER.md`: coverage-gate wording updated.
- `tests/fixtures/free_portion_outlet_full_articlebody.html` (new): fixture with a full JSON-LD `articleBody`.
- `tests/view_scan_attestation.json`: refreshed after local view privacy scan (0 hits).
- `changes/RFC-CHG-MW-039.md`: this record.
- `docs/STATUS.md`: one row.

---

## 6. Rollback

Rollback is git. Revert the change commit(s) on `dev/chg-mw-039-post-pilot-decisions`, or after merge revert the squash commit on `main` with a forward commit. The stacked base is `ee17398475972ddb326fa7dc6c11cff559a65372` (CHG-MW-038), and `origin/main` is now `70d1e6b6d68a86dff8502d8c4e4970c7161a9965` (the squash merge of CHG-MW-038). No data migration is involved.

---

## 7. Privacy review follow-up (head `9f496906`)

The privacy review of `9f496906` returned FAIL. The fixes below are forward commits on this branch.

1. **Approval wording (must-fix).** Provenance: the seven items are project-manager recommendations pending the owner's explicit GO (via the project manager), not decisions. Section 1 now records that retiring the phase-2 coverage gate and the Scored / Scored (provisional) / Findings-only below threshold split are METHOD changes that take effect only with the owner's explicit GO naming them. The same requirement is recorded for the other project-manager recommendations: keeping registered outlets without coded data listed, the 13 collector outlets, free-portion sampling, the 4 new register entries and the broadcaster draft. The earlier "subject to owner override" wording is removed from this RFC, `docs/STATUS.md`, `docs/METHODOLOGY.md`, `docs/BROADCASTER_TRANSCRIPT_RULE_DRAFT.md`, `data/publications.csv` and a code comment in `scripts/build_site.py`.
2. **Fetcher enforces `visible_scope: "free_portion"`.** `scripts/fetch_draw.py` reads each outlet's `visible_scope` from `data/collectors.json`. For an outlet configured `free_portion`, the full extracted body and any JSON-LD `articleBody` are discarded and the served HTML is not stored. When the page is paywalled, the kept text is the headline, standfirst, captions and visible teaser paragraphs; when no paywall marker is detected, the article-body paragraphs may be the full article, so only the headline, standfirst and captions are kept. The row is marked `visible_scope=free_portion` (a new status column). A page with no readable free portion is recorded as paywalled with nothing stored. Tests use a fixture page that carries a full JSON-LD `articleBody` and visible full-body paragraphs.
3. **Tests independent of the attestation.** Status tests assert the literal labels per outlet and that the constants equal those literals, so swapping "Scored" and "Scored (provisional)" fails. New tests give a former phase-2 outlet five findings for one actor and check for a provisional score and the "Scored (provisional)" status, and give a writer whose findings come from a former phase-2 outlet five findings and check for a provisional person score. An `algorithm_id` that is not `neutral_random_vN` is now shown under its own name in the breakdown, even when the row also carries a `vN_draw` flag, and a test checks that.
4. **Deduplication and archive access.** Coded articles are grouped by `norm_url()` (trimmed, trailing slash removed, lower case), and each URL counts once even when several rows for it carry findings. A free-portion row whose access is a Wayback, archive or cache copy is not counted as coded unless it has a shown finding. If duplicate rows belong to different samples, the article is counted in the sample chosen by the rule in section 8.3.
5. **"Coded clean" split.** The Publications tables and each publication page now report "Coded clean (free text)" and "Coded clean (free portion)" separately (METHODOLOGY §5a.5). News24: 80 free-text coded clean and 49 free-portion coded clean (129 in total).
6. **Leftovers.** `docs/LATER.md` now describes the coverage gate as a historical CHG-MW-010 position and notes the proposed retirement and its approval condition. The Politicsweb register note no longer says "pending RFC-CHG-MW-011". The fixed `DATA_WINDOW` end date (29 Dec 2026) is removed; the manifest window end is the data date derived from the rendered findings (28 Dec 2026), and the build stops if no dated finding exists.

7. **Reviewer B concerns.** The retired-gate tests now check the threshold rule by *n* instead of pinning today's findings-only status. A synthetic test builds a former phase-2 outlet at *n* = 10 and checks that the full score and the "Scored" status render (the *n* = 5 provisional case is covered above). Collector outlets with no draw or fetch-status row yet show "Registered, not yet collected" instead of "Collected, not yet coded"; the status is derived from the committed draw and fetch-status tables, and becomes "Collected, not yet coded" once a draw row for the outlet exists.

---

## 8. Privacy review follow-up (head `edf8d9cb`)

The privacy review of `edf8d9cb` returned PASS_WITH_CONCERNS.

1. **End-to-end fetcher tests.** The unmarked fixture now uses `article class="b-article-body"`, which `visible_portion()` reads, and includes a full JSON-LD `articleBody`. The two tests that previously inspected source text now run `fetch_draw.main()` against a temporary draw and check the files written to disk.
2. **Marked locked pages.** `fetch_draw` now passes the access originally detected by `is_free_access()` to `enforce_outlet_scope()`. For the five free-portion outlets, a marked locked page keeps the headline, standfirst, captions and visible teaser paragraphs, as section 7.2 allows. An unmarked page still stores only the headline, standfirst and captions. A test covers both cases for all five outlets.
3. **Duplicate URLs across samples.** When two or more counted rows of one outlet share a normalised URL, the article is counted once. Earlier coding (before the locked draws) is chosen first. Otherwise the sample with the earliest draw date wins; the draw date is `registered_at_sast` in `data/sampling/*.json`. If the dates are equal, the alphabetically first sample name (plain string order) wins. Samples without a recorded draw date come after dated samples and are ordered by sample name. Skipped-duplicate counts are recorded under the same chosen sample. Each finding stays in the sample of the article row on which it was coded. A test reverses the input order and checks each case.

---

## 9. Critic review follow-up (head `edf8d9cb`)

The critic review blocked `edf8d9cb` because the code applied pending changes unconditionally while the documents said they awaited the owner's GO. The changes are now controlled by the flags in `data/method_flags.json` (section 1). The default build withholds scores for the three phase-2 outlets and their writers, uses the earlier status labels, hides the four new register entries, and collects and draws only the original six outlets. The table in section 2 now splits coded-clean counts into free text and free portion.

---

## Result

Pending independent review.
