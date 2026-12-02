# RFC-CHG-MW-SEC-02 — Add Content-Security-Policy meta on every built page (DEV)

**Status:** Opened as draft [PR #18](https://github.com/GrokForum/mediawatch-sa/pull/18) on branch `dev/chg-mw-sec-02-csp-meta`. This change adds a Content-Security-Policy `<meta http-equiv>` tag to every page produced by `scripts/build_site.py`. `robots.txt` stays `Disallow: /` and noindex stays on every page. No indexing request. Not merged to `main`. Not deployed.
**Environment:** DEV — branch created from `origin/main` at `83d76824917c9f046238615969749bd5f41e3660` (2 Dec 2026, Africa/Johannesburg).
**Pre-change SHA (rollback base):** `83d76824917c9f046238615969749bd5f41e3660` (`origin/main` at the start of this change).
**Date:** 2 Dec 2026 (Africa/Johannesburg)
**Repo:** https://github.com/GrokForum/mediawatch-sa (PUBLIC). This RFC does not change GitHub Pages settings, DNS, or indexing.

---

## Environment plan

| Env | What it is | Points at production? |
|-----|------------|------------------------|
| DEV | This branch. The generator change and the test suite can be inspected locally. | No. |
| TEST | Not stood up. | — |
| PROD | GitHub Pages, still deploying from `main`. | Only after a later, named deployment with the owner's own GO on the exact head. |

---

## Goal

Close watcher-site security baseline item M-4: MediaWatch pages had no Content-Security-Policy meta, while the other live watcher sites already ship one. Add the same tight policy used on `watch.grokforum.site`, which matches this generator: a same-origin stylesheet, no JavaScript, no external fonts, images, or CDNs.

Exact tag added in the `<head>` of every built page (after the robots meta, before the referrer meta):

```html
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'">
```

`style-src 'self'` is enough because styles come only from `assets/style.css`. `script-src` is omitted so `default-src 'none'` blocks all scripts. `'unsafe-inline'` and `data:` are not used (those appear on TenderWatch, which has inline CSS and data images; MediaWatch does not). `frame-ancestors` is omitted because browsers ignore that directive in a meta tag; GitHub Pages cannot set CSP HTTP headers.

## What changes (exact files)

| File | Change |
|------|--------|
| `scripts/build_site.py` | Insert the CSP meta in `page()`, and record the hard rule in the module docstring. |
| `tests/test_site.py` | New `test_csp_meta_on_every_page`: every built HTML page contains the exact CSP meta in `<head>`; the test fails if the tag is removed. |
| `changes/RFC-CHG-MW-SEC-02.md` | This record. |
| `docs/STATUS.md` | Change-log row for this RFC. |

## What stays

- `robots.txt` (`Disallow: /`), the `noindex, nofollow` robots meta, the E&OE footer, the Watch-network back-link, the referrer meta, and all licence files (`LICENSE`, `LICENSE-DATA`, `COMMERCIAL.md`) are unchanged.
- Root `index.html`, `CNAME`, `_config.yml`, workflows, collectors, methodology, publications, and findings are unchanged.
- No JavaScript is added. `assets/style.css` is unchanged.

## Seen, not touched (out of scope)

- The `docs/STATUS.md` change-log row for CHG-MW-010 still describes draft [PR #11](https://github.com/GrokForum/mediawatch-sa/pull/11) as not merged. That squash (`83d76824`) is already on `main` and is the rollback base of this RFC. This change does not rewrite earlier log rows.
- Host-side baseline items (public cPanel/Webmail, `test.grokforum.site`, SPF `~all`, DMARC `p=none`, missing CAA, `security.txt`, HTTP headers GitHub Pages cannot set) are not MediaWatch site-generator changes.
- The repo-root coming-soon `index.html` (inline CSS placeholder, excluded from the Actions-built site) is left untouched; `test_live_placeholder_untouched` requires it to stay byte-identical to `0280f59`.

## Risk

Low. The policy matches the assets the generator already emits (`<link rel="stylesheet" href="…/assets/style.css">`, no `<script>`, no `<img>`, no external URLs). A typo in the policy could block the stylesheet and unstyle every page; that is caught by reading the exact meta string in the new test and by a local build inspection. GitHub Pages still cannot send a CSP HTTP header, so this is a defence-in-depth meta only.

## Success

- Every built HTML page includes the exact CSP meta above in `<head>`, ahead of `<body>`.
- `robots.txt` is still `User-agent: *` / `Disallow: /`, and every page still has `noindex, nofollow`, the E&OE notice, and the Watch-network back-link.
- The new test fails if the CSP meta is removed from the generator.
- The test suite passes.
- review_kit is clean, or findings are explained.
- Licence files are byte-identical to `origin/main` `83d76824`.

## Tests

`python -m pytest` in a clean checkout with the pinned requirements, plus `python scripts/build_site.py --out /tmp/mw-csp-site` and a check that every built HTML page has the CSP meta and `noindex`.

Recorded on 2 Dec 2026 (Africa/Johannesburg) in the RFC and the pull-request body after the run.

## Rollback

Before merge: drop the branch `dev/chg-mw-sec-02-csp-meta`, or revert the commit(s) on it. After merge: revert the merge (or squash) commit. Either restores `scripts/build_site.py` and `tests/test_site.py` on top of `83d76824917c9f046238615969749bd5f41e3660`. Forward-only: no rebase, amend, or force. Never on `main`.

## Sign-off

Sign-off is by someone other than the author (Reviewer A, critic reviewer). Owner GO naming the head is required before merge or deploy.
