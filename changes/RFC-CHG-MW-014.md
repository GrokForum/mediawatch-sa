# RFC-CHG-MW-014 — E&OE notice on every built page (DEV)

**Status:** This change adds a short errors-and-omissions notice to the footer of every built page. `robots.txt` stays `Disallow: /` and noindex stays on every page. No indexing request. The branch is stacked on RFC-CHG-MW-013, so 013 must merge first or the two must merge together. A merge to `main` is a GitHub Pages deploy and needs a named owner GO for that head.
**Environment:** DEV — branch `dev/chg-mw-014-eoe-notice` created from `7c7765904cb30f047d7e8c670f1996d512514922` (RFC-CHG-MW-013 head on `dev/chg-mw-013-watch-backlink`) on 28 Nov 2026, Africa/Johannesburg.
**Pre-change SHA (rollback base):** `7c7765904cb30f047d7e8c670f1996d512514922` (the RFC-CHG-MW-013 commit; this change is stacked on it).
**Date:** 28 Nov 2026 (Africa/Johannesburg)
**Repo:** https://github.com/GrokForum/mediawatch-sa (PUBLIC). This RFC does not change GitHub Pages settings, DNS, or indexing.

---

## Environment plan

| Env | What it is | Points at production? |
|-----|------------|------------------------|
| DEV | This branch. The footer notice and the test suite can be inspected locally. | No. |
| TEST | Pull-request checks and two plain PASSes on the same head, when a PR exists. | No. |
| PROD | GitHub Pages, deploying from `main` via `.github/workflows/pages.yml`. A merge to `main` is a live publish of the site. | Only after a named owner GO for merge (which is also the deploy GO) on the exact head. |

---

## Goal

Add a short, visible footer notice on every page built by `scripts/build_site.py` `page()` stating that bias assessments are errors and omissions excepted, are subject to the source data, that the methodology is published, and that confirmed errors will be retracted when reported. The owner asked for this wording on each watcher site.

## What changes (exact files)

| File | Change |
|------|--------|
| `scripts/build_site.py` | In `page()`, after the Watch-network footer paragraph, append one notice paragraph: `<abbr title="Errors and omissions excepted">E&amp;OE</abbr>. Bias assessments are subject to the source data. Our methodology is <a href="{up}method/index.html">published</a>. Report errors to privacy@grokforum.site; confirmed errors will be retracted.` The methodology link text is `published`. The href uses the same relative `{up}method/index.html` path as the existing Method nav link (the builder writes `method/index.html`). The contact address is plain text, not a `mailto:`, because a site-wide footer `mailto:` would appear on writer pages that must stay free of `mailto:` and telephone patterns. The corrections and privacy pages already use `mailto:privacy@grokforum.site` in their body, and that is unchanged. |
| `tests/test_site.py` | Add `test_eoe_notice_on_every_page`. It walks every built `*.html` page and asserts the accessible E&OE expansion, the notice wording, the `published` link (and that the resolved target exists and is the built `method/index.html`), the `privacy@grokforum.site` address, the `noindex, nofollow` robots meta, and the visible draft banner. It also checks that `robots.txt` still has `Disallow: /`. |
| `changes/RFC-CHG-MW-014.md` | This record. |
| `docs/STATUS.md` | Change-log row for this RFC. |

## What stays

- The RFC-CHG-MW-013 Watch-network footer link, its markup, and its test are unchanged.
- `robots.txt` (`User-agent: *` / `Disallow: /`), the `noindex, nofollow` robots meta, and the draft banner copy are unchanged.
- The reserved repo-root `index.html` and `CNAME` are unchanged (`test_live_placeholder_untouched` still requires they match `0280f59`).
- No custom `404.html` is added.
- Methodology, collectors, findings, publications, workflows, DNS, and Pages settings are unchanged.
- Existing footer content (publisher line, build stamp, privacy link, Watch-network link) stays; the new paragraph is appended after it.
- `mailto:privacy@grokforum.site` on the corrections and privacy pages stays as it is.

## Seen, not touched (out of scope)

- The RFC-CHG-MW-013 branch and its commit. This work is on a separate branch stacked on that commit.
- Other open branches and pull requests.
- Indexing policy. This change must not reopen indexing.
- A generated custom 404 page.
- Adding `mailto:` to the shared footer.

## Risk

Low. The change is one footer paragraph on pages already built by `page()`, plus a test. The contact address is the existing role address, in plain text. The main risk is that a merge to `main` is a live GitHub Pages publish, so a wording error would go live until reverted. Because this branch is stacked on RFC-CHG-MW-013, a merge of 014 without 013 is not possible as a fast-forward; 013 must merge first, or the two must merge together. Rollback of 014 alone, if 014 was merged as its own commit or squash on top of 013, leaves the 013 back-link in place. If 013 and 014 are squash-merged as one commit onto `main`, reverting that squash removes both. Rollback is git, and Pages republishes the previous chrome after the revert. Indexing stays off.

## Success

- Every built HTML page contains the E&OE notice (with the accessible expansion), the `published` link to the built method page, and the `privacy@grokforum.site` address.
- Every built HTML page still has `<meta name="robots" content="noindex, nofollow">` and the visible draft banner. `robots.txt` still has `Disallow: /`.
- The RFC-CHG-MW-013 Watch-network footer link is still present.
- Repo-root `index.html` and `CNAME` are unchanged versus `0280f59`.
- `uv run -q --no-project --with-requirements requirements.txt python -m pytest -q` passes in the development checkout (the gitignored denylist and `data/fetched_articles/` may be present for that run as local copies and are never committed).
- The same command in a clean clone passes, with the expected skips where those local files are absent.
- review_kit is clean, or findings are explained.
- The new commits contain no denylist term and no role-word violations.

## Tests

`uv run -q --no-project --with-requirements requirements.txt python -m pytest -q`

Recorded on 28 Nov 2026 (Africa/Johannesburg), pytest 9.2.0:

- Development checkout (gitignored denylist present; `data/fetched_articles/` present as a local copy for the run only, never staged): **105 passed** in 30.41s.
- Clean clone (those local files absent): **102 passed, 3 skipped** in 6.68s. The three skips are the denylist tests and the fetched-article test, as expected.

## Rollback

Before merge: drop the branch `dev/chg-mw-014-eoe-notice`, or revert the commit(s) on it. That returns the tree to rollback base `7c7765904cb30f047d7e8c670f1996d512514922` (the RFC-CHG-MW-013 commit) and leaves 013 in place. After merge, if 014 landed as its own merge or squash on top of 013: revert that 014 merge or squash; Pages will republish, and the 013 back-link stays. If 013 and 014 were squash-merged as one commit onto `main`, revert that squash (this also removes 013). Forward-only: no rebase, amend, or force. Never on `main`.

## Sign-off

Sign-off is by someone other than the author (Reviewer A, critic reviewer). Both must give a plain PASS on the same head. Owner GO naming the exact head is required before merge. Because a merge to `main` publishes the site through Pages, that GO must be a merge-and-deploy GO. RFC-CHG-MW-013 must already be on `main`, or this head (which includes 013) must be merged as a whole. This RFC does not itself authorise a merge, push, or deploy.
