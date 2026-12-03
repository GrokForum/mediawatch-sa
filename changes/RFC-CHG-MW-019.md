# RFC-CHG-MW-019 — Data-source expansion and complete source register (DEV)

**Status:** Draft for review on a development branch. It adds a register, a test and docs only. It adds no collector code, no data fetch into the repo and no site change. Nothing is pushed, opened as a pull request, merged or deployed by this change. `robots.txt` stays `Disallow: /` and noindex stays on every page. A merge to `main` is a GitHub Pages deploy and needs a named owner GO on the exact head.
**Environment:** DEV — branch `dev/chg-mw-019-source-expansion` created from `origin/main` `08e618f8371ea250bc93f5a4984a83f25dd742b1` on 3 Dec 2026, Africa/Johannesburg.
**Pre-change SHA (rollback base):** `08e618f8371ea250bc93f5a4984a83f25dd742b1`
**Date:** 3 Dec 2026 (Africa/Johannesburg)
**Repo:** https://github.com/GrokForum/mediawatch-sa (PUBLIC). This RFC does not change GitHub Pages settings, DNS or indexing. Contact: privacy@grokforum.site.

---

## Environment plan

| Env | What it is | Points at production? |
|-----|------------|------------------------|
| DEV | This branch. The register, its test and this record can be inspected and tested offline. The unit test never fetches the network. | No. |
| TEST | Pull-request checks and two plain PASSes on the same head, when a pull request exists. | No. |
| PROD | GitHub Pages, deploying from `main` through `.github/workflows/pages.yml`. This change alters no page. | Only after a named owner GO for merge on the exact head. |

---

## Goal

Owner instruction (3 Dec 2026): new data sources, all of them, "must be a complete record". This RFC records one machine-readable register of every free public South African media source MediaWatch SA covers or plans to cover, with the live access status seen today, and a staged plan to deepen free-content ingestion.

Three groups, 17 sources:

1. **Politicsweb** — align with its OPINION label (RFC-CHG-MW-011).
2. **Nine grandfathered outlets** (owner-named under R4, RFC-CHG-MW-016): City Press, Rapport, Maroela Media, Moneyweb, GroundUp, BizNews, Daily Investor, EWN, Newsday.
3. **Seven outlets to map for free public feeds:** SABC News, IOL, Daily Maverick, Mail & Guardian, TimesLIVE, The Citizen, Sowetan.

## Scope

- `data/source_register.json` (new), the complete register.
- `tests/test_source_register.py` (new), structure and policy checks.
- This RFC, and one `docs/STATUS.md` row.

## Non-goals

- No paywall bypass, no login, no subscription, no user-agent spoofing, no archive or cache service used to read a locked item. Verification is never disabled. Paywalled, member-only, metered and locked items, and teasers, are never scored (standing owner rule, 17 Nov 2026).
- No collector code, no `collectors.json` or `publications.csv` edit, no fetched article text in the repo. Those belong to a later, separately reviewed implementation change.
- No change to `robots.txt` (`Disallow: /`), to the noindex robots meta, to the draft banner or to indexing.
- No new scores. The coverage gate of RFC-CHG-MW-010 still applies to every outlet that has not had a named owner review.
- No push, no pull request and no deploy from this change.

## Bias model (unchanged) and the deferred decision

The **actor-level FOR/AGAINST meter is the primary and only active scoring model.** Every finding keeps its exact quote, source link, date and time, byline, steelman for and against, and one of the owner's five fact labels: `Proven`, `Established`, `Alleged`, `Disputed`, `Not established`. `docs/METHODOLOGY.md` applies unchanged to every source in the register. Ingestion widens the pool of free articles that can be drawn for coding. It does not score anything.

**Open owner decision D1 — optional separate left/right meter: deferred, OFF by default, not implemented.** The standing rule against left/right labels stays until an explicit owner GO says otherwise. This change adds no lean field to the register, no lean display and no lean input. The existing draft method and draft data (`docs/LEFT_RIGHT_METHOD.md`, `data/lean_scores_draft.json`) are untouched and unpublished. The register test fails if a per-source key turns a lean meter on.

## Method for the live checks (3 Dec 2026, about 06:26 to 06:35 SAST)

Quick, one request per URL, HTTPS with verification on, short timeouts, the project's own collector User-Agent (`MediaWatch-SA-collector/0.1`, no spoofing). For each outlet: home page, `robots.txt`, any feed or sitemap named in `robots.txt` or linked from the home page, and the feed URLs already on record. Where a standard feed path was tried and failed, it is recorded as failed, not as a feed. A paywall signal was read from up to three feed items per outlet: the `isAccessibleForFree` value in the page's structured data and locked or metered markers. That is a sample, not a census, and every ingest still runs the per-item check below. Anything not seen is labelled `Not established`; a host that failed verification is labelled `Blocked`.

## Politicsweb alignment

| Source | Verified free feed or sitemap | Access status | Method | Stage |
|--------|-------------------------------|---------------|--------|-------|
| Politicsweb | `https://www.politicsweb.co.za/rss.xml` (rss, 200, 50 entries) | `mixed_item_check` | rss | 1 |

- **Label.** `outlet_type` is `opinion`; the public page label is **OPINION**. RFC-CHG-MW-011 proposed the `outlet_type` column (`news`, `opinion`, `mixed`). The register already carries the field; the column is added to `publications.csv` in the implementation change. The label is reader context and does not change scoring.
- **Content categories.** Own editorial, columns and analysis are scored as the outlet. Republished party statements, speeches and primary documents are the issuer's own words and are attributed to the issuer. Republished commentary from another masthead is attributed to that source. Teasers are never coded.
- **Bias scores in context.** Each Politicsweb actor-level FOR/AGAINST score is shown next to the OPINION label and a link to the same named actor's entry in the companion politician-profile register, so political-opinion bias sits beside the public record on that person. Links, not copied CVs. No blended outlet number, and no score is shown for an actor with too few findings under the minimum-*n* rule in `docs/METHODOLOGY.md`.
- **Limits.** Members-only columns and the free-read meter mean only free items are ingested. The feed host named inside the RSS file failed verification in RFC-CHG-MW-011; the collector uses the `www` feed URL only.

## The nine grandfathered outlets

| Outlet | Verified free feed or sitemap | Access status | Method | Stage |
|--------|-------------------------------|---------------|--------|-------|
| City Press | `https://www.news24.com/sitemap` (sitemap_index, 200)<br>`https://feeds.24.com/articles/news24/topstories/rss` (**Blocked (TLS)**) | `closed` | none | 0 |
| Rapport | `https://www.netwerk24.com/sitemap` (sitemap_index, 200, 0 entries)<br>`https://www.netwerk24.com/netwerk24/sitemapindex/0/2026/12` (dated_sitemap, 200, 475 entries)<br>`https://feeds.24.com/articles/rapport/tuisblad/rss` (**Blocked (TLS)**) | `mostly_paywalled` | dated_sitemap | 3 |
| Maroela Media | `https://maroelamedia.co.za/feed/` (rss, 200, 20 entries)<br>`https://maroelamedia.co.za/news-sitemap.xml` (news_sitemap, 200, 94 entries)<br>`https://maroelamedia.co.za/sitemap.xml` (sitemap_index, 200, 196 entries) | `free_observed` | rss | 1 |
| Moneyweb | `https://www.moneyweb.co.za/feed/` (rss, 200, 10 entries)<br>`https://www.moneyweb.co.za/sitemaps/sitemaps_post.xml` (sitemap_index, 200)<br>`https://www.moneyweb.co.za/sitemaps/sitemaps_mny_dailynews_index.xml` (sitemap_index, 200) | `mixed_item_check` | rss | 2 |
| GroundUp | `https://www.groundup.org.za/sitenews/rss/` (rss, 200, 15 entries)<br>`https://groundup.org.za/sitemap.xml` (sitemap, 200, 20303 entries) | `free_observed` | rss | 1 |
| BizNews | `https://www.biznews.com/feed` (rss, 200, 0 entries)<br>`https://www.biznews.com/stories.rss` (rss, 200, 1 entries)<br>`https://www.biznews.com/news_sitemap.xml` (news_sitemap, 200, 23 entries)<br>`https://www.biznews.com/sitemap.xml` (sitemap_index, 200, 4355 entries) | `mixed_item_check` | news_sitemap | 2 |
| Daily Investor | `https://dailyinvestor.com/feed/` (rss, 200, 10 entries)<br>`https://dailyinvestor.com/wp-sitemap.xml` (sitemap_index, 200, 20 entries) | `free_observed` | rss | 1 |
| EWN | `https://www.ewn.co.za/sitemap.xml` (sitemap, 200, 60 entries)<br>RSS: Not established — no RSS link on the home page; /rss and /RSS returned 404 on 3 Dec 2026 | `free_observed` | sitemap | 1 |
| Newsday | `https://newsday.co.za/feed/` (rss, 200, 10 entries)<br>`https://newsday.co.za/wp-sitemap.xml` (sitemap_index, 200, 10 entries) | `free_observed` | rss | 1 |

Check dates are all 3 Dec 2026. The register holds the item counts, robots notes and evidence per outlet.

**Ingest rules for all nine (and every source in the register):**

- **Paths.** Use only the URLs marked verified in the register. Feeds first where a feed returns items; otherwise the news sitemap or dated sitemap. No guessed paths.
- **Cadence.** One run a day, inside the existing nightly window, one request per feed or sitemap, a delay of at least 2 seconds between requests to the same host, and conditional requests where the host supports them. EWN lists only its latest 60 items, so a skipped day loses items; the run is logged so a gap is visible.
- **Per-item free check before any article body is stored or coded.** Skip and log (url, rule, time) when any of these shows: `isAccessibleForFree` false in structured data; a member-only, subscriber-only, metered or locked marker; a teaser body or a subscribe prompt in place of text; a republished party statement or primary document (attributed to the issuer instead); a sponsored or advertorial item. A skipped item is counted in the denominator of free items seen and is never scored. A headline, standfirst or description never stands in for a body.
- **Errors.** A TLS or HTTP error is logged to `data/collector_errors.csv` and the run continues; verification is never disabled.
- **Robots.** Read `robots.txt` before any article fetch. The `User-agent: *` block allows articles on every reachable source here. Eight sources also list named AI-crawler agents with `Disallow: /` (City Press, Rapport, Maroela Media, Moneyweb, EWN, IOL, TimesLIVE, Sowetan); the collector's agent is not among them, and MediaWatch reads for analysis and does not train models. Maroela Media also publishes a content-signal line (`ai-train=no`). See open decision D2.

**Known limits (from the checks):**

- **City Press.** Closed title (last edition 10 May 2026). The home URL redirects to News24, the shared Media24 feed host failed TLS verification, and City Press cannot be isolated inside the shared sitemap (`Not established`). No live ingest; stage 0.
- **Rapport.** The two Media24 feed URLs failed TLS verification. The shared Netwerk24 sitemap root returned an empty body; the dated month sitemap works, but only 1 of 475 listed URLs was under the Rapport path. Six of six sampled Netwerk24 and Rapport items were locked. Expect near-zero free yield (`mostly_paywalled`).
- **Moneyweb.** Three of three sampled feed items were flagged non-free with metered markers. Low yield; free items only.
- **BizNews.** The two RSS URLs return 0 and 1 items; the news sitemap (23 URLs) is the working source. Premium markers are present; free versus premium per item beyond the sample is `Not established`.
- **EWN.** No RSS (`/rss` and `/RSS` returned 404); the flat sitemap is the source.
- **Maroela Media.** Free in 3 of 3 samples; Afrikaans, so coding needs an Afrikaans-capable coder. Ownership and editor-in-chief remain `Not established`.
- **GroundUp, Daily Investor, Newsday.** Working feeds and no paywall marker in the samples. GroundUp is already a phase-2 collector under the coverage gate; Daily Investor and Newsday are active pilots. Daily Investor industry-news items can be sponsored and are skipped.

## The seven outlets mapped for free public feeds

| Outlet | Verified free feed or sitemap | Access status | Method | Stage |
|--------|-------------------------------|---------------|--------|-------|
| SABC News | RSS: Not established — the host cannot be fetched with TLS verification on | `blocked` | none | 4 |
| IOL | `https://iol.co.za/rss/` (rss, 200, 30 entries)<br>`https://iol.co.za/sitemap/` (sitemap_index, 200, 13 entries)<br>`https://iol.co.za/sitemap/iol/news/` (sitemap, 200, 200 entries) | `free_observed` | rss | 2 |
| Daily Maverick | `https://www.dailymaverick.co.za/dmrss/` (rss, 200, 50 entries)<br>`https://www.dailymaverick.co.za/sitemap_index.xml` (sitemap_index, 200, 76 entries) | `mixed_item_check` | rss | 1 |
| Mail & Guardian | `https://mg.co.za/rss/` (rss, 200, 50 entries)<br>`https://mg.co.za/atom/` (atom, 200, 50 entries)<br>`https://mg.co.za/sitemap.xml` (sitemap_index, 200, 26 entries) | `free_observed` | rss | 2 |
| TimesLIVE | `https://www.timeslive.co.za/arc/outboundfeeds/rss/?outputType=xml` (rss, 200, 100 entries)<br>`https://www.timeslive.co.za/arc/outboundfeeds/google-news-feed/` (news_feed, 200, 100 entries)<br>`https://www.timeslive.co.za/arc/outboundfeeds/sitemap-news-index/` (news_sitemap_index, 200) | `mostly_paywalled` | rss | 3 |
| The Citizen | `https://www.citizen.co.za/feed/` (rss, 200, 75 entries)<br>`https://www.citizen.co.za/sitemap_index.xml` (sitemap_index, 200, 789 entries) | `free_observed` | rss | 1 |
| Sowetan | `https://www.sowetan.co.za/arc/outboundfeeds/rss/?outputType=xml` (rss, 200, 100 entries)<br>`https://www.sowetan.co.za/arc/outboundfeeds/google-news-feed/` (news_feed, 200, 100 entries)<br>`https://www.sowetan.co.za/arc/outboundfeeds/sitemap-news-index/` (news_sitemap_index, 200) | `mixed_item_check` | rss | 3 |

- **SABC News — `Blocked (TLS)`.** On 3 Dec 2026 neither `www.sabcnews.com` nor `sabcnews.com` could be fetched with verification on: the chain did not verify (unable to get local issuer certificate; the server sent only its own certificate). No feed, sitemap or robots file could be read, so each is `Not established`. Verification was not disabled and no workaround was used. The source stays on hold at stage 4 and is re-probed at each register review. Open decision D3.
- **IOL.** Feed and sitemaps verified; no paywall marker in 3 samples. The `www` host in `publications.csv` redirects to `iol.co.za`.
- **Daily Maverick and The Citizen.** Already phase-2 collectors from RFC-CHG-MW-010, with scores behind the coverage gate. Their verified feeds are re-recorded here. Daily Maverick has a membership product; its per-item status needs the page check.
- **Mail & Guardian.** RSS and Atom verified, 50 items each; no paywall marker in 3 samples.
- **TimesLIVE.** The Arc outbound RSS feed (100 items) and a news feed work, but 3 of 3 sampled items were flagged non-free. Expect low free yield.
- **Sowetan.** Same Arc feeds (100 items); 1 of 3 sampled items flagged non-free. `publications.csv` still lists the `sowetanlive.co.za` host, which redirects to `www.sowetan.co.za`.

**Staged rollout** (each stage ends with an offline fixture test, one live dry run with the error log read, and an owner GO before the next):

| Stage | Sources | Why this order |
|-------|---------|----------------|
| 0 | City Press | Closed; no ingest. |
| 1 | Politicsweb, Maroela Media, GroundUp, Daily Investor, EWN, Newsday, Daily Maverick, The Citizen | Working free feeds or sitemaps and no paywall marker in the samples, or already collected. |
| 2 | IOL, Mail & Guardian, Moneyweb, BizNews | Feeds work; more per-item skips expected or a thin feed. |
| 3 | TimesLIVE, Sowetan, Rapport | Feeds or sitemaps work but samples were mostly locked; low yield. |
| 4 | SABC News | Blocked (TLS). Held until the publisher serves a verifiable chain. |

Ingestion does not publish anything. Coding still follows the locked random-draw rule, and scores for any outlet stay gated until the owner's named review decision.

## Open owner decisions

| ID | Decision | Default until the owner decides |
|----|----------|---------------------------------|
| D1 | Optional separate left/right meter | **OFF; not implemented; the standing rule against left/right labels holds.** |
| D2 | Treat the named AI-crawler `Disallow: /` entries and the Maroela Media content-signal line as binding on analysis-only reading? | The collector follows the `User-agent: *` block only, as today. Say so if a stricter reading is wanted. |
| D3 | SABC News: wait for a fixed chain, or ask the publisher to fix it? | Wait; no contact with the publisher. |
| D4 | Approve the stage order above and the 2-second host delay. | Not started; the implementation change waits for an owner GO. |

## What stays

- Site logic, builders, `collectors.json`, `publications.csv` and all findings data are unchanged. Site tests are unchanged.
- `robots.txt` (`User-agent: *` / `Disallow: /`), the `noindex, nofollow` robots meta and the draft banner are unchanged.
- RFC-CHG-MW-010 (coverage gate), RFC-CHG-MW-011 (Politicsweb label) and RFC-CHG-MW-016 (R4) are unchanged.

## Risk

Low. The register is documentation with a structure test. The live statuses are a snapshot of one day and one User-Agent: feeds change, and a sampled item is not a census. The register records the probe date for that reason.

## Verification checklist

- [ ] `uv run -q --no-project --with-requirements requirements.txt python -m pytest -q` passes, including `tests/test_source_register.py`.
- [ ] The register has 17 unique ids: 1 opinion alignment, the 9 named outlets, the 7 named outlets.
- [ ] Every URL in the register is HTTPS, on the outlet's own domain, with a probe date and a status; a failed or blocked source has no ingest method.
- [ ] Policy flags show no bypass, login, spoofing or lean meter, and verification on.
- [ ] No denylist term, no agent name, no box path and no personal address in any committed file or commit message; the only contact address is the privacy one.
- [ ] `robots.txt` and the noindex meta are unchanged.
- [ ] `review_kit.py` is clean, or findings are explained.

## Tests

`uv run -q --no-project --with-requirements requirements.txt python -m pytest -q`. The result is recorded in the change-log row and in the review kit output for this head.

## Rollback

Before merge: drop the branch `dev/chg-mw-019-source-expansion`, or revert its commits. After merge: revert the merge (or squash) commit on `main`. Either restores the tree at rollback base `08e618f8371ea250bc93f5a4984a83f25dd742b1`. Forward-only: no rebase, amend or force. Never on `main`.

## Sign-off

By someone other than the author: Reviewer A and the critic reviewer both give a plain PASS on the same head. An owner GO naming the exact head is required before any push or merge, and a merge GO is also a deploy GO. This RFC does not itself authorise a push, merge or deploy.
