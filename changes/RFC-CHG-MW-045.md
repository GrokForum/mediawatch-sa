# RFC-CHG-MW-045: Neutral TrustWatch band labels and aligned corrections page

**Status:** DEV draft. Branch dev/chg-mw-045-trustwatch-followup.
**Base:** origin/main e74311eec760bf6b83ca0bcce91473853311fb61.
**Date:** 29 Dec 2026 (Africa/Johannesburg).
**Environment:** DEV only. robots.txt stays Disallow: /, every page keeps noindex, nofollow, and the site keeps its DRAFT banner and indexable: false.

## 1. Goal

Describe TrustWatch bands with neutral wording, align the corrections page with the TrustWatch right of reply, and clarify TrustWatch sources, refresh schedules and dates.

## 2. Change

### Band labels

The four existing bands keep their thresholds and all remain provisional. Only their labels change.

| Share of 20 | Band (provisional) |
|---|---|
| 80–100% | met most criteria checked |
| 60–79% | met many criteria checked |
| 40–59% | met some criteria checked |
| under 40% | met few criteria checked |

The three named labels (most, some, few) were extended with "met many criteria checked" for the 60–79% band so the four existing bands stay distinct.

The two middle bands remain separate because tier proposals differ between them. "Insufficient evidence" and "not settled" are unchanged.

### Corrections and right of reply

The TrustWatch sentence "If the outlet asks, we will publish its response alongside the score, and we will re-check any score the response affects." is unchanged. The corrections page places its existing rules under "Bias findings" and states: "Replies to bias findings are never published automatically." It adds a TrustWatch section: "For TrustWatch ratings, an outlet or anyone named on a TrustWatch page may respond or ask for a correction by writing to privacy@grokforum.site. If the outlet asks, we will publish its response alongside the score, and we will re-check any score the response affects. You can identify the rating by linking to the TrustWatch outlet page and naming the criterion; no finding ID is needed."

### Other changes

- Journal News, criterion 3: the sentence about "The Journal Newspaper" names and links the Press Council subscriber-member list containing that entry and the Association of Independent Publishers' Gauteng member list, which places that publication in Ekurhuleni, unlike Journal News in Bloemfontein. The row also cites the Journal News contact page. The optional data column source_url_4 holds the fourth source.
- Grocott's Mail, criterion 6: repeated wording about a named byline is removed.
- Criterion 5 (corrections practice): A published corrections policy together with visible corrections scores 2; only one of the two scores 1; if the outlet confirms, or other evidence shows, that the outlet had no corrections policy and made no corrections as at the date checked, the score is 0; otherwise, if neither was found on the sources checked, the score is unknown.
- Bias data is described as updated weekly, normally on Monday mornings (SAST). TrustWatch ratings are described as re-checked every 6 months. The freshness notice on TrustWatch pages follows the six-month schedule.
- The Method, Coverage plan and Home pages use reader-facing wording about the restriction on publishing scores and about driver names.
- The public description of replacement sampling and the stylesheet no longer include change identifiers.
- The build fails if criterion 5 scores 0 with a fact that starts with "Unknown" or rests only on not finding evidence.
- The footer of each TrustWatch page shows the TrustWatch data date. Other pages keep the bias data date.
- RFC-CHG-MW-044 records its merge through PR #34, squash commit e74311eec760bf6b83ca0bcce91473853311fb61.

## 3. Files

- data/trust/scores.csv: wording and sources for two rows; no score changes.
- scripts/trust_pages.py: band labels, criterion 5 and its validation for a score of 0, inline source link and refresh wording.
- site/assets/style.css: removal of a change identifier from the opening comment.
- scripts/build_site.py: page wording, refresh wording, TrustWatch footer date and corrections page.
- scripts/health_line.py, site/assets/health-line.js: separate refresh schedules for bias data and TrustWatch ratings.
- tests/test_trustwatch_044.py, tests/test_site.py, tests/test_method_flags.py, tests/test_method_flag_flip.py: updated expectations and the hash of health-line.js.
- tests/test_trustwatch_045.py: tests for the new labels, absence of old labels, corrections page and related changes.
- changes/RFC-CHG-MW-044.md, changes/RFC-CHG-MW-045.md: change records.
- tests/view_scan_attestation.json: refreshed in a separate final commit.

## 4. What stays

All bias findings and the 85 bias-score rows are unchanged. TrustWatch scores, thresholds, tiers, unknown-score handling, collector settings, method flags and the publication register are unchanged. Grocott's Mail remains 16 to 20 of 20, and Journal News remains 7 to 17 of 20 with insufficient evidence.

## 5. Verification

Build the site, compare the built output with the base, compare the 85 bias-score rows byte for byte, run the test suite normally and as in continuous integration, and run secret, privacy and wording checks.

## 6. Rollback

Revert the commits of this change. No data migration is involved.

## 7. Seen, not touched

Other pages still contain some earlier wording, such as "phase 2" in views that appear only when scores for certain outlets are withheld, and wording about publication terms on the Coverage plan page.
