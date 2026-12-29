# RFC-CHG-MW-039: Post-pilot decisions, coverage gate retirement, §5a.5 count separation and v7 collector expansion (DEV)

**Status:** DRAFT. Local branch `dev/chg-mw-039-post-pilot-decisions`, stacked on CHG-MW-038 head `ee17398475972ddb326fa7dc6c11cff559a65372` (merged with `--no-ff`). Nothing has been pushed, opened as a pull request, merged or deployed. This is a code, view, collector, data and docs change, so it needs the owner's GO on the exact head, passed through the project manager.
**Pre-change SHA (rollback base):** `ee17398475972ddb326fa7dc6c11cff559a65372` (CHG-MW-038; `origin/main` is `96c320b5a2a2ad8df28614e58068c4b81c3aed34`).
**Date:** 29 Dec 2026 (Africa/Johannesburg).
**Environment:** DEV only. `robots.txt` stays `Disallow: /`, every page keeps `noindex, nofollow`, and `manifest.json` keeps `indexable: false`.

---

## 1. Decisions implemented

Each decision below was made by the project manager on 29 Dec 2026 (07:16 SAST) following the owner's direction ("we are past pilot and there must be more sources") and his free-content rule. Every decision is recorded as **project-manager decision, 29 Dec 2026, subject to owner override**:

1. **Retire the phase-2 coverage gate** (*project-manager decision, 29 Dec 2026, subject to owner override*). Daily Maverick, GroundUp and The Citizen are now scored under the normal *n* thresholds in `docs/METHODOLOGY.md` §6.4 (*n* ≥ 10 full score, 5 ≤ *n* < 10 provisional, *n* < 5 findings only). The thresholds themselves are unchanged. Updated `docs/METHODOLOGY.md`, `scripts/build_site.py` (publication pages, writer pages, Publications home page, Coverage plan page) and tests.
2. **Split "Scored" into "Scored" and "Scored (provisional)"** (*project-manager decision, 29 Dec 2026, subject to owner override*). Outlets with at least one actor at *n* ≥ 10 carry status **Scored**; outlets with no actor at *n* ≥ 10 and at least one actor at 5 ≤ *n* < 10 carry **Scored (provisional)**; outlets with all actors below *n* = 5 carry **Findings-only below threshold**. Applied on both the Publications page and each outlet's publication page.
3. **Keep listing registered outlets without coded data** (*project-manager decision, 29 Dec 2026, subject to owner override*). Retained Table 3 (`outlets-not-coded`) on the Publications page.
4. **Collector expansion for `neutral_random_v7` onward — free and mixed outlets** (*project-manager decision, 29 Dec 2026, subject to owner override*). Added IOL, Mail & Guardian, EWN, Maroela Media, Sowetan, BizNews, Moneyweb and Politicsweb to `data/collectors.json` after fresh 29 Dec 2026 access checks (section 3). Maroela Media is Afrikaans; the coder must handle Afrikaans and quote the original Afrikaans verbatim alongside an English translation (recorded in `docs/METHODOLOGY.md` and `data/collectors.json`). No sample draw was run on this branch; the Monday v7 run will draw from the wider set.
5. **Mostly paywalled outlets as `free_portion`-only sources** (*project-manager decision, 29 Dec 2026, subject to owner override*). Added TimesLIVE, Sunday Times, Business Day, Netwerk24 and Rapport to `data/collectors.json` with `visible_scope: "free_portion"` after fresh 29 Dec 2026 access checks (section 3). Free-text and free-portion counts are reported in separate columns on the site per `docs/METHODOLOGY.md` §5a.5, and free-portion-only collector outlets are marked "Yes (free portion)" in Table 3.
6. **Add four outlets to `data/publications.csv`** (*project-manager decision, 29 Dec 2026, subject to owner override*). Registered The South African (Blue Sky Publications (Pty) Ltd, Established), Briefly News (Legit Media Group, formerly GMEM, Established), Daily Dispatch (Ubuntu Media Holdings, acquired from Arena Holdings 1 May 2026, Established), and Politicsweb (Independent, founded by James Myburgh, Established). Register total moves from 22 to 26 outlets. Politicsweb is also added to `data/collectors.json` under decision 4.
7. **Broadcaster transcript and clip rule (draft only, no code)** (*project-manager decision, 29 Dec 2026, subject to owner override*). Drafted `docs/BROADCASTER_TRANSCRIPT_RULE_DRAFT.md` for eNCA, SABC News and Newzroom Afrika, marked **DRAFT FOR OWNER APPROVAL**. Recorded SABC News's TLS certificate verification failure (first seen 3 Dec 2026, re-checked 29 Dec 2026 with verification on — still failing `CERTIFICATE_VERIFY_FAILED`) as a known issue in the draft rule, `data/source_register.json` and `data/collectors.json` `tls_watch`.

---

## 2. Outlet scored status after retiring the coverage gate

With the phase-2 coverage gate retired and the split between **Scored** and **Scored (provisional)** active, the 8 outlets with coded data stand as follows (all counts generated from data; free-text and free-portion kept separate):

| Outlet | Free-text coded | Free-portion coded | Coded clean | Findings (free text) | Findings (free portion) | Excluded (paywalled) | Status | Scored / provisional actors (*n*, score) |
|---|---|---|---|---|---|---|---|---|
| News24 | 84 | 52 | 129 | 46 | 3 | 20 | **Scored** | AfriForum *n*=10 full (−1.15); ANC *n*=8 provisional (−1.06, 6 ft / 2 fp); Solidarity *n*=5 provisional (−1.10) |
| Newsday | 92 | 0 | 69 | 36 | 0 | 0 | **Scored** | ANC *n*=10 full (−1.15); AfriForum *n*=5 provisional (+0.70); DA *n*=5 provisional (+0.05) |
| Daily Investor | 96 | 0 | 80 | 20 | 0 | 0 | **Scored (provisional)** | ANC *n*=5 provisional (−1.35); Ramaphosa *n*=5 provisional (0.00) |
| Daily Maverick | 78 | 0 | 76 | 4 | 0 | 0 | **Findings-only below threshold** | None (Trump / US government *n*=2; Ernst Roets *n*=1; Lex Libertas *n*=1) |
| The Citizen | 80 | 0 | 78 | 2 | 0 | 0 | **Findings-only below threshold** | None (ANC *n*=1; Jacob Zuma *n*=1) |
| GroundUp | 74 | 0 | 74 | 0 | 0 | 0 | **Findings-only below threshold** | None (0 findings) |
| IOL | 1 | 0 | 0 | 1 | 0 | 0 | **Findings-only below threshold** | None (SAPS *n*=1) |
| EWN | 1 | 0 | 0 | 1 | 0 | 0 | **Findings-only below threshold** | None (SAPS *n*=1) |
| **Total** | **506** | **52** | **506** | **110** | **3** | **20** | | |

Retiring the gate publishes no new numeric scores today because Daily Maverick, The Citizen and GroundUp are all below *n* = 5 on every named actor; their publication pages now show normal scorecards under the standard *n* thresholds instead of a phase-2 hold notice.

---

## 3. Fresh live access checks (29 Dec 2026)

Every check below was run on **29 Dec 2026** using standard TLS verification ON (`ssl.create_default_context()`) and the project collector User-Agent (`MediaWatch-SA-collector/0.1`). No User-Agent spoofing, login, paywall bypass, archive workaround or weakened TLS was used.

| Outlet | Group | TLS | `robots.txt` | Public RSS / Sitemap verified 29 Dec 2026 | Access / scope | Result |
|---|---|---|---|---|---|---|
| IOL | Decision 4 | OK | 200 (allows articles) | RSS `https://iol.co.za/rss/` (200, 30 items); sitemap `https://iol.co.za/sitemap/iol/news/` (200, 200 URLs) | Free (`full_text`) | **Added** |
| Mail & Guardian | Decision 4 | OK | 200 (allows articles) | RSS `https://mg.co.za/rss/` (200, 50 items); sitemap index `https://mg.co.za/sitemap.xml` (200, 27 child sitemaps) | Free observed (`full_text`; per-item free check) | **Added** |
| EWN | Decision 4 | OK | 200 (allows articles) | Flat sitemap `https://www.ewn.co.za/sitemap.xml` (200, 60 latest URLs; needs daily collection) | Free (`full_text`) | **Added** |
| Maroela Media | Decision 4 | OK | 200 (allows articles; `ai-train=no` — register analyses only, no training) | RSS `https://maroelamedia.co.za/feed/` (200, 20 items); news sitemap `https://maroelamedia.co.za/news-sitemap.xml` (200, 47 URLs) | Free (`full_text`, Afrikaans: quote verbatim + translation) | **Added** |
| Sowetan | Decision 4 | OK | 200 (allows `User-Agent: *`) | RSS `https://www.sowetan.co.za/arc/outboundfeeds/rss/?outputType=xml` (200, 36 items); news sitemap index (200, 2 sitemaps) | Mixed (`full_text` + `free_portion`) | **Added** |
| BizNews | Decision 4 | OK | 200 (allows `User-agent: *`) | News sitemap `https://www.biznews.com/news_sitemap.xml` (200, valid urlset; `/feed` and `/stories.rss` returned 0 items today) | Mixed (`full_text` + `free_portion`) | **Added** |
| Moneyweb | Decision 4 | OK | 200 (allows `User-agent: *`) | RSS `https://www.moneyweb.co.za/feed/` (200, 10 items); dailynews sitemap index (200, 2 sitemaps) | Mixed / metered (`full_text` + `free_portion`) | **Added** |
| Politicsweb | Decision 4 & 6 | OK | 200 (allows `User-agent: *`; `ai-train=no` note — no training) | RSS `https://www.politicsweb.co.za/rss.xml` (200, 50 items); `sitemap.xml` 404 | Mixed, opinion outlet | **Added** |
| TimesLIVE | Decision 5 | OK | 200 (allows `User-Agent: *`) | RSS `https://www.timeslive.co.za/arc/outboundfeeds/rss/?outputType=xml` (200, 83 items); news sitemap index (200, 2 sitemaps) | Mostly paywalled (`free_portion` only) | **Added** |
| Sunday Times | Decision 5 | OK | 200 on `www.sundaytimes.timeslive.co.za` (allows `User-Agent: *`) | RSS `https://www.sundaytimes.timeslive.co.za/arc/outboundfeeds/rss/?outputType=xml` (200, 8 items); news sitemap index (200, 2 sitemaps) | Mostly paywalled (`free_portion` only) | **Added** |
| Business Day | Decision 5 | OK | 200 on `www.businessday.co.za` (allows `User-Agent: *`) | RSS `https://www.businessday.co.za/arc/outboundfeeds/rss/?outputType=xml` (200, 50 items); news sitemap index (200, 2 sitemaps) | Mostly paywalled (`free_portion` only) | **Added** |
| Netwerk24 | Decision 5 | OK on `www.netwerk24.com`; `feeds.24.com` RSS fails TLS `UNEXPECTED_EOF` | 200 (`Allow: /`) | Dated sitemap `https://www.netwerk24.com/netwerk24/sitemapindex/0/{year}/{month}/{day}` (200, 35–143 URLs/day for 20–29 Dec 2026) | Mostly paywalled (`free_portion` only, Afrikaans); `feeds.24.com` logged in `tls_watch` | **Added** |
| Rapport | Decision 5 | OK on `www.netwerk24.com`; `feeds.24.com` RSS fails TLS `UNEXPECTED_EOF` | 200 (`Allow: /`) | Dated sitemap on `www.netwerk24.com` (200, Sunday items also surface under `/nuusflitse/`); `feeds.24.com` logged in `tls_watch` | Mostly paywalled (`free_portion` only, Afrikaans) | **Added** |
| SABC News | Decision 7 | **FAILED** (`CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate`) | Failed TLS | All endpoints (`/`, `/robots.txt`, `/sabcnews/feed/`, `/sitemap.xml`) failed TLS verification | Blocked (TLS known issue) | **Skipped** (logged in `tls_watch` and draft rule) |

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
7. **Coverage plan page pilot wording:** `/coverage/index.html` (and the `llms.txt` intro line) now reflect the post-pilot weekly cadence, the retired coverage gate, the 19-outlet v7 collector (including free-portion-only and Afrikaans outlets), and the broadcaster transcript draft rule + SABC News TLS known issue.

---

## 5. Files changed

- `scripts/build_site.py`: retire phase-2 coverage gate on home, publication and writer pages; split `Scored` vs `Scored (provisional)`; separate free-text and free-portion counts (§5a.5); consistent paywall/Wayback exclusion and URL deduplication; dynamic sample ordering and coded-by-count selection; updated table note, coverage plan page, `llms.txt` intro, and `manifest.json` counts/window.
- `data/publications.csv`: add The South African, Briefly News, Daily Dispatch and Politicsweb (26 outlets total).
- `data/collectors.json`: add 8 free/mixed outlets and 5 `free_portion` outlets (19 outlets total), plus SABC News and `feeds.24.com` (Netwerk24/Rapport) to `tls_watch`.
- `data/source_register.json`: sync `in_publications_csv` and `in_collectors_json`, and record the 29 Dec 2026 SABC News TLS re-check.
- `docs/METHODOLOGY.md`: record coverage gate retirement, outlet status split, Afrikaans coding rule, and link to broadcaster draft rule (thresholds unchanged).
- `docs/BROADCASTER_TRANSCRIPT_RULE_DRAFT.md` (new): draft transcript and clip rule for eNCA, SABC News and Newzroom Afrika, marked DRAFT FOR OWNER APPROVAL, with SABC News TLS known issue.
- `tests/test_publications_view.py`, `tests/test_site.py`, `tests/test_collectors.py`: updated and expanded tests covering all CHG-MW-039 behaviours.
- `tests/view_scan_attestation.json`: refreshed after local view privacy scan (0 hits).
- `changes/RFC-CHG-MW-039.md`: this record.
- `docs/STATUS.md`: one row.

---

## 6. Rollback

Rollback is git. Revert the change commit(s) on `dev/chg-mw-039-post-pilot-decisions`, or after merge revert the squash commit on `main` with a forward commit. The stacked base is `ee17398475972ddb326fa7dc6c11cff559a65372` (CHG-MW-038), and `origin/main` is `96c320b5a2a2ad8df28614e58068c4b81c3aed34`. No data migration is involved.

---

## Result

Pending independent review.
