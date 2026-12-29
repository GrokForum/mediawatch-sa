# RFC-CHG-MW-037 — Weekly Monday cadence, backlog fold-in, shared watch-site style alignment, and 22–29 Dec 2026 data run (`neutral_random_v6`) (DEV)

**Status:** DRAFT. Local branch `dev/chg-mw-037-weekly-cadence`. Nothing has been pushed, opened as a pull request, merged, or deployed. No new schedule added; the existing nightly deploy cron in pages.yml is unchanged.
**Pre-change SHA (rollback base):** `7e364897731a4b68e498d1424509bb28bd811ede` (`origin/main`, unchanged on 29 Dec 2026).
**Date:** 29 Dec 2026 (Africa/Johannesburg).
**Environment:** DEV only. `robots.txt` stays `Disallow: /`, every generated page keeps `noindex, nofollow`, and `manifest.json` keeps `indexable: false`. No GitHub Pages, DNS, or schedule change.

## Scope

1. Fold in the four reviewed, unmerged backlog branches (`CHG-MW-033`, `CHG-MW-034`, `CHG-MW-035`, `CHG-MW-036`) with `--no-ff` merges and resolve all merge conflicts.
2. Address every non-blocking review note from those branches:
   - Fix the `da07ef8` review attribution and missing `plan.md` file-list entry in `changes/RFC-CHG-MW-033.md`.
   - Annotate the two Daily Maverick source timestamps (`A-DM-NRV5-2026W52-1` and `A-DM-NRV5-2026W52-2`) whose stored SAST timestamps are later than fetch time because they match Daily Maverick's own `datePublished` metadata via the established Z-to-SAST conversion.
   - Add a unit test verifying XML escaping of special characters in `sitemap_xml()`.
3. Record and implement the owner's 29 Dec 2026 (06:26 SAST) decisions on the two `CHG-MW-033` privacy-rule interpretation questions (keeping the ten published rule texts word for word and sha256-pinned).
4. Set the weekly refresh cadence (`data_cadence: "weekly"`, `cadence_days: 7`) and state the Monday morning SAST refresh in plain words on the site banner and on `/method/`.
5. Align the site header and footer with the shared watch-site style specification (sha256 `be5561d8947f82f3452ff3733702c8c0eff9c8f938a6466789f4ed381309b315`).
6. Run the weekly data collection and coding for 22–29 Dec 2026 (`neutral_random_v6`, seed `20261229`), check tracked X timelines, refresh `tests/view_scan_attestation.json`, and pass the full test suite, gitleaks, and the review kit.

## Merged backlog branches

All four branches were merged from `origin/main` (`7e364897731a4b68e498d1424509bb28bd811ede`) in the order 033 → 035 → 036 (036 is stacked on 034, so merging 036 brings in both 034 and 036):

| Change | Branch | Head SHA | Prior reviews | Merge commit |
|---|---|---|---|---|
| CHG-MW-033 (ten shared privacy rules) | `dev/chg-mw-033-privacy-rules` | `921ecb9d39cb9b65f62377759362c00926f9ef63` | Independent reviewer: PASS; privacy reviewer: PASS_WITH_CONCERNS | `f21092c` |
| CHG-MW-035 (Wave 2 shared groundwork) | `dev/chg-mw-035-wave2-shared-groundwork` | `029c55b01ec3e9e83efdd1976f23f6d98b5b4e41` | Independent reviewer: PASS_WITH_CONCERNS; privacy reviewer: PASS_WITH_CONCERNS | `1e07698` |
| CHG-MW-034 (data run 10–15 Dec) | `dev/chg-mw-034-data-run-2026-12-10-to-2026-12-15` | `36cde1904839271e0fa2079667cf0e3ba7e8eb08` | Independent reviewer: PASS; privacy reviewer: PASS_WITH_CONCERNS | (ancestor of 036) |
| CHG-MW-036 (data run 15–22 Dec) | `dev/chg-mw-036-data-run-2026-12-15-to-2026-12-22` | `40ed00f733c0e6d97650ab212ae84d8302ef83cf` | Privacy reviewer: PASS; independent reviewer: PASS_WITH_CONCERNS | `76ad1d0` |

### Conflict resolutions

1. **Merge of CHG-MW-035 (`1e07698`):** `tests/view_scan_attestation.json` conflicted with CHG-MW-033. Resolved by taking the incoming attestation for the merge commit and re-attesting the final tree with `scripts/view_privacy_scan.py --attest`.
2. **Merge of CHG-MW-036 (`76ad1d0`):**
   - `docs/STATUS.md` conflicted between CHG-MW-035 (2026-12-20 row) and CHG-MW-034/036 (2026-12-15 and 2026-12-22 rows). Resolved by keeping all three rows in chronological order (2026-12-15, 2026-12-20, 2026-12-22).
   - `tests/view_scan_attestation.json` conflicted with CHG-MW-035. Resolved by taking the incoming attestation for the merge commit and re-attesting the final tree at the end of CHG-MW-037.

## Owner decisions on CHG-MW-033 privacy-rule questions (29 Dec 2026, 06:26 SAST)

Both formerly open questions from CHG-MW-033 were decided by the owner on 29 Dec 2026 at 06:26 SAST. The ten published rules in `WATCH_PRIVACY_RULES` remain word for word identical to the approved shared rules file (sha256 `f6cde1ea89012d262997dcc350015ed3be709dc9c6bcbbdab8e1f24f19bda85c`). The decisions are added as interpretation notes on `/privacy/` and `/method/`, in `docs/METHODOLOGY.md`, and pinned by `tests/test_privacy_rules.py`:

1. **Rule 1 ("officials"):** means people in the public eye with public functions. A junior official may be named when the story is in the public interest, decided case by case with the exact context and examples. Junior staff are not automatically named. Rule 3 is unchanged: junior police officers stay private people and get initials or a description by default, and any exception needs a case-by-case owner decision on the exact context.
2. **Rule 4 (children):** items about children are handled tactfully. A neutral heading with no child's name (or school) is allowed.

## Weekly cadence and shared watch-site style alignment

- **Cadence config:** `scripts/health_line.py` sets `CADENCE = "weekly"` and `EXPECTED_TEXT = "Updated weekly, normally on Monday mornings (SAST)."`. `site/assets/health-line.js` adds `weekly` (7-day) deadline handling (sha256 pin updated in `tests/test_site.py`). `manifest.json` emits `"data_cadence": "weekly"` and `"cadence_days": 7`.
- **Site banner (every page):**
  > **DRAFT.** This site is an unfinished draft and is not published. It is not indexed. Every fact carries a source and a label. Data as of 28 December 2026; updated weekly, normally on Monday mornings (SAST).
- **Method page (`/method/`, "Refresh cadence" section):**
  > Data as of 28 December 2026. The register is updated weekly, normally on Monday mornings (SAST). Each weekly run adds a new pre-registered sample and runs the full build and privacy checks before publication.
- **Shared watch-site style alignment** (spec sha256 `be5561d8947f82f3452ff3733702c8c0eff9c8f938a6466789f4ed381309b315`):
  - Added skip link `<a class="skip" href="#main">Skip to content</a>` and `id="main"` on `<main>`.
  - Changed the DRAFT banner to the shared style spec's `<div class="draft" role="note">`; aligned its wording with the shared style spec while keeping the data-as-of date and weekly Monday morning SAST note.
  - Aligned `<nav aria-label="Site">` order to Home, Method, Privacy, Coverage plan, Corrections & right of reply.
  - Aligned footer order and exact lines: site context & fact-label links (Method, Privacy notice); Watch network directory link with `rel="noopener noreferrer"`; exact licence line `Software: AGPL-3.0. Data and text: CC BY-SA 4.0.`; exact E&OE, methodology & retraction notice (`E&OE. Findings are subject to the source data. Our methodology is published on the Method page. Report errors to privacy@grokforum.site; confirmed errors will be retracted.`) with `mailto:privacy@grokforum.site`.
- **Schedule:** no new schedule added; the existing nightly deploy cron in pages.yml is unchanged. The site states a weekly cadence; the weekly refresh routine is switched on only after the merge GO.

## Weekly data run 22–29 Dec 2026 (`neutral_random_v6`)

### Pre-registration and collection

Window: 22–29 Dec 2026 inclusive (Africa/Johannesburg); strata `2026-W52` (22–27 Dec) and `2026-W53` (28–29 Dec, partial week); seed `20261229`; k=2 per outlet per week; rule file `data/sampling/neutral_random_v6.json`. Overlap on 22 Dec was de-duplicated against v1/v2/v4/v5 tables (3 prior URLs dropped; 0 private-name pre-draw drops). Candidate and replacement-attempt tables stay local and gitignored (option A, owner, 10 Dec 2026); `candidates_sha256` and `draw_sha256` are pinned in `neutral_random_v6.json`, and the public draw and fetch-status tables carry blank headline columns.

| Outlet | Candidates in window | Slots | Locked at source | Coded | Clean | Findings |
|---|---|---|---|---|---|---|
| The Citizen | 231 | 4 | 0 | 4 | 4 | 0 |
| Daily Investor | 38 | 4 | 0 | 4 | 4 | 0 |
| Daily Maverick | 128 (30 dated in W53) | 2 | 0 | 2 | 1 | 3 |
| GroundUp | 0 (holiday break) | 0 | 0 | 0 | 0 | 0 |
| News24 | 242 | 4 | 3 (free portion coded) | 4 | 4 | 0 |
| Newsday | 12 | 4 | 0 | 4 | 4 | 0 |
| **Total** | **651** | **18** | **3** | **18** | **17** | **3** |

Daily Maverick filled **2 of its 4 possible pages**: of its 128 candidates, 0 were in 2026-W52, 30 were in 2026-W53 and 98 were undated. The candidate table for Daily Maverick therefore yielded only the two 2026-W53 slots; this run did not redraw or substitute for the missing 2026-W52 slots.

Every page was fetched with no login, no paywall bypass, no UA spoofing, no archive/cache workaround, and TLS verification on. The same two watch-host TLS errors (`www.saps.gov.za` and `feeds.24.com`) were logged to `data/collector_errors.csv`; verification stayed on.

### Recorded findings

18 pages coded: 17 coded clean and 1 page with **3 findings**, one actor per finding. Each of the three findings uses a separate, non-overlapping sentence, confirmed against the live page on 29 Dec 2026. Ernst Roets is the article's primary target; Trump / US government and Lex Libertas are separate secondary findings.

1

.



Following independent review, `F-DM-NRV6-01` was corrected from weight 1.0 / signed score −1.0 to the METHODOLOGY `loaded_label` weight 1.5 / signed score −1.5, and its quote was narrowed to one full sentence so that the Lex Libertas sentence is not counted twice. Its `created_at` now records the actual time of the original data commit `ec3f298` (29 Dec 2026, 06:38:10 SAST); the two added findings record the time they were added in the review follow-up. `tests/test_driver_weights.py` parses the driver table in `docs/METHODOLOGY.md` and checks every finding. The 31 divergent historical findings from methodology 0.3 remain frozen to their exact previously recorded values (CHG-MW-008); accountability-exempt findings keep a null signed score.

### Tracked X timelines (22–29 Dec 2026)

Read via X API: Daily Investor desk account (25 posts checked), Newsday desk account (24 posts checked), Assistant Editor: Investigations at News24 (0 posts), News24 investigative journalist (0 posts), Daily Investor deputy editor (0 posts), podcast host (0 posts). The Editor-in-chief of News24 remains unavailable on X (`get_users_by_username` returned "Could not find user" on 29 Dec 2026). Desk posts were neutral article teasers, attributed analyst quotes, and promoted posts. Result: **0 post findings**.

### Privacy (POPIA)

No private person or child is named in any new text. **0 headlines withheld** in v6. Two headlines flagged by the automated risky-wording gate were manually reviewed and listed in `tests/headline_reviewed_ids.txt`: `A-N24-NRV6-2026W52-1` (missing 3-year-old found alive by police dog Ogi; child and school unnamed, complying with rule 4 and the owner's 29 Dec 2026 decision) and `A-N24-NRV6-2026W53-1` (wildlife poaching report naming two rhinos, no private person). A private interviewee in `A-CIT-NRV6-2026W53-2` is not named in our headline or notes. `tests/view_scan_attestation.json` is refreshed against the final tree (0 hits).

## Known issues

- Seven pre-existing broken internal links point to a missing Daily Investor writer page. Out of scope for this change.
- `scripts/validate_schema.py` does not cover the three phase-2 files (`data/dailymaverick_phase2_findings.json`, `data/groundup_phase2_findings.json`, `data/citizen_phase2_findings.json`). Pre-existing and out of scope.
- The site states a weekly cadence; the weekly refresh routine is switched on only after the merge GO.

## Rollback

Git is the rollback: leave `dev/chg-mw-037-weekly-cadence` unmerged, or revert its merge commit on `main`. Rollback base: `7e364897731a4b68e498d1424509bb28bd811ede`.
