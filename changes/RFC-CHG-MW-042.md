# RFC-CHG-MW-042: Owner decisions on publisher robots and terms

**Status:** DEV. Branch dev/chg-mw-042-outlet-terms-decisions; for review; publish needs a GO on the exact head.
**Base:** Stacked on CHG-MW-041, branch dev/chg-mw-041-ci-test-names-fixture, at 3be0d9629abd7ff751cc895a524487b5dc84d5fe. CHG-MW-041 is the test fix that lets CI run without the local private-names list.
**Pre-change SHA (rollback base):** 3be0d9629abd7ff751cc895a524487b5dc84d5fe.
**Date:** 29 Dec 2026 (Africa/Johannesburg).
**Environment:** DEV only. robots.txt stays Disallow: /, every page keeps noindex, nofollow, and the site keeps its DRAFT banner and indexable: false.

## 1. Final owner decisions

The owner made these final decisions on **29 Dec 2026 at 10:24 SAST**, as relayed by the project manager:

- "News24 D: resume collection as before and accept the risk"
- "Six AI-blocking outlets: keep automated collection paused"

The owner's final decision followed the privacy reviewer's independent legal research (29 Dec 2026). That review was research, not legal advice, and recommended no option.

At 10:02 SAST the same day, the owner had said: "News24: pause automated collection; manual reading only" and "Others: continue all on the non-commercial, short-quote basis". The first implementation in commit 6647d09 followed those earlier words. **The 10:24 decisions supersede that earlier pause and its "manual reading only" wording.** TimesLIVE, Sunday Times, Business Day, Sowetan and IOL, which were among the outlets continuing under the earlier decision, are now paused.

## 2. Change

### News24 resumes

News24 is active for automated collection as before CHG-MW-042. Its terms_checked record in data/collectors.json retains the URLs https://www.news24.com/about/terms-of-use/, https://www.media24.com/terms-and-conditions/ and https://www.24.com/terms-and-conditions/. The 24.com User Rules bar using robots, spiders or any other automated or manual device to monitor or copy content. News24's robots.txt blocks named AI agents; a previously saved copy includes:

    User-agent: chatgpt-user
    Disallow: /

The owner decision is recorded as "resume collection as before and accept the risk" (2026-12-29). The publisher's terms status remains "forbidden". scripts/method_flags.py makes one exception, for News24 only, when that exact owner decision is recorded. This does not record permission from the publisher.

### Six outlets paused

TimesLIVE, Sunday Times, Business Day, Sowetan, IOL and The Citizen are inactive for collection, draws and fetching. Each has collector_enabled false and a terms_checked record with the robots.txt finding and the owner decision "keep automated collection paused" (2026-12-29). Either setting alone keeps the outlet inactive.

| Outlet | robots.txt | Example of a disallowing rule (checked 29 Dec 2026) |
|---|---|---|
| IOL | https://iol.co.za/robots.txt | "User-agent: ChatGPT-User" / "Disallow: /" |
| TimesLIVE | https://www.timeslive.co.za/robots.txt | "User-agent: Grok" / "Disallow: /" |
| Sunday Times | https://www.sundaytimes.timeslive.co.za/robots.txt | "User-agent: Grok" / "Disallow: /" |
| Business Day | https://www.businessday.co.za/robots.txt | "User-agent: Grok" / "Disallow: /" |
| Sowetan | https://www.sowetan.co.za/robots.txt | "User-agent: Grok" / "Disallow: /" |
| The Citizen | https://www.citizen.co.za/robots.txt | "User-agent: PerplexityBot", "User-agent: ClaudeBot" and others share "Disallow: /" |

The Citizen also publishes a text and data mining reservation at https://www.citizen.co.za/.well-known/tdmrep.json: `{"tdm-reservation":1}`.

### Active outlets

Nine of the 19 configured collector outlets are active: Daily Maverick, GroundUp, Mail & Guardian, Politicsweb, Daily Investor, Newsday, EWN, Maroela Media and News24. Each records the basis "non-commercial, short excerpts for criticism only". EWN findings quote the minimum needed.

Ten are inactive: the six paused outlets above, plus BizNews, Moneyweb, Netwerk24 and Rapport, which remain inactive under CHG-MW-040.

### Site

The Publications table, the relevant publication pages and the coverage page show "Not automatically collected (publisher robots/terms)". Coded outlets keep their scoring status, with this note beside it. The News24 page and coverage page no longer carry the superseded pause wording. The coverage page states that the free-portion sampling setting remains on but currently covers no active outlet. No method flag is changed.

No runtime robots.txt check is added; commit 6647d09 did not add one.

## 3. Files

- data/collectors.json
- scripts/method_flags.py
- scripts/build_site.py
- docs/METHODOLOGY.md
- docs/STATUS.md
- changes/RFC-CHG-MW-042.md
- tests/test_outlet_terms_042.py: tests for the final decisions; sampler draws use tests/fixtures/synthetic_private_names.txt.
- tests/test_collectors.py: the temporary test copy used to test free-portion storage still enables disabled outlets, only in that copy.
- tests/test_method_flag_flip.py, tests/test_method_flags.py, tests/test_publications_view.py, tests/test_review_fixes_040.py, tests/test_site.py: updated expected collector sets and statuses.
- tests/view_scan_attestation.json: refreshed in a separate final commit.

## 4. What stays

All coded data, findings, scores, scoring thresholds, method flags, the 26-outlet publication register and historical draws are unchanged. The broadcaster rule remains a draft. This change does not run a collection or draw.

## 5. Verification

Offline comparison with the build before CHG-MW-042: 569 pages in both; all 85 score rows, including all 12 numeric scores, are identical. Only the home, coverage, method, IOL and The Citizen pages change, apart from the manifest and build stamps. The News24 page is unchanged apart from the build stamp. Run the full test suite both with and without the local privacy files, rebuild the site to check noindex, DRAFT, footer and robots.txt, and run the secret scan and review checks against origin/main. Refresh the view privacy attestation in the last commit.

## 6. Rollback

Make a forward commit on dev/chg-mw-042-outlet-terms-decisions, or on a new branch from main after merge. Any change to which outlets are collected requires a new owner decision. No data migration is involved.

## 7. Known issues

- **Missing collector entry does not fail closed (deferred to a later change).** If an outlet's entry is missing from data/collectors.json, or the whole file is missing, the sampler still treats an original outlet such as The Citizen as active, because original outlets are active by default. Expansion and free-portion outlets without an entry still follow their method flags. If the whole file is missing, the sampler falls back to an empty configuration and can draw those outlets too. The collector and fetcher fail without the file before making requests. This change does not alter collector logic.
- Direct library calls to Collector.collect_outlet or Collector.fetch_bytes do not repeat the entry-point check; the collector and fetcher command-line entry points apply it.
- A missing terms record does not by itself disable an outlet.
- Older change records and data/source_register.json describe earlier probes in which robots.txt was read, or state a procedure of reading it first. The current collector, sampler and fetcher do not read robots.txt at runtime; these historical records are left as written.

## 8. Review wording fixes (29 Dec 2026)

- The coverage page no longer says that each access is checked against robots.txt. It now says that collection follows the per-outlet terms and robots review recorded in the collector configuration and that there is no automatic robots.txt check at fetch time. The methodology says the same, and a test checks the whole built site.
- The method page and methodology describe this draft, not-for-profit research site and its licences consistently with COMMERCIAL.md.
- The coverage page marks The Citizen and IOL as historical entries whose coded data is kept but which are no longer automatically collected. It also notes that Netwerk24 and Rapport are not automatically collected.
- Collector logic is unchanged in this round.
