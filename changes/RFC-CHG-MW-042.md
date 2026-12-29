# RFC-CHG-MW-042: Owner decisions on publisher terms

**Status:** DEV. Branch dev/chg-mw-042-outlet-terms-decisions; for review; publish needs a GO on the exact head.
**Base:** Stacked on CHG-MW-041, branch dev/chg-mw-041-ci-test-names-fixture, at 3be0d9629abd7ff751cc895a524487b5dc84d5fe. CHG-MW-041 is the unmerged test fix that lets CI run without the local private-names list.
**Pre-change SHA (rollback base):** 3be0d9629abd7ff751cc895a524487b5dc84d5fe.
**Date:** 29 Dec 2026 (Africa/Johannesburg).
**Environment:** DEV only. robots.txt stays Disallow: /, every page keeps noindex, nofollow, and the site keeps its DRAFT banner and indexable: false.

## 1. Owner decisions

The owner decided the following on **29 Dec 2026 at 10:02 SAST**, as relayed by the project manager:

- "News24: pause automated collection; manual reading only". Existing coded News24 data and findings are kept. New News24 articles are added only by manual reading. No permission request is made to Media24.
- "Others: continue all on the non-commercial, short-quote basis". Mail & Guardian, Politicsweb, IOL, TimesLIVE, Sunday Times, Business Day, Sowetan and EWN stay active, and findings use only short excerpts for criticism.

## 2. Change

- **News24.** In data/collectors.json, News24 has collector_enabled false and a terms_checked record dated 2026-12-29 with automated_collection "forbidden" and owner decision "paused; manual reading only". The record cites https://www.news24.com/about/terms-of-use/, https://www.media24.com/terms-and-conditions/ and https://www.24.com/terms-and-conditions/. The 24.com User Rules bar using "robots, spiders, or any other device, be it automated or manual, to monitor or copy any Content".
- **Enforcement.** The existing outlet_active check in scripts/method_flags.py already treats any outlet as inactive when collector_enabled is false or its terms forbid automated collection, including the original six outlets. The collector, sampler and fetcher use this check, and the collector also skips News24's TLS watch. No change to that mechanism is needed. Switching the method flags off does not re-enable News24.
- **Continuing outlets.** Each of the eight continuing outlets records "continue: non-commercial, short excerpts for criticism only (owner decision 29 Dec 2026)".
- **Site.** The Publications table on the home page and the News24 page say that News24 is no longer automatically collected and that new articles are added by manual reading. Its scoring status remains Scored. The coverage page lists News24, BizNews, Moneyweb, Netwerk24 and Rapport as outlets not automatically collected, with the reason "publisher terms". The method page carries the publisher-terms summary.

The collector remains configured for 19 outlets: 14 are active (previously 15) and 5 are inactive. BizNews, Moneyweb, Netwerk24 and Rapport remain inactive as recorded in CHG-MW-040. The publication register still lists 26 outlets, and News24 remains registered.

## 3. Files

- data/collectors.json
- scripts/build_site.py
- docs/METHODOLOGY.md: new "Publisher terms" section and updated collector count.
- docs/STATUS.md
- changes/RFC-CHG-MW-042.md
- tests/test_outlet_terms_042.py: new tests, using tests/fixtures/synthetic_private_names.txt for sampler draws.
- tests/test_collectors.py, tests/test_method_flag_flip.py, tests/test_method_flags.py, tests/test_review_fixes_040.py, tests/test_site.py: existing tests updated for the pause; tests that used News24 as the active control now use Newsday.
- tests/view_scan_attestation.json: refreshed in a separate final commit.

## 4. What stays

All coded data, findings, scores, scoring thresholds, method flags and historical draws are unchanged. BizNews, Moneyweb, Netwerk24 and Rapport stay inactive. The broadcaster rule remains a draft. This change does not run a collection or draw.

## 5. Verification

Offline comparison of the builds before and after this change: 569 pages in both; all 85 score rows are identical. Only the home, coverage, method and News24 pages change, apart from the manifest and build stamps. Run the full test suite both with and without the local privacy files, rebuild the site to check noindex, DRAFT, footer and robots.txt, and run the secret scan and review checks against origin/main. Refresh the view privacy attestation in the last commit.

## 6. Rollback

Make a forward commit reverting this change on dev/chg-mw-042-outlet-terms-decisions, or on a new branch from main after merge. Resuming automated News24 collection requires a new owner decision. No data migration is involved.

## 7. Seen, not touched

- If data/collectors.json is missing, the sampler falls back to an empty configuration. The collector and fetcher fail without that file before making requests.
- Direct library calls to Collector.collect_outlet or Collector.fetch_bytes do not repeat the entry-point check; the collector and fetcher command-line entry points apply it.
- The committed configuration disables each outlet whose terms forbid automated collection in two ways, but a missing terms record does not by itself disable an outlet.
