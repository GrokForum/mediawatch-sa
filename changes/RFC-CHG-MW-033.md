# CHG-MW-033 — Publish the ten shared watch-site privacy rules on the privacy page

**Status:** DRAFT. Local branch only. Needs an independent review and the owner's GO naming the exact head before any push, pull request or merge.
**Environment:** DEV. The static-site generator, tests and documentation only. Does not point at a production host, database, mailbox or DNS. Merging to `main` would trigger the Pages deploy of the generated site, so the merge is gated on the owner's GO.
**Pre-change SHA (rollback base):** `7e364897731a4b68e498d1424509bb28bd811ede` (`origin/main` when this change started, 15 Dec 2026, Africa/Johannesburg).
**Date:** 15 Dec 2026 (Africa/Johannesburg)
**Owner approval:** owner GO t1311u, 15 Dec 2026. The ten rules are shared law for every watch site and are to be published in each site's privacy notice.

## Summary

The privacy page (`/privacy/`) gains a "Privacy rules" section: the lead-in "These rules apply on every Watch site:" and the ten approved rules, word for word, as a numbered list (1-10). The method page already has a "Privacy" section that points to the privacy page, so the same list is included there too. Nothing else on either page changes.

## Reason

The owner approved one set of ten privacy rules for every watch site (owner GO t1311u, 15 Dec 2026) and asked that each site publish them in its privacy notice. Publishing them lets readers see the rules the site follows and check the site against them.

## Change

1. `scripts/build_site.py`: a constant `WATCH_PRIVACY_RULES` holding the ten approved rule texts, and a helper `watch_privacy_rules_html()` that renders them as `<section id="privacy-rules">` with a heading, the lead-in and an `<ol>`. Each rule is HTML-escaped with the generator's existing `e()` (`html.escape(..., quote=True)`), so apostrophes appear as `&#x27;` and the straight quotes around "a man, 34" as `&quot;`; the decoded text is the approved wording.
2. The section is inserted on the privacy page after "What is not published" and before "How this site treats visitors", and appended to the method page's "Privacy" section.
3. `tests/test_privacy_rules.py` (new): builds the site with `scripts/build_site.py` and asserts, on both the privacy page and the method page, that the privacy-rules section holds exactly one `<ol>` with exactly ten `<li>` items equal, in order, to the ten approved texts as the builder emits them, and equal after unescaping to the approved wording. A further test checks that the constant matches the approved text, and that the privacy page keeps `noindex`, `robots.txt` `Disallow: /`, the draft banner and its existing sections and footer notice.
4. `tests/view_scan_attestation.json`: refreshed by the local view-level private-names scan (`scripts/view_privacy_scan.py --attest`, 0 hits), because the tracked files changed.

## What stays

The existing privacy text, the method page's existing privacy paragraph, the draft banner, the footer, `noindex` on every page and `robots.txt` `Disallow: /` are untouched. No finding, quote, source link, fact label, score or data file changes. No new script, tracker or network call.

## Risk

Low. The change only adds static text to two generated pages. Possible issues: a wording drift from the approved text (guarded by the new test, which pins all ten texts in order), or a conflict with the existing privacy paragraphs on the same pages (the existing paragraphs are shorter summaries; the new list is the approved wording and takes precedence where they differ in detail).

## Rollback

Git: leave the branch unmerged, or, if it is ever merged, revert the merge commit. The rollback base is `7e364897731a4b68e498d1424509bb28bd811ede`.

## Test evidence

See the commit and review notes: full `pytest -q` run, the review kit against `origin/main`, the staged private-names denylist check and a pickaxe check for private paths.
