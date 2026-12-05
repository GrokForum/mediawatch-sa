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
| Source data | In `data/*_findings.json`, the `headline` of each withheld article is replaced by `[Headline withheld: identifies a minor]` or `[Headline withheld: identifies a private person]`. The article id, outlet, byline, date and URL are kept. The same cell is replaced in the two `neutral_random_v1_fetch_status*.csv` files. Rebuilds therefore stay clean. |
| Frozen fixture | `tests/frozen_articles_v008.json`: the one withheld headline in the frozen set is replaced the same way. This is the only change to a frozen row, and it is the placeholder only. |
| Build | `scripts/build_site.py` renders the withheld placeholder as the page title. The publisher's article URL is the source link on every item and finding page. See "Source URL slugs". |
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

Outlet URLs repeat the headline words in their path. On 5 Dec 2026 the owner decided: keep the source links on all six rendered MediaWatch article pages. The seven headlines stay withheld in the page text. The publisher's article URL is shown as the source link, as it was before the short-lived override. Slugs therefore remain in the URLs on the live pages and in the data. A later history-rewrite plan, if any, covers the withheld headline text only, not the slugs in those URLs.

The withheld headline *text* is gone from the head tree (0 hits). That is not the same as "no trace". Ten tracked files still carry URL slugs that spell out those headlines (33 lines, counted in the 5 Dec 2026 privacy review): the four `data/*_findings.json` files, `data/sampling/neutral_random_candidates_v1.csv`, `neutral_random_draw_v1.csv`, `neutral_random_v1_fetch_status.csv`, `neutral_random_v1_fetch_status_phase2.csv`, `neutral_random_v1_replacement_attempts.csv`, and `tests/frozen_articles_v008.json`. The same slugs appear in the source-link href on the six live pages. Replacing the slugs in data would break the sampling-lock hashes and needs its own RFC (open item). The review patch `headline-privacy-diff.patch` also holds old slug lines and must never be pasted into a PR body.

## Tests (`tests/test_headline_privacy.py`)

- Every withheld article carries the placeholder in the data, and every placeholder has a sha256 register row (so deleting a register row fails).
- No withheld headline *text* appears, as a windowed hash of normalised text, in any string value in `data/` (URL and fetch-path cells excepted) or in any built file, including URLs and the manifest. This does not claim the slugs are gone; see above.
- Withheld-article URL slugs may appear only in the known sampling/URL cells listed in `tests/headline_slug_allowlist.txt`, and as the source-link href (and matching link text) on the built pages.
- Withheld item pages keep the publisher source link; the headline in the page text stays the placeholder.
- `robots.txt` is exact and every page is noindex.
- A new article headline that matches the risky wording (ages, minors, victims, violent crime, family relationships, schools, sexual offences, deaths, crashes, hospitals) or a hard pattern (13-digit number, phone number, email) fails until a human withholds it or lists its id as reviewed.
- If the gitignored local file with the raw headlines exists, none of the raw *headline text* appears in data, docs, changes, scripts, site, tests (other than that file) or the build (source-link URLs excepted). URL slugs in the ten files above, and now on the six live pages, are a separate exposure the owner has accepted for the links.

## Known limit

Git history still holds the old headline text. History is not rewritten here: that is destructive and breaks SHAs bound to past reviews. A later history-rewrite plan, if any, covers that headline text only. The public repo, the data files and the six live source links still hold the slugs. The owner has accepted the links; whether the repo stays public is a separate decision.

## Follow-up (CHG-MW-022b)

Local follow-up on `dev/chg-mw-022b-headline-privacy-followup`, from `ca7d158`. Not the deploy candidate.

- Wording in this RFC and in `docs/STATUS.md` corrected so "0 hits in the tree" is stated only for the headline text, with the slug exposure listed as an open item.
- Tests: placeholder-to-register check; widened risky-wording regex; slug allowlist test; three previously kept ids plus further reviewed-and-kept ids added to `tests/headline_reviewed_ids.txt`. Borderline ids are kept, not withheld; that remains the owner's call.
- The data-only withheld row's article id, which contained a public official's surname, is renamed to the neutral id `A-N24-KC-2026-09-02-PRIVATE` in the findings file, the balanced-control `article_id`, the frozen fixture and the sha256 register. Sampling CSVs and lock hashes are unchanged.
- Owner decision of 5 Dec 2026: keep the source links on all six rendered pages. The source-link override and its tests were removed. Headlines stay withheld in the page text. Slugs remain in the live URLs and in the data. A history rewrite, if any, covers the headline text only.

## Unchanged

`robots.txt` stays `Disallow: /`. Every page stays noindex. The DEV banner, scores, findings, methodology and `changes/` are untouched.

## Deploy and rollback

Pages deploys from `main` through `pages.yml` (push to `main`, nightly, or manual run). The `github-pages` environment accepts `main` only. The deploy needs the owner's GO naming the exact head SHA, after a privacy check of the diff. Nothing in the workflow removes `changes/`; it is not part of the build output. Rollback: revert the squash commit on `main`, and the Pages run redeploys the previous pages.
