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
| Source data | In `data/*_findings.json`, the `headline` of each withheld article is a short anonymous summary (`anonymised: true`). The article id, outlet, byline, date and URL are kept. The same headline cell is updated in the two `neutral_random_v1_fetch_status*.csv` files. Rebuilds therefore stay clean. |
| Frozen fixture | `tests/frozen_articles_v008.json`: the one withheld row in the frozen set carries the same anonymous summary. This is the only change to a frozen row besides the earlier placeholder and the later summary. |
| Build | `scripts/build_site.py` renders the anonymous summary as the page heading. The source-link href is the publisher's article URL. For anonymised items, visible link text is the outlet name and the date. See "Source URL slugs". |
| Tests | New `tests/test_headline_privacy.py` (details below). `tests/test_site.py` requires a source link on every item and finding page. |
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

Outlet URLs repeat the headline words in their path. On 5 Dec 2026 the owner first decided to keep the source links (href) on all six rendered article pages, then clarified at 23:11 SAST: crime is everyone's news; the link is the evidence trail, so keep it, but make our side anonymous. That clarification supersedes the earlier wording that left the URL as visible link text. Visible source-link text for anonymised items is the outlet name and the date. The href stays the publisher's article URL. Slugs therefore remain in the href and in the data, but they are not used as link text.

This change is narrow: only anonymised items get "Outlet, date" as source-link text. Other items still show the URL as link text (a slug there may repeat a *kept* headline). The standing rule, recorded in `docs/METHODOLOGY.md` §8, applies to these seven items and to later ones. Extending "Outlet, date" to every source link on the site is an open later choice, not part of this change.

The withheld headline *text* is gone from the head tree (0 hits). That is not the same as "no trace". Ten tracked files still carry URL slugs that spell out those headlines (33 lines, counted in the 5 Dec 2026 privacy review): the four `data/*_findings.json` files, `data/sampling/neutral_random_candidates_v1.csv`, `neutral_random_draw_v1.csv`, `neutral_random_v1_fetch_status.csv`, `neutral_random_v1_fetch_status_phase2.csv`, `neutral_random_v1_replacement_attempts.csv`, and `tests/frozen_articles_v008.json`. The same slugs appear in the source-link href on the six live pages. Replacing the slugs in data would break the sampling-lock hashes and needs its own RFC (open item). The review patch `headline-privacy-diff.patch` also holds old slug lines and must never be pasted into a PR body.

## Tests (`tests/test_headline_privacy.py`)

- Every anonymised article has a short anonymous summary and a sha256 register row (so a missing register row fails).
- No withheld headline *text* appears, as a windowed hash of normalised text, in any string value in `data/` (URL and fetch-path cells excepted) or in any built file, including URLs and the manifest. This does not claim the slugs are gone; see above.
- Withheld-article URL slugs may appear only in the known sampling/URL cells listed in `tests/headline_slug_allowlist.txt`, and as the source-link href on the built pages (not as link text).
- Withheld item pages keep the publisher href; visible source-link text is the outlet name and the date; the heading is the anonymous summary.
- Rendered link text must not contain three or more consecutive words from a withheld headline (checked against the gitignored original list, verified by the sha256 register). Summaries contain no denylisted name or school token.
- `robots.txt` is exact and every page is noindex.
- A new article headline that matches the risky wording (ages, minors, victims, violent crime, family relationships, schools, sexual offences, deaths, crashes, hospitals) or a hard pattern (13-digit number, phone number, email) fails until a human withholds it or lists its id as reviewed.
- If the gitignored local file with the raw headlines exists, none of the raw *headline text* appears in data, docs, changes, scripts, site, tests (other than that file) or the build (source-link hrefs excepted).

## Known limit

Git history still holds the old headline text. History is not rewritten here: that is destructive and breaks SHAs bound to past reviews. A later history-rewrite plan, if any, covers that headline text only, not the slugs in hrefs or data. The public repo, the data files and the six live source-link hrefs still hold the slugs. The owner has accepted the hrefs; visible link text is now anonymous. Whether the repo stays public is a separate decision.

## Follow-up (CHG-MW-022b)

Local follow-up on `dev/chg-mw-022b-headline-privacy-followup`, from `ca7d158`. Not the deploy candidate.

- Wording in this RFC and in `docs/STATUS.md` corrected so "0 hits in the tree" is stated only for the headline text, with the slug exposure listed as an open item.
- Tests: placeholder-to-register check; widened risky-wording regex; slug allowlist test; three previously kept ids plus further reviewed-and-kept ids added to `tests/headline_reviewed_ids.txt`. Borderline ids are kept, not withheld; that remains the owner's call.
- The data-only withheld row's article id, which contained a public official's surname, is renamed to the neutral id `A-N24-KC-2026-09-02-PRIVATE` in the findings file, the balanced-control `article_id`, the frozen fixture and the sha256 register. Sampling CSVs and lock hashes are unchanged.
- Owner decision of 5 Dec 2026: keep the source links on all six rendered pages. The source-link override and its tests were removed. That wording is superseded by the 23:11 SAST clarification (below) and remains in history only.
- Owner clarification of 5 Dec 2026, 23:11 SAST: crime is everyone's news; keep the href as the evidence trail, but make our side anonymous. The seven items now have short anonymous summaries as headings (age and crime type allowed; no names, schools or exact places). Source-link text for those items is the outlet name and the date. The change is narrow (anonymised items only). The standing rule is in `docs/METHODOLOGY.md` §8 and applies going forward.

## Unchanged

`robots.txt` stays `Disallow: /`. Every page stays noindex. The DEV banner, scores and findings are untouched. The methodology gains only the standing naming rule above.

## Deploy and rollback

Pages deploys from `main` through `pages.yml` (push to `main`, nightly, or manual run). The `github-pages` environment accepts `main` only. The deploy needs the owner's GO naming the exact head SHA, after a privacy check of the diff. Nothing in the workflow removes `changes/`; it is not part of the build output. Rollback: revert the squash commit on `main`, and the Pages run redeploys the previous pages.
