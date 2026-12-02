# RFC-CHG-MW-018 — GoatCounter no-JS traffic pixel and official no-JS SVG badge (DEV)

**Status:** DRAFT — not implemented, not reviewed, not merged, not deployed.
**Environment:** DEV — branch `rfc/CHG-MW-018`. This RFC is for later DEV work. Placing the pixel or the visible counter on the live site (mediawatch.grokforum.site) is PROD and will need CAB plus a quoted owner GO later. This RFC does not write a CAB and does not ask the owner for a GO.
**Pre-change SHA (rollback base):** `be8dbb532442bf9f5934102b9029fc08933e67ee` (`main` of GrokForum/mediawatch-sa as of 2 Dec 2026, Africa/Johannesburg; CHG-MW-017 @twatterbaas News24 finding, squash of PR #17). `RFC-CHG-MW-SEC-02` (fleet CSP meta, squash of PR #18) is already on this `main` as `8218b8c`.
**Date:** 24 Nov 2026 (Africa/Johannesburg); refreshed 29 Nov 2026, again later that day (t873), 30 Nov 2026, and 2 Dec 2026.
**Repo:** https://github.com/GrokForum/mediawatch-sa (PUBLIC). Live host (unchanged by this RFC): https://mediawatch.grokforum.site/

**Why 018:** the 24/27 Nov draft used **CHG-MW-012**, and the 29/30 Nov GoatCounter draft used **CHG-MW-017** on local branch `rfc/CHG-MW-017`. By 2 Dec 2026 `main` has taken CHG-MW-012 (inclusion-tests / ombud findings), 013 (watch back-link), 014 (E&OE notice), 016 (stay-list outlets), **CHG-MW-SEC-02** (CSP meta on every built page, squash of PR #18), and **CHG-MW-017** (@twatterbaas News24 finding, squash of PR #17). CHG-MW-015 remains reserved on the local branch `dev/chg-mw-015-park-outlets`. The next free id is **CHG-MW-018**.

The live site is **DRAFT, not indexed** (`noindex` on the current root stub, `noindex, nofollow` on generated pages, and `robots.txt` `Disallow: /`). This RFC must not change that. The host currently serves the repo-root "Coming soon" stub as `index.html`.

**Revised 27 Nov 2026 (Africa/Johannesburg), local only, not pushed:** the owner named site code `grokforum` (pixel only).

**Revised 29 Nov 2026 (Africa/Johannesburg), local only, not pushed:** rebased onto current `main` `cda9cd38`; renumbered off the 012–016 clash; recorded that the account is verified and was tested (test path `/cavus-test`, to be purged before go-live); pixel and visible counter go on the **index page only**, with path `p=/mediawatch/`; visible line is `visits nnn` from the public counter (t870u, t871u). This is not a CAB and not a live-pixel GO. DEV builds must not point at the production GoatCounter site until that is explicitly agreed. Reviews, CAB and a quoted PROD GO are still required before any live pixel or visible counter. Turning on "Allow adding visitor counts on your website" is an owner GO step at go-live.

**Revised 29 Nov 2026, later the same day (Africa/Johannesburg), local only, not pushed (t873; reviewer follow-up):** the visible counter is GoatCounter's official no-JS `.svg` badge via a plain `<img>`, with GoatCounter's own wording ("Views for this page"); t871u's `visits nnn` line and any JSON fetch are dropped. "No JavaScript is used" stays true. Exact CSP is `img-src` plus `https://grokforum.goatcounter.com` only (no `script-src`, `connect-src`, or `frame-src`). Purging `/cavus-test` is an owner GO step at go-live, like the public-counter setting. The privacy or method page must say the visible badge is fetched from GoatCounter on each home-page view. The badge must not be published until the public-counter setting is on (the image cannot hide a 403). Jekyll/Pages exposure is recorded below, and is fixed in this branch where a `_config.yml` exclude is the safe fix.

**Revised 30 Nov 2026 (Africa/Johannesburg), local only, not pushed:** the owner confirmed that `privacy@grokforum.site` may be published as the contact on every watch site, so a privacy or method page (and the footer) may name it. Rollback must remove the visible badge if GoatCounter's "Allow adding visitor counts on your website" setting is ever turned off.

**Revised 2 Dec 2026 (Africa/Johannesburg), local only, not pushed:** cut a fresh branch `rfc/CHG-MW-018` from current `main` `be8dbb53`; renumbered off the CHG-MW-017 clash (News24 finding now on `main`). The stale claim that no CSP meta is added, and that adding a CSP is out of scope, is removed. `RFC-CHG-MW-SEC-02` already ships `default-src 'none'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'` in `scripts/build_site.py`, pinned in `tests/test_site.py`. Implementation must widen `img-src` to `img-src 'self' https://grokforum.goatcounter.com` in both files. The repo-root "Coming soon" stub still uses an inline `<style>` and must not receive `style-src 'self'` unless that style is first extracted; if the generated index later becomes the host root, that page already uses `assets/style.css`, so `style-src 'self'` stays correct and that generated home page is the one that carries the pixel, the badge, and the widened `img-src` (same `p=/mediawatch/`). Privacy contact remains `privacy@grokforum.site`. This is still not a CAB and not a live-pixel GO.

## Goal

Add a cookie-free, JavaScript-free GoatCounter traffic pixel to the MediaWatch **home page only**, show the discreet official "Views for this page" SVG badge in or next to the footer on that same page, and replace the privacy-page sentence that currently says the site uses "no analytics" with an accurate description of this counter (including that the visible badge is fetched from GoatCounter on each home-page view). Use the shared `grokforum` account and endpoint `https://grokforum.goatcounter.com/count`. No `count.js`, no JSON fetch, and no JavaScript. `RFC-CHG-MW-SEC-02` already ships this Content-Security-Policy on every page produced by `scripts/build_site.py`, pinned in `tests/test_site.py`: `default-src 'none'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'`. Implementation **must** widen `img-src` to `img-src 'self' https://grokforum.goatcounter.com` in both `scripts/build_site.py` and `tests/test_site.py`. Do not add `script-src`, `connect-src`, or `frame-src` for GoatCounter, and do not add `'unsafe-inline'` to `style-src`. The repo-root "Coming soon" stub is a separate file: it uses an inline `<style>` and currently has no CSP meta. Do not apply `style-src 'self'` to that stub unless its inline style is first extracted to a same-origin stylesheet. If a later publish makes the generated index the host root, that generated page already uses `assets/style.css`, so `style-src 'self'` stays correct; that generated home page is then the one that must carry the pixel, the badge, and the widened `img-src` (same `p=/mediawatch/`). Do not count the stub and the generated index as two paths.

## Official GoatCounter docs verified (24 Nov 2026, rechecked 29 Nov 2026)

Sources opened, not from memory:

- Pixel (no JavaScript): https://www.goatcounter.com/help/pixel
- Visitor counter (public count, SVG/HTML/PNG/JSON): https://www.goatcounter.com/help/visitor-counter
- Getting started (default is JavaScript): https://www.goatcounter.com/help
- Product / pricing: https://www.goatcounter.com/
- Privacy policy (8 June 2025): https://www.goatcounter.com/privacy
- GDPR notes: https://www.goatcounter.com/help/gdpr
- API sites (one account, many sites): https://www.goatcounter.com/help/api

### Markup (owner constraint: pixel only, no `count.js`)

Official no-JS tracker: a 1×1 GIF from `GET https://MYCODE.goatcounter.com/count`, for example:

```html
<img src="https://grokforum.goatcounter.com/count?p=/SITE-SLUG/" alt="">
```

The `p` query is the page path and must be set in the HTML source (the official pixel page says this explicitly). This RFC sets one path per site, `p=/<site-slug>/`, so the six sites can be told apart in the single `grokforum` GoatCounter account (owner decision 29 Nov 2026, t870u). Optional documented query keys (`t` title, `r` referrer, `s` screen size, `q` campaign, `e` event, `b` bot flag, `rnd` cache buster) are **not** required: the sites send `Referrer-Policy: no-referrer`, and screen size would need script. The distinguishing site slug is in the path.

A Content-Security-Policy already exists on every built page (`RFC-CHG-MW-SEC-02`). It must allow both the count pixel and the official SVG badge as images from the GoatCounter origin. **Exact CSP rule:** widen `img-src` from `img-src 'self'` to `img-src 'self' https://grokforum.goatcounter.com` only. Do **not** add `script-src`, `connect-src`, or `frame-src` for GoatCounter, and do not add `'unsafe-inline'` to `style-src`. The full CSP string, with that origin added to `img-src`, is given in Scope.

### Discrepancy with "image pixel, no script"

Official getting-started documents a JavaScript snippet (`count.js` from `gc.zgo.at`) as the default integration, and shows the pixel inside `<noscript>` only as a fallback when the script is also present. Official docs also fully document a standalone no-JS image pixel and a no-JS visitor-counter SVG, PNG, or HTML widget. This RFC follows the owner decision of 29 Nov 2026 (t873): **no GoatCounter script, no `gc.zgo.at`, no `count.js`, no JSON fetch, and no JavaScript at all for this feature.** "No JavaScript is used" (or the site's equivalent wording) stays true.

### One account, several sites

One GoatCounter.com account covers all six watch sites, with the owner-named site code `grokforum` and endpoint `https://grokforum.goatcounter.com/count`. Separate per-site codes, if wanted later, need their own named change. Because the six sites share one code, each site's pixel uses `p=/<site-slug>/` rather than a bare `p=/`.

### Account status (29 Nov 2026)

The `grokforum` account exists, is verified, and was tested on 29 Nov 2026 (Africa/Johannesburg) with a test hit to path `/cavus-test`. Purging that test path from the GoatCounter site, so it does not pollute the public counts, is an **owner GO step at go-live**, like turning on "Allow adding visitor counts on your website". This RFC does not take that step. This is not a CAB and not a GO to put the pixel or the visible badge on a live host. DEV builds must not point at the production GoatCounter site until that is explicitly agreed.

### Free plan

GoatCounter.com "is currently offered for free for reasonable public usage" (personal sites and small-to-medium use; not millions of pageviews a day). Donations are optional. Paying is **out of scope** and needs a later owner GO. The only contact named in the account and in these pages is `privacy@grokforum.site`. Never put the owner's personal mailbox in an RFC, the repo, or the GoatCounter account form.

### What the pixel causes GoatCounter to store (privacy / POPIA)

From the official privacy policy:

- No cookies, localStorage, or other storage in the visitor's browser.
- No IP address or full User-Agent stored in the database; those headers are used to derive aggregates (browser name/version, OS, country-level location, language).
- Counts are stored in separate aggregate tables per day or hour, not as a joinable person profile.
- To count repeat visits, site name + IP + User-Agent is held **in memory for up to 8 hours** and mapped to a random id; that mapping is not written to the database unless "collect individual pageviews" is on.
- "Collect individual pageviews" is **disabled by default** and must stay off.
- Hosted data is on Hetzner servers in Finland and Germany; the service is operated from Ireland. That is a cross-border transfer and must be disclosed on the privacy note.
- Sites may disable collecting some aggregates (for example screen size, which this pixel will not send anyway).

Account-side cookies (login / flash messages) apply only to people who sign in to GoatCounter.com, not to watch-site visitors.

### Visible official SVG badge (owner decision 29 Nov 2026, t873, which replaces the `visits nnn` wording in t871u)

On the same main page only, show GoatCounter's official no-JS counter **SVG badge**, with GoatCounter's own wording ("Views for this page"). Place it small and low-contrast, in the footer or next to it. `no_branding=1` and the documented `style=` query may be used to keep it discreet (official default size is 200×80, or 200×60 with `no_branding`). Do not pass `start` or `end` (those would make a per-period count).

Use a plain `<img>` pointing at the `.svg` URL. Do **not** use the official HTML widget (typically an iframe, which would need `frame-src`), and do not use `.png` or `.json`. There is no JSON fetch and no JavaScript.

Example markup (the path must be exactly the pixel `p=` value, including the leading `/`):

```html
<img src="https://grokforum.goatcounter.com/counter//mediawatch/.svg?no_branding=1" alt="Views for this page">
```

So `p=/mediawatch/` becomes `/counter//mediawatch/.svg`. A trailing-slash mismatch can 404. Official docs: https://www.goatcounter.com/help/visitor-counter (rechecked 29 Nov 2026). Official responses may be cached for up to four hours.

The setting **"Allow adding visitor counts on your website"** defaults to off, to prevent unintentional leaking of data.

**Go-live ordering** (owner GO steps; this RFC does not take them):

1. Owner GO to turn on "Allow adding visitor counts on your website". The SVG badge is an `<img>` and cannot hide a 403; **do not publish the visible badge until this setting is on**.
2. Owner GO to purge the `/cavus-test` test path from the GoatCounter site, so it does not pollute the public counts.
3. CAB plus a quoted PROD GO to place the pixel and the visible badge on the live host.

The home page ships the pixel and the badge together, so neither is published until steps 1 and 3 are done.

**CSP (exact, generated pages):** `default-src 'none'; style-src 'self'; img-src 'self' https://grokforum.goatcounter.com; base-uri 'none'; form-action 'none'`. Adding `https://grokforum.goatcounter.com` to `img-src` covers both `/count` (pixel) and `/counter/…` (SVG badge). No `script-src`, `connect-src`, or `frame-src` is added for GoatCounter. The repo-root stub is handled in Scope: do not put this `style-src 'self'` policy on the stub while it still has an inline `<style>`.

The privacy page (or, where the site has no privacy page, the method page) must say that the visible badge is fetched from GoatCounter on each home-page view.

Per-page counters on sub-pages are out of scope. Add them later only if the counts show a sub-page is popular, under a new RFC (t870u).



## GoatCounter site code and path

Owner-named site code (27 Nov 2026, Africa/Johannesburg): `grokforum`. Endpoint: `https://grokforum.goatcounter.com/count`.

This site's slug is `mediawatch`. The only tracking path is:

`https://grokforum.goatcounter.com/count?p=/mediawatch/`

The matching public-counter URL is:

`https://grokforum.goatcounter.com/counter//mediawatch/.svg?no_branding=1`

Do **not** put a pixel or a visible badge on `/privacy/`, `/method/`, `404` pages, or any other generated sub-page.

If the host still serves the repo-root "Coming soon" stub, that stub **is** the home page and receives the pixel and the official SVG badge. If a later publish switches the host to the generated `_site` index, that generated home page is the one that must carry them (same `p=/mediawatch/`). Do not count both as separate paths.

## Scope — files that change (DEV)

| Path | Change |
|---|---|
| `scripts/build_site.py` | Widen the `RFC-CHG-MW-SEC-02` CSP in this generator from `img-src 'self'` to `img-src 'self' https://grokforum.goatcounter.com`. The exact tag on every built page must be `default-src 'none'; style-src 'self'; img-src 'self' https://grokforum.goatcounter.com; base-uri 'none'; form-action 'none'`. Keep `style-src 'self'` (generated pages use `assets/style.css`). Do not add `script-src`, `connect-src`, or `frame-src`, and do not add `'unsafe-inline'` to `style-src`. In the home-page output only, add the no-JS pixel with `p=/mediawatch/` and the official SVG badge as a plain `<img src="https://grokforum.goatcounter.com/counter//mediawatch/.svg?no_branding=1" alt="Views for this page">` (optional discreet `style=`), in or next to the footer. No `count.js`, no `gc.zgo.at`, no JSON fetch, no script. Do not add the pixel or the badge to other `page()` / `write()` outputs. In the `privacy` HTML, replace "The site uses no cookies, no analytics and no trackers." with an accurate visitor section: no cookies on visitors; this image pixel and official SVG badge are used on the home page only; the visible badge is fetched from GoatCounter on each home-page view; aggregates (browser, OS, country-level location, language, path counts); no IP in the GoatCounter database; 8-hour in-memory IP/User-Agent; individual pageviews off; public-counter setting used to display the badge; hosting in Finland and Germany, operator in Ireland; still no accounts, forms, or scripts; noindex / `Disallow: /` stay until a separate indexing decision. Contact remains `privacy@grokforum.site`. |
| `index.html` (repo-root stub) | While the host still serves this stub as the home page, add the same no-JS pixel with `p=/mediawatch/` and the official SVG badge, so the current "Coming soon" homepage is counted. Do not add `count.js` or any script. Leave its `noindex` meta. The stub currently has an inline `<style>` in `<head>` and no CSP meta. Do **not** add the generated-page CSP (`style-src 'self'`) to this stub while that inline style remains; the policy would block the stub's typography. If the inline style is first extracted to a same-origin stylesheet, the same CSP as the generated pages (with the widened `img-src`) may then be added. If a later publish makes the generated index the host root, that generated home page (already styled with `assets/style.css`, so `style-src 'self'` is correct) is the one that must carry the pixel, the badge, and the widened `img-src` (still `p=/mediawatch/`). Do not count the stub and the generated index as two paths. |
| `tests/test_site.py` | Update the pinned CSP string from `img-src 'self'` to `img-src 'self' https://grokforum.goatcounter.com` (the rest of the `RFC-CHG-MW-SEC-02` policy stays). Update any assertion that the privacy page says "no analytics" / "no trackers". Require the pixel and official SVG badge on the home page (stub and/or generated index, one path `p=/mediawatch/`), forbid them on other generated HTML pages, forbid a GoatCounter `count.js` script, require the privacy page to say the visible badge is fetched from GoatCounter on each home-page view, and keep the existing privacy-email and noindex checks. The allowed email remains only `privacy@grokforum.site`. |
| `changes/RFC-CHG-MW-018.md` | This RFC. |
| `docs/STATUS.md` | Implementation row when the code change is made. |

## What stays

- Root stub `noindex`, generated `noindex, nofollow`, and `robots.txt` `Disallow: /`.
- DRAFT / pilot wording, findings, method, corrections flow, and the rest of the privacy page.
- The `RFC-CHG-MW-SEC-02` CSP remains on generated pages, with only `img-src` widened as above. The root stub's inline `<style>` is left in place and is not brought under `style-src 'self'` unless that style is first extracted to a same-origin stylesheet.
- `Referrer-Policy: no-referrer` on generated pages.
- Role contact `privacy@grokforum.site` only. The test that fails on any other email stays.

## Out of scope

Implementation in this draft; review or merge; paying for GoatCounter; the go-live owner GOs in the ordering section above (public-counter setting, `/cavus-test` purge, CAB + PROD GO); DNS; live HTML edits; changing robots or indexing; adding `'unsafe-inline'` to `style-src` or otherwise loosening the `RFC-CHG-MW-SEC-02` policy except for the required `img-src` widening; per-page counters on sub-pages (new RFC later, only if a sub-page is popular); CHG-MW-015 parked-outlets work.

## POPIA / privacy

Same processing as the shared docs section. The public counter, once enabled, exposes the cumulative visit total for `p=/mediawatch/`. The generated privacy page must not keep the "no analytics and no trackers" claim after the pixel is added. Leave individual pageviews off. popia-review on the built `_site` and the stub before publish.

Owner decision, 30 Nov 2026 (Africa/Johannesburg): `privacy@grokforum.site` may be published as the contact on every watch site. Naming it on a privacy page, a method page, or in the footer is intended and allowed. It remains the only email these pages may name. Never publish the owner's personal mailbox, or any key, token, or account id.

## robots / noindex

Unchanged. The site stays noindex with `Disallow: /`. The pixel still fires for human visitors and may be requested by crawlers (official bot-count caveat).

## Success proof (DEV)

- `tests/test_site.py` (and the usual build) pass.
- The live home page (the stub while it is served, and the generated index if that becomes the host root) has one GoatCounter count `<img>` with `p=/mediawatch/` and one official SVG badge `<img>` (`/counter//mediawatch/.svg`, optional `no_branding=1` / discreet `style=`), no `count.js`, and no script. Generated pages use exactly `default-src 'none'; style-src 'self'; img-src 'self' https://grokforum.goatcounter.com; base-uri 'none'; form-action 'none'`. While the repo-root stub remains the host root, it may carry the pixel and badge without that `style-src 'self'` policy unless its inline `<style>` has been extracted.
- Other generated HTML pages (privacy, method, and any 404) have **no** count pixel and **no** visible badge.
- Privacy page describes this home-page counter and states that the visible badge is fetched from GoatCounter on each home-page view; noindex and `Disallow: /` unchanged.
- No secrets or personal mailbox in the diff; only `privacy@grokforum.site`. The public site code `grokforum` may appear.
- popia-review: PASS.

## Rollback

Rollback is git. Do not make `.bkp` files.

- Before merge: close the branch or pull request; `main` is unchanged.
- After merge, before publish: revert the merge commit on the code repo.
- After a PROD publish (only once CAB and a quoted owner GO exist): revert the publish commit to the pre-change SHA recorded above, or to the revert of the implementation commit, and republish that tree.

- If the GoatCounter setting "Allow adding visitor counts on your website" is ever turned off after the badge is live, rollback must remove the visible badge from the published home page and republish. Git remains the mechanism (revert to the pre-change SHA, or a forward commit that drops the badge `<img>`). The badge is an `<img>` and cannot hide a 403. A full rollback of this RFC also removes the count pixel, which this change ships together with the badge.

Success of a later rollback drill belongs in a CAB, which this RFC does not write.

## Seen, not touched

Unrelated dead code, CHG-MW-015 parked-outlets work, findings, DRAFT / pilot wording, and indexing are left alone. This RFC does not change robots.txt or `noindex` / `index` metas. It does not turn on the public-counter setting, and it does not put keys, tokens, account ids, or any personal mailbox in the tree.


## Pages / Jekyll exposure (checked 29 Nov 2026)

mediawatch-sa is the GitHub Pages source (legacy Jekyll). `_config.yml` already excludes `data/`, `docs/`, `changes/`, `scripts/`, `tests/`, `plan.md`, and `README.md`. There is no `.nojekyll`. This RFC file is `changes/RFC-CHG-MW-018.md` and is already covered by `changes/`. `docs/STATUS.md` is already covered by `docs/`. No `_config.yml` change in this branch.

## Approval

| Role | Name | Commit approved | Date | Result |
|---|---|---|---|---|
| Author | (DEV implementation, later) | | | |
| Reviewer | | | | |
| Second reviewer | | | | |
