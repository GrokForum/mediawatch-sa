# RFC-CHG-MW-040: Enable the five approved method flags

**Status:** DEV. Branch dev/chg-mw-040-method-flag-flip; for review; publish needs a GO on the exact head.
**Pre-change SHA (rollback base):** 525adca40218de31b1cc604f862b072e2d49adae (CHG-MW-039, squash-merged to main from PR #31).
**Date:** 29 Dec 2026 (Africa/Johannesburg).
**Environment:** DEV only. robots.txt stays Disallow: /, every page keeps noindex, nofollow, and the site keeps its DRAFT banner and indexable: false.

## 1. Approval

The owner explicitly approved each of the following five items by name on **29 Dec 2026 at 08:53 SAST**, via the project manager. Accordingly, all five flags in data/method_flags.json are set to true:

| Approved item | Flag | Value |
|---|---|---|
| "item 1: retire coverage gate" | coverage_gate_retired | true |
| "item 2: Scored / provisional split" | status_split | true |
| "items 3 and 6: list empty outlets, register 4 new" | new_register_entries_active | true |
| "item 4: widen collector to 19 outlets" | collector_expansion_active | true |
| "item 5: free-portion paywall sampling once fetcher enforces it" | free_portion_sampling_active | true |

Item 7, the broadcaster transcript and clip rule, was not part of this approval and remains a draft document (docs/BROADCASTER_TRANSCRIPT_RULE_DRAFT.md). This change does not run a new collection or draw; the wider collector applies to future draws.

## 2. Clarification of the CHG-MW-039 wording

RFC-CHG-MW-039 line 16 said that Daily Maverick, GroundUp and The Citizen "are now scored" under the normal thresholds. That wording was inaccurate. It is superseded by this section: those three outlets, and their writers, are now subject to the same normal thresholds as every other outlet. A score appears only when an outlet or person has at least 5 counted findings for an actor (provisional for 5–9, full for 10 or more). Below 5, only the findings are shown.

## 3. Effect on current real data

No new numeric score appears, for any outlet or person. The newly displayed scorecard rows are:

| Outlet | Actor | n | Score | Label |
|---|---|---|---|---|
| Daily Maverick | Trump / US government | 2 | none | findings only |
| Daily Maverick | Ernst Roets | 1 | none | findings only |
| Daily Maverick | Lex Libertas | 1 | none | findings only |
| The Citizen | ANC | 1 | none | findings only |
| The Citizen | Jacob Zuma | 1 | none | findings only |
| GroundUp | none | 0 | none | no scorecard rows |

All three outlets change from **Scores held by the coverage gate** to **Findings-only below threshold**. Daily Investor changes from **Scored** to **Scored (provisional)** because of the status split; its numeric scores are unchanged. The 12 previously visible numeric scores remain unchanged.

The register lists 26 outlets (previously 22). The approved collector configuration has 19 outlets (previously 6); after the publisher-terms check in section 9, 15 are enabled and 4 are inactive. Registered outlets with no coded data remain listed.

## 4. Safeguards and tests

- **Fail closed.** A collector outlet that is in none of the original, expansion or free-portion lists is inactive by default. An additional outlet configured as free-portion-only remains controlled by free_portion_sampling_active. The monitoring-only TLS checks for SAPS and SABC News keep their earlier behaviour; neither is a collector outlet.
- **Duplicate keys.** data/method_flags.json is read with an object_pairs_hook that rejects duplicate keys.
- **Flag dependency.** If collector_expansion_active is true and new_register_entries_active is false, loading the flags fails, and so does the site build.
- tests/test_method_flag_flip.py tests the committed state and these safeguards. The end-to-end free-portion fetcher tests use the committed flags and confirm that only the free portion is stored.

## 5. Files

- data/method_flags.json: five flags enabled; note records the approval.
- data/publications.csv: notes on the four new outlets record the approval (CRLF preserved).
- scripts/method_flags.py: safeguards above.
- scripts/build_site.py: coverage and method text; flag errors reported as build errors; manifest.json adds method_flags and register (each listed publication, whether it has coded data, and whether it is enabled in the collector). The manifest counts are generated from the build.
- tests/test_collectors.py, tests/test_method_flags.py, tests/test_site.py, tests/test_method_flag_flip.py.
- docs/STATUS.md, docs/METHODOLOGY.md, docs/LATER.md: current state.
- changes/RFC-CHG-MW-040.md: this record.
- tests/view_scan_attestation.json: refreshed in a separate final commit.

## 6. What stays

Thresholds, findings, fact labels, the separation of free-text and free-portion counts (METHODOLOGY §5a.5), free-portion enforcement in the fetcher, the previously excluded findings, and the search-indexing restrictions are unchanged. No login, paywall bypass, user-agent spoofing, archive workaround or weakened TLS verification is used.

## 7. Verification

Rebuild the site and compare every score row with the previous build; check the manifest, robots.txt, noindex, DRAFT banner and footer. Run the full test suite, the secret scan and the review checks against origin/main, then refresh the view privacy attestation in the last commit.

## 8. Rollback

On dev/chg-mw-040-method-flag-flip, or after merge on a new branch from main, make a forward commit setting the flags back to false (collector_expansion_active must be false whenever new_register_entries_active is false), or revert this change with forward commits. The pre-change state is 525adca40218de31b1cc604f862b072e2d49adae. No data migration is involved.

## 9. Review fixes before merge (29 Dec 2026)

- **Hidden content.** scripts/fetch_draw.py now removes, before reading a free portion, any element that is hidden or inside a hidden ancestor: the hidden attribute, aria-hidden="true", or an inline style with display:none or visibility:hidden. It also removes containers whose class exactly matches a short list of names for locked or subscriber-only content (LOCKED_CONTENT_CLASSES). Generic classes such as premium, paywall and hidden are not removed on their own, because they can also mark labels or responsive layouts that contain free teasers.
- **Publisher terms.** Each of the 13 new collector entries in data/collectors.json has a terms_checked record from a plain fetch on 29 Dec 2026 using the collector's own user agent. Outlets whose terms explicitly forbid automated collection are inactive for collection, draws and fetching, even with all approval flags true. They remain listed in the publication register.

| Outlet | Terms URL | Automated collection | Collector |
|---|---|---|---|
| IOL | https://iol.co.za/iol-terms-and-conditions/ | conditional | active |
| Mail & Guardian | not found | unknown | active |
| EWN | https://www.ewn.co.za/ewn-terms-and-conditions | not_addressed | active |
| Maroela Media | https://maroelamedia.co.za/bepalings-en-voorwaardes | not_addressed | active |
| Sowetan | https://www.sowetan.co.za/information/terms-and-conditions/ | not_addressed | active |
| BizNews | https://www.biznews.com/terms-conditions | forbidden | inactive |
| Moneyweb | https://www.moneyweb.co.za/moneyweb-company-pages/terms-of-use/ | forbidden | inactive |
| Politicsweb | https://www.politicsweb.co.za/legal-notice | unknown | active |
| TimesLIVE | https://www.timeslive.co.za/information/terms-and-conditions/ | not_addressed | active |
| Sunday Times | https://www.sundaytimes.timeslive.co.za/information/terms-and-conditions/ | not_addressed | active |
| Business Day | https://www.businessday.co.za/information/terms-and-conditions/ | not_addressed | active |
| Netwerk24 | https://www.24.com/gebruikersvoorwaardes/ | forbidden | inactive |
| Rapport | https://www.24.com/gebruikersvoorwaardes/ | forbidden | inactive |

- **Coverage text.** The approval sentence now includes free-portion sampling.
- **RFC wording test.** tests/test_review_fixes_040.py checks the superseding wording in section 2.

Files added or changed by these fixes, in addition to those in section 5: data/collectors.json, scripts/fetch_draw.py, tests/test_publications_view.py, tests/test_review_fixes_040.py and tests/fixtures/free_portion_hidden_paywalled_paragraphs.html.
