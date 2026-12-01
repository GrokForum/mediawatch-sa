# RFC-CHG-MW-017 — Add the @twatterbaas finding (News24 / Pieter du Toit, kykNET *In Gesprek*) (DEV)

**Status:** This change adds one purposive News24 register finding on the 5 May 2025 kykNET *In Gesprek* appearance. It is local only until the owner names the exact head for a push or a PR. `robots.txt` stays `Disallow: /` and noindex stays on every page. No indexing request. A merge to `main` is a GitHub Pages deploy and needs a named owner GO for that head.
**Environment:** DEV — branch `dev/chg-mw-017-twatterbaas-finding` created from `origin/main` `83d76824917c9f046238615969749bd5f41e3660` on 1 December 2026, Africa/Johannesburg. Forward-only: no rebase, amend, or force.
**Pre-change SHA (rollback base):** `83d76824917c9f046238615969749bd5f41e3660` (`origin/main` at branch creation)
**Date:** 1 December 2026 (Africa/Johannesburg)
**Repo:** https://github.com/GrokForum/mediawatch-sa (PUBLIC). This RFC does not change GitHub Pages settings, DNS, or indexing.
**Contact:** privacy@grokforum.site

---

## Environment plan

| Env | What it is | Points at production? |
|-----|------------|------------------------|
| DEV | This branch. The new finding, article row, RFC and STATUS row can be inspected locally, including a local site build. | No. |
| TEST | Pull-request checks and two plain PASSes on the same head, when a PR exists. | No. |
| PROD | GitHub Pages, deploying from `main` via `.github/workflows/pages.yml`. A merge to `main` is a live publish of the site. | Only after a named owner GO for merge (which is also the deploy GO) on the exact head. |

---

## Goal

Record a single-episode, purposive finding: on 5 May 2025, on kykNET's *In Gesprek*, Pieter du Toit of News24 held up a graph from a @twatterbaas post and said there was no source — “zero” — and that it was disinformation. The wording is **Established** from contemporaneous attribution in Nuusweek (named, no link), not **Proven** (no official transcript or unedited official recording).

The locked `neutral_random_v1` sample is unchanged. This row is `sample_frame: purposive` and is not part of that draw.

## What changes (exact files)

| File | Change |
|------|--------|
| `data/news24_pilot_findings.json` | One purposive article (`A-N24-2017-08-06-WHITES`, the free 6 August 2017 City Press/News24 piece “We're running out of whites”) and one finding (`F-N24-PDT-TB-01`: actor `@twatterbaas`, AGAINST, `loaded_label`, weight 1.5, fact label Established). File-level `updated_at_sast` set to 1 December 2026, 23:16 Africa/Johannesburg. |
| `data/news24_pilot_findings.csv` | The same new finding row, so the CSV stays in parity with the JSON. Historical rows are untouched. |
| `changes/RFC-CHG-MW-017.md` | This record. |
| `docs/STATUS.md` | Change-log row for this RFC. |
| `changes/RFC-CHG-MW-009.md` | The News24 actor-rollup line is updated so it still matches the live site rollup (`test_rfc_009_actor_counts_match_site_rollup`). `@twatterbaas n=1 findings-only` is inserted in sort order. Other outlets in that RFC are unchanged. |

## What stays

- The locked v1 and phase-2 samples, frozen historical scores, schema, builders, tests, `data/people.csv` (Pieter du Toit is already listed), and all other findings files.
- `robots.txt` (`User-agent: *` / `Disallow: /`), the `noindex, nofollow` robots meta, and the draft banner copy.
- The reserved repo-root `index.html` and `CNAME`.
- Generated `_site/` pages are not committed (the builder output remains gitignored). A local build is only for verification.

## POPIA and public-file rules

- The account is referred to only as **@twatterbaas**. This change does not name, describe, or link to the person who operates it.
- News24, The Citizen and Nuusweek published the account holder's identity; they are named in this record without links, and those pages are not used as the finding source.
- Ontlaer and IOL are not included in any list of outlets that named the holder.
- The finding's required source URL is the free 2017 City Press/News24 article, which does not identify the operator. Nuusweek is cited by outlet, date, author and title only.
- Journalists and other public figures are named only in public roles.
- Privacy contact: privacy@grokforum.site.

The dispute over whether identifying a previously pseudonymous account operator is doxxing is **Disputed**. This register entry does not take a side and does not point readers to identifying pages.

## Labels recorded with the finding (summary)

1. **Established:** the 5 May 2025 on-air wording, as attributed by Nuusweek.
2. **Proven:** News24 still hosts, for free, the 6 August 2017 article, which cites Stats SA in the text.
3. **Established:** that article published a Graphics24 chart, “SA's population: 1910-2016,” credited “Source: Stats SA,” with 2016 end-points matching official mid-year estimates (Nuusweek print, and the Internet Archive's own copy of the image; walk of 1 December 2026, evening). **Established:** the live image file is missing (HTTP 404 as of 30 November 2026, 10:07 Africa/Johannesburg); the HTML embed remains; no editorial update notice. **Established:** the file stopped loading between 9 November 2020 and 10 June 2022, years before the 2025 events. **Not established:** why the file is missing, or who if anyone removed it. A removal in response to the 2025 controversy is **Not established** and the archive record runs against it.
4. **Established:** the graph Nuusweek reproduced from the X post is not the same artwork (later restyled chart to 2019, slogan and growth rates, no source line; some 2019 figures do not match Stats SA 2019). **Not established:** that the post copied News24's image file. The same-chart charge is **Disputed**; the “no source, zero” line is nonetheless weakened if aimed at this kind of population-by-race chart.
5. **Alleged, not Proven:** the original post's caption wording (the post was not retrieved and is said to have been deleted).
6. **Established:** Musk publicly amplified the account. **Not established:** that he amplified this graph post. No Musk finding is coded here.
7. The later meme that juxtaposes the line with the 2017 article is a framing device, not a News24 product; a short excerpt may omit context.

Only five fact labels are used: Proven, Established, Alleged, Disputed, Not established.

## Seen, not touched (out of scope)

- Recoding other News24 findings, changing the v1 window, or opening the coverage gate.
- A second meter row against News24 or against Musk.
- Schema or builder changes.
- Indexing policy. This change must not reopen indexing.
- Other open branches and pull requests.

## Risk

Low to medium. This is one purposive finding plus an article row and docs. It will appear on the News24 scorecard (other-frame findings already do) and introduces `@twatterbaas` as a named actor. It does not change the locked v1 sample size or frozen historical scores. A merge to `main` still triggers a GitHub Pages publish. Indexing stays off.

## Success

- `F-N24-PDT-TB-01` is present in the News24 JSON and CSV, with the fields and labels above, handle only, and the 2017 article as the https source.
- The locked v1 and phase-2 samples and frozen historical scores are unchanged.
- `uv run -q --no-project --with-requirements requirements.txt python -m pytest -q` passes in the development checkout (the gitignored denylist may be present for that run as a local copy and is never committed).
- A local site build succeeds; `robots.txt` remains `Disallow: /`; every built page keeps `noindex, nofollow`.
- review_kit is clean, or findings are explained. Pickaxe against the denylist and the role-name list is 0.
- The new commit contains no denylist term, no role-word violations, and no private evidence files or research-walk paths.

## Tests

`uv run -q --no-project --with-requirements requirements.txt python -m pytest -q`

## Rollback

Before merge: drop the branch `dev/chg-mw-017-twatterbaas-finding`, or revert the commit(s) on it. After merge: revert the merge (or squash) commit on `main`. Either restores the tree at rollback base `83d76824917c9f046238615969749bd5f41e3660`. Forward-only: no rebase, amend, or force. Never on `main`.

## Sign-off

Sign-off is by someone other than the author (Reviewer A, critic reviewer). Both must give a plain PASS on the same head. Owner GO naming the exact head is required before a push or a merge. Because a merge to `main` publishes the site through Pages, a merge GO must be a merge-and-deploy GO. This RFC does not itself authorise a merge, push, or deploy.
