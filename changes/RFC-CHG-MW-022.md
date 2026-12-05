# RFC-CHG-MW-022 — Withhold headlines that identify a private person or a minor

**Status:** DEV. The deploy candidate remains `dev/chg-mw-022-headline-privacy` at `ca7d15852a5f87a98c328c272ddbffc314e1b125` (from `origin/main` `3d296f2e72a62c69fa0d9ff8eb6d0442ce98cb09`; not pushed, not merged, not deployed). Wording, tests and a neutral id for the data-only row are on the local follow-up branch `dev/chg-mw-022b-headline-privacy-followup`, which is not the Pages deploy candidate.  
**Date:** 5 Dec 2026 (Africa/Johannesburg)  
**Trigger:** the pre-index security sweep (item B2) found that the per-article pages copy news headlines word for word, and at least one identifies a child victim by her school.

---

## Goal

Stop the site from repeating headlines that identify a private person: a minor, a victim, or a person identified by a relationship, a school or a small place. Public figures in their public role stay. This is a privacy fix only. It changes no score, finding, method or indexing setting.

## What changes

| Area | Change |
|------|--------|
| Source data | In `data/*_findings.json`, the `headline` of each withheld article is a short anonymous summary (`anonymised: true`). The article id, outlet, byline, date and URL are kept. The child-victim item carries `child_identifying_slug: true` and, after the 6 Dec 2026 owner ruling, `owner_accepted_risk` recording that the slug link is kept. The exception allowlist is `tests/child_slug_href_allowlist.txt` (that one id only). The same headline cell is updated in the two `neutral_random_v1_fetch_status*.csv` files. Rebuilds therefore stay clean. |
| Frozen fixture | `tests/frozen_articles_v008.json`: the one withheld row in the frozen set carries the same anonymous summary and the `anonymised` flag (added to match the findings row). The child-victim item is not in the frozen set. |
| Build | `scripts/build_site.py` renders the anonymous summary as the page heading. For anonymised items, visible source text is the outlet name and the date. The href is the publisher's article URL, except where `child_identifying_slug` is set and there is no `owner_accepted_risk` record: then the source is attribution only (no link), unless a headline-free URL has been shown to resolve to the same article. A flagged item whose id is on the child-slug href allowlist and which carries an owner-accepted-risk record keeps the publisher href. See "Source URL slugs". |
| Tests | New `tests/test_headline_privacy.py` (details below). `tests/test_site.py` requires a source link on every item and finding page, except attribution-only child items, which must have no source `<a>`. |
| Register | `tests/headline_withheld.sha256` holds the article id, category, length and sha256 of each withheld headline's normalised text. The text is never committed. `tests/headline_reviewed_ids.txt` lists ids reviewed and kept. `.gitignore` adds `tests/*.local.txt` for an optional local raw-pattern file. |

## Redactions

Seven articles. Page URLs are relative to the site root; reasons only, the withheld text is not quoted here.

| Page | Category | Reason |
|------|----------|--------|
| `/a/A-N24-NRV1-2026W32-1/` | minor | identifies a minor victim through her school |
| `/a/A-DM-NRV1-2026W27-1/` | minor | identifies a child by age and activity |
| `/a/A-ND-NRV1-2026W27-2/` | minor | identifies a child and a private person by relationship to the author |
| `/a/A-CIT-NRV1-2026W22-1/` | victim | names a murder victim |
| `/a/A-CIT-NRV1-2026W27-1/` | other | identifies a private person by relationship |
| `/a/A-CIT-NRV1-2026W47-2/` | other | identifies a suspect and a family through a suburb and a family dispute |
| (no page: paywalled, not rendered; id in the register file) | other | identifies a private person by relationship to a public figure |

A full human pass covered every article headline in the data (433 article rows: 386 rendered pages plus the rest, which are not rendered), not only the crime-related ones. Headlines that matched the risky wording but were kept (public figures in role, unnamed people in a large place, generic or institutional subjects) are listed by id in `tests/headline_reviewed_ids.txt`.

## Source URL slugs

Outlet URLs repeat the headline words in their path. On 5 Dec 2026 the owner first decided to keep the source links (href) on all six rendered article pages, then clarified at 23:11 SAST: crime is everyone's news; the link is the evidence trail, so keep it, but make our side anonymous. Visible source-link text for anonymised items is the outlet name and the date. For adult items, and for items about minors whose URL path does not identify the child, the href stays the publisher's article URL. Slugs therefore remain in those hrefs and in the data, but they are not used as link text.

At 23:59 SAST the same day the owner ruled on the remaining child-victim item, whose URL path spells the original headline, including a school: link to a headline-free outlet URL, or attribution only if there is not one. A headline-free URL is accepted only if it is shown to resolve to the same article (for example, the redirect Location or the canonical matches the original). An unauthenticated probe of candidate article-id-only addresses, and of the original URL, with the default client and TLS on, was refused by the outlet (HTTP 403, challenge page). That default remains the standing child rule: any later child-victim item gets a headline-free URL or attribution only, unless the owner records an exception.

At 00:55 and 00:57 SAST on 6 Dec 2026 the owner ruled to keep the publisher link on that one item. His words were: "Story well known in SA, names too. Keep link"; then: "Restore the child item link, I accept the legal risk." A joint legal memo had assessed the residual risk as medium and left these questions open: does Criminal Procedure Act s154(3) cover a deceased victim, and do "proceedings" exist when no one is charged. The owner was told this and accepted the risk. The page again uses the original publisher href, with "News24, 7 Aug 2026" as visible link text and the anonymous summary as the heading. The headline stays withheld everywhere else. The exception is an explicit allowlist holding only `A-N24-NRV1-2026W32-1` (`tests/child_slug_href_allowlist.txt`), plus `owner_accepted_risk` on that item. Tests fail if any other current or future flagged child item has a slug href, or if the allowlist gains another id without a new owner ruling. The attribution-only path stays for later use. The dated record is `changes/CHG-MW-022-owner-accepted-risk-2026-12-06.md`. This item is a private calibration case 0: there is no public finding against the outlet, because the lawyer question was not taken up.

This change is narrow: only anonymised items get "Outlet, date" as source text. A flagged child-victim item without an owner-accepted-risk record drops the href. Other items still show the URL as link text (a slug there may repeat a *kept* headline). The standing rules, recorded in `docs/METHODOLOGY.md` §8, apply to these items and to later ones. Extending "Outlet, date" to every source link on the site is an open later choice, not part of this change.

The withheld headline *text* is gone from the head tree (0 hits). That is not the same as "no trace". Ten tracked files still carry URL slugs that spell out those headlines (33 lines, counted in the 5 Dec 2026 privacy review): the four `data/*_findings.json` files, `data/sampling/neutral_random_candidates_v1.csv`, `neutral_random_draw_v1.csv`, `neutral_random_v1_fetch_status.csv`, `neutral_random_v1_fetch_status_phase2.csv`, `neutral_random_v1_replacement_attempts.csv`, and `tests/frozen_articles_v008.json`. The same slugs appear in the source-link href on all six live withheld pages, including the child-victim page under the 6 Dec 2026 owner-accepted exception. Replacing the slugs in data would break the sampling-lock hashes and needs its own RFC (open item). The review patch `headline-privacy-diff.patch` also holds old slug lines and must never be pasted into a PR body.

## Tests (`tests/test_headline_privacy.py`)

- Every anonymised article has a short anonymous summary and a sha256 register row (so a missing register row fails).
- No withheld headline *text* appears, as a windowed hash of normalised text, in any string value in `data/` (URL and fetch-path cells excepted) or in any built file, including URLs and the manifest. This does not claim the slugs are gone; see above.
- Withheld-article URL slugs may appear only in the known sampling/URL cells listed in `tests/headline_slug_allowlist.txt`, and as the source-link href on built pages that are not flagged `child_identifying_slug`, or that are flagged but carry an `owner_accepted_risk` record (not as link text).
- Withheld item pages show the outlet name and the date as source text, and keep the publisher href, except a flagged child-victim item without an `owner_accepted_risk` record, which is attribution only (no source `<a>`). The heading is the anonymous summary. No rendered href on a flagged child item without that record may contain a distinctive slug word or a headline 3-gram from the original URL, checked against the local originals.
- Rendered link text must not contain three or more consecutive words from a withheld headline (checked against the gitignored original list, verified by the sha256 register). Summaries contain no denylisted name or school token.
- `robots.txt` is exact and every page is noindex.
- A new article headline that matches the risky wording (ages, minors, victims, violent crime, family relationships, schools, sexual offences, deaths, crashes, hospitals) or a hard pattern (13-digit number, phone number, email) fails until a human withholds it or lists its id as reviewed.
- If the gitignored local file with the raw headlines exists, none of the raw *headline text* appears in data, docs, changes, scripts, site, tests (other than that file) or the build (source-link hrefs excepted, including the owner-accepted child-victim href).

## Known limit

Git history still holds the old headline text. History is not rewritten here: that is destructive and breaks SHAs bound to past reviews. A later history-rewrite plan, if any, covers that headline text only, not the slugs in hrefs or data. The public repo and the data files still hold the slugs. All six live withheld pages carry a publisher href (and therefore a slug), the child-victim page under the 6 Dec 2026 owner-accepted exception. Visible source text is anonymous. Whether the repo stays public is a separate decision.

## Follow-up (CHG-MW-022b)

Local follow-up on `dev/chg-mw-022b-headline-privacy-followup`, from `ca7d158`. Not the deploy candidate.

- Wording in this RFC and in `docs/STATUS.md` corrected so "0 hits in the tree" is stated only for the headline text, with the slug exposure listed as an open item.
- Tests: placeholder-to-register check; widened risky-wording regex; slug allowlist test; three previously kept ids plus further reviewed-and-kept ids added to `tests/headline_reviewed_ids.txt`. Borderline ids are kept, not withheld; that remains the owner's call.
- The data-only withheld row's article id, which contained a public official's surname, is renamed to the neutral id `A-N24-KC-2026-09-02-PRIVATE` in the findings file, the balanced-control `article_id`, the frozen fixture and the sha256 register. Sampling CSVs and lock hashes are unchanged.
- Owner decision of 5 Dec 2026: keep the source links on all six rendered pages. The source-link override and its tests were removed. That wording is superseded by the 23:11 SAST clarification (below) and remains in history only.
- Owner clarification of 5 Dec 2026, 23:11 SAST: crime is everyone's news; keep the href as the evidence trail, but make our side anonymous. The seven items now have short anonymous summaries as headings (age and crime type allowed; no names, schools or exact places). Source-link text for those items is the outlet name and the date. The change is narrow (anonymised items only). The standing rule is in `docs/METHODOLOGY.md` §8 and applies going forward.
- Owner ruling of 5 Dec 2026, 23:59 SAST, after a privacy review blocked the child-victim item because its href path identified the child: that item must link to a headline-free outlet URL, or use attribution only if there is not one. Unauthenticated probes (default client, TLS on) were refused by the outlet (HTTP 403, challenge page), so the page was briefly attribution only. The flag `child_identifying_slug` is set only on that item. The other two items about minors keep their links, as do the adult items. The frozen fixture gains the missing `anonymised` flag on its withheld row. The standing child rule is in `docs/METHODOLOGY.md` §8.
- Owner rulings of 6 Dec 2026, 00:55 and 00:57 SAST: keep the publisher link on that one child-victim item. In his words: "Story well known in SA, names too. Keep link"; "Restore the child item link, I accept the legal risk." The joint memo's open questions (does s154(3) cover a deceased victim; do "proceedings" exist when no one is charged) were put to him; risk was assessed as medium and is unsettled. The exception is an explicit allowlist of that one id. The item is a private calibration case 0, with no public finding against the outlet, because the lawyer question was not taken up. See `changes/CHG-MW-022-owner-accepted-risk-2026-12-06.md`. The child rule stays the default. The attribution-only path and its tests stay for later use.

## Unchanged

`robots.txt` stays `Disallow: /`. Every page stays noindex. The DEV banner, scores and findings are untouched. The methodology gains the standing naming rule and the standing child-victim source-link rule above.

## Deploy and rollback

Pages deploys from `main` through `pages.yml` (push to `main`, nightly, or manual run). The `github-pages` environment accepts `main` only. The deploy needs the owner's GO naming the exact head SHA, after a privacy check of the diff. Nothing in the workflow removes `changes/`; it is not part of the build output. Rollback: revert the squash commit on `main`, and the Pages run redeploys the previous pages.
