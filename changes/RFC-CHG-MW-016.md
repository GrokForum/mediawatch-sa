# RFC-CHG-MW-016 — Name nine stay-list outlets under R4; close sub-decision L (DEV)

**Status:** This change records the owner's 29 Nov 2026 reversal of RFC-CHG-MW-012 sub-decision L: keep all nine, name them under R4, and drop the removal change. Docs only. `robots.txt` stays `Disallow: /` and noindex stays on every page. No indexing request. A merge to `main` is a GitHub Pages deploy and needs a named owner GO for that head.
**Environment:** DEV — branch `dev/chg-mw-016-r4-owner-named` created from `origin/main` `1b23ea4a7e579bb8142abd7f4d560ca9dfd170ea` on 29 Nov 2026, Africa/Johannesburg. On 29 Nov 2026 `origin/main` `8ad4ac84d55db140699535159af36e567921e00b` (RFC-CHG-MW-013 and 014 squashes) was forward-merged in; no rebase.
**Pre-change SHA (rollback base):** `8ad4ac84d55db140699535159af36e567921e00b` (`origin/main` after the forward merge; the branch was created from `1b23ea4a7e579bb8142abd7f4d560ca9dfd170ea`)
**Date:** 29 Nov 2026 (Africa/Johannesburg)
**Repo:** https://github.com/GrokForum/mediawatch-sa (PUBLIC). This RFC does not change GitHub Pages settings, DNS, or indexing.

---

## Environment plan

| Env | What it is | Points at production? |
|-----|------------|------------------------|
| DEV | This branch. The R4 naming and the close of L can be inspected locally. | No. |
| TEST | Pull-request checks and two plain PASSes on the same head, when a PR exists. | No. |
| PROD | GitHub Pages, deploying from `main` via `.github/workflows/pages.yml`. A merge to `main` is a live publish of the site. This change does not alter site logic or pages. | Only after a named owner GO for merge (which is also the deploy GO) on the exact head. |

---

## Goal

Close RFC-CHG-MW-012 sub-decision L as **keep all; named under R4**. In the owner's words (29 Nov 2026, Africa/Johannesburg): "Keep all 9, name them under R4, drop the removal change."

The nine outlets are: City Press, Rapport, Maroela Media, Moneyweb, GroundUp, BizNews, Daily Investor, EWN, Newsday. They stay on the register. They are owner-named under reach test R4 (decision dated 28 Nov 2026, reversed and closed 29 Nov 2026). RFC-CHG-MW-015, which would have taken them off the public register, was dropped and never pushed.

## What changes (exact files)

| File | Change |
|------|--------|
| `changes/RFC-CHG-MW-012.md` | The reach-test record on `main`. R4 now lists the nine as owner-named. Their stay-list rows read **Passes (R4)**. Sub-decision L is closed: keep all; named under R4. The 29 Nov owner wording is quoted, and RFC-CHG-MW-015 is noted as dropped and never pushed. Mail & Guardian and Newzroom Afrika still pass on R3; the stale "Flag L" tag is removed from those two rows because L is closed. |
| `changes/RFC-CHG-MW-016.md` | This record. |
| `docs/STATUS.md` | Change-log row for this RFC. |

## What stays

- Site logic, builders, tests (except the drift run below), `data/publications.csv` and all findings data are unchanged. The nine remain in the publications file as they already were.
- RFC-CHG-MW-015 is not part of this change. It was never pushed. The local branch `dev/chg-mw-015-park-outlets` at `2b5173880437a830beb4794bc10dd210080f161c` is kept as a record and is not deleted, edited or pushed by this RFC.
- `robots.txt` (`User-agent: *` / `Disallow: /`), the `noindex, nofollow` robots meta, and the draft banner copy are unchanged.
- The reserved repo-root `index.html` and `CNAME` are unchanged.
- RFC-CHG-MW-012 sub-decisions A to D and E to K, and decisions 2 and 4 to 8, stay open.

## Seen, not touched (out of scope)

- Site pages, collectors, methodology, schema and workflows.
- Re-opening or merging RFC-CHG-MW-015.
- Other open branches and pull requests.
- Indexing policy. This change must not reopen indexing.

## Risk

Low. This is a docs record of an owner decision already taken. A merge to `main` still triggers a GitHub Pages publish, but no generated page should change. Indexing stays off.

## Success

- RFC-CHG-MW-012 records the nine as R4 (owner-named), dated decision 2026-11-28, reversed and closed 2026-11-29, with the 29 Nov owner wording quoted, and sub-decision L closed as keep all; named under R4.
- This RFC records that RFC-CHG-MW-015 was dropped and never pushed.
- No site-logic, data or test-code change.
- `uv run -q --no-project --with-requirements requirements.txt python -m pytest -q` passes in the development checkout (the gitignored denylist and `data/fetched_articles/` may be present for that run as local copies and are never committed).
- A local site build succeeds and matches the pre-change page set (no new or dropped publication pages).
- review_kit is clean, or findings are explained.
- The new commit contains no denylist term and no role-word violations.

## Tests

`uv run -q --no-project --with-requirements requirements.txt python -m pytest -q`

Recorded on 29 Nov 2026 (Africa/Johannesburg), pytest 9.2.0:

- Development checkout (gitignored denylist and `data/fetched_articles/` not present in this worktree): **100 passed, 3 skipped** in 6.73s. The three skips are the denylist tests and the fetched-article test, as expected.
- Site build: 348 pages, including publication pages for News24, Daily Investor, Newsday, IOL and EWN. No site-logic change.


## Rollback

Before merge: drop the branch `dev/chg-mw-016-r4-owner-named`, or revert the commit(s) on it. After merge: revert the merge (or squash) commit on `main`. Either restores the tree at rollback base `8ad4ac84d55db140699535159af36e567921e00b`. Forward-only: no rebase, amend, or force. Never on `main`. This rollback does not delete or alter `dev/chg-mw-015-park-outlets`.

## Sign-off

Sign-off is by someone other than the author (Reviewer A, critic reviewer). Both must give a plain PASS on the same head. Owner GO naming the exact head is required before a push or a merge. Because a merge to `main` publishes the site through Pages, a merge GO must be a merge-and-deploy GO. This RFC does not itself authorise a merge, push, or deploy.
