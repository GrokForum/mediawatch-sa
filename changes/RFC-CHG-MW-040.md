# RFC-CHG-MW-040: Enable the five approved method flags

**Status:** DEV. Local branch dev/chg-mw-040-method-flag-flip. Not pushed, merged or deployed. Publication of this change needs a separate GO on the exact head.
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

The register lists 26 outlets (previously 22), and 19 outlets are enabled in the collector (previously 6). Registered outlets with no coded data remain listed.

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
