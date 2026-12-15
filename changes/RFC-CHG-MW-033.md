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

Apart from the two naming sentences reconciled in the review follow-up, the existing privacy text and the method page's privacy paragraph, and the draft banner, the footer, `noindex` on every page and `robots.txt` `Disallow: /` are untouched. No finding, quote, source link, fact label, score or data file changes. No new script, tracker or network call.

## Risk

Low. The change adds static text to two generated pages and rewords two older sentences on those pages so that they agree with the ten rules (see "Review follow-up" below). Possible issues: a wording drift from the approved text (guarded by the new test, which pins all ten texts in order), or an older sentence elsewhere that still contradicts the rules (guarded by a test that no built page keeps the old "never named" wording outside rule 4, and by a check of the built site).

## Rollback

Git: leave the branch unmerged, or, if it is ever merged, revert the merge commit. The rollback base is `7e364897731a4b68e498d1424509bb28bd811ede`.

## Test evidence

Full `pytest -q` run: 211 passed, 11 skipped at the follow-up commit. The review kit against `origin/main` is CLEAN. The staged private-names denylist check passes and the pickaxe check over both local lists finds 0 hits. The local view-level private-names scan finds 0 hits and the attestation is current.

## Review follow-up (privacy review FAIL of `da07ef8`)

The first commit added the ten rules beside two older sentences that contradicted them. A privacy review failed the change for that. This follow-up is one forward commit that reconciles the pages:

1. **Privacy page, "What is not published".** The sentence "Private individuals who appear in a story are never named. They are described by role only (for example a municipal employee, or a spokesperson)." contradicted rules 2 and 5. It is replaced with the reviewer's text: "Private people who appear in a story are named only as the privacy rules below allow: for example, people convicted by a court (rule 2) and dead adults as the source names them (rule 5). Other private people are described by role, initials or a description such as "a man, 34"." The rules section follows lower on the page, so "below" is correct.
2. **Method page, "Privacy" paragraph.** The sentence "Private individuals who appear in stories are described by role, never named." contradicted rules 2 and 5. The paragraph now reads: "Journalists, editors and public figures are named in their public role. Whether a private person may be named is set by the privacy rules below; where this page and those rules differ, the rules apply. See the privacy page." The rules section directly follows that paragraph, so "below" is correct.
3. **`docs/METHODOLOGY.md`** (not published, but it guides coding): "Private citizens in stories: generic description only." now adds that naming is allowed where the shared rules allow it (rules 2 and 5), and names those rules as the authority where the document differs. "Accused people get initials or a description" now reads "Accused private people, including junior police officers, get initials or a description", followed by rule 1's exemption: politicians, officials and very public figures are named in their public role even when accused.
4. **Tests.** `tests/test_site.py` no longer asserts a bare "never named" on the privacy page; it asserts the new sentence. `tests/test_privacy_rules.py` adds checks that "are never named" and "described by role, never named" appear on no built page outside the rules section (rule 4 itself says children are never named), that the privacy page carries the new sentence, and that on the method page the rules section comes after the sentence that says "below".
5. **`tests/view_scan_attestation.json`** refreshed again by the local scan (0 hits).

Files in this change: `scripts/build_site.py`, `tests/test_privacy_rules.py`, `tests/test_site.py`, `docs/METHODOLOGY.md`, `tests/view_scan_attestation.json`, `changes/RFC-CHG-MW-033.md`.

Left as they are: the dated historical records `changes/RFC-CHG-MW-002.md` and `changes/RFC-CHG-MW-005.md` say private individuals are never named; they record earlier changes and are not published on the site. `docs/METHODOLOGY.md` line 54 ("described generically") is about scoring, not naming.
