# RFC-CHG-MW-022 — Site-wide data-refresh health line on the generated draft site

**Note on the filename:** `changes/RFC-CHG-MW-022.md` on `main` is the owner-GO'd headline-privacy change (PR #24). This health-line RFC is kept beside it as `changes/RFC-CHG-MW-022-health-line.md` so that record is not overwritten.

**Status:** DRAFT (branch `rfc/CHG-MW-022-health-line`; merge and deploy gated)
**Environment:** DEV — public repository, branch `rfc/CHG-MW-022-health-line`, cut from `origin/main` at `3d296f2e72a62c69fa0d9ff8eb6d0442ce98cb09`. Does not point at a production host, database, mailbox or DNS. The live host still serves the placeholder `index.html`. Merging and any later publish stay gated until a named owner GO on a reviewed head.
**Pre-change SHA:** `3d296f2e72a62c69fa0d9ff8eb6d0442ce98cb09`.
**Date:** 5 Dec 2026 (Africa/Johannesburg)
**Owner ask:** a visible "last updated" health line so readers can see when the site's data last refreshed, and so stale data is obvious when the expected cadence is missed. The time must come from the build or the data, not the deploy clock, in SAST. Indexing stays off. No new trackers.

Rollback is git: leave this branch unmerged, or revert the merge, or check out `3d296f2e72a62c69fa0d9ff8eb6d0442ce98cb09`.

## Goal

Add a health line to every page of the *generated* draft site (`scripts/build_site.py` → `_site/`), using the data date already computed from the findings and items, not the build clock.

## Cadence checked

There is no published register yet (the live domain still shows the coming-soon placeholder) and no scheduled refresh routine for the public site. Some MediaWatch watches are event-based. This RFC therefore does **not** invent a daily or nightly cadence. The line shows the latest data date as a calendar date only (no clock time) and the text "Pilot data; no published refresh cadence yet." The script does not mark the line amber while `data-cadence` is `unset` (a known item: amber cannot trigger until a refresh cadence is set; that is not fixed here). A later change can set a cadence when the register is published.

The repo-root placeholder `index.html` is left unchanged in this PR: it has no register data to date. Merging this branch to `main` triggers the Pages workflow, which builds `_site` and deploys it to the live host, so the live placeholder would be replaced by the generated site.

## Exact files

- `scripts/health_line.py`
- `scripts/build_site.py` — health line under the draft banner; `script-src 'self'`; copy `assets/health-line.js`; record `data_refreshed_sast` and `data_cadence` on the build meta and manifest.
- `site/assets/health-line.js` and `site/assets/style.css`
- `.github/workflows/pages.yml` — allow the exact path `_site/assets/health-line.js` so the health-line script is accepted by the Pages job.
- Tests, this RFC, `docs/STATUS.md`. A test mirrors the workflow allowlist and checks the built `_site` against it.

A publish, if one is later approved, must leave `changes/` in place on this repository (the source and the live tree are the same repo). This RFC does not add a publish path.

## What stays

- Merging to `main` triggers the Pages deploy of the generated site. This PR does not edit the placeholder home page file, CNAME, or robots. Indexing stays off.
- No new tracker. GoatCounter remains the existing home-page pixel and badge only.

## Success

- A generated page shows "Data date:" with the manifest `data_date` as a calendar date only (no clock time), which is not `built_at_sast`. The `<time datetime>` value is that date (`YYYY-MM-DD`).
- `pytest -q` passes, including a check that the built `_site` matches the Pages allowlist (html, css, robots.txt, manifest.json, and `assets/health-line.js`). The placeholder still has no generated CSP and no health-line script.
- Indexing remains off.

## Rollback

Git.

## Sign-off

Merge, and any later publish of the generated site, each require a named owner GO on a reviewed head.

## Follow-up (6 Dec 2026)

Owner ruling: leave the health-line script for now if use stays limited. Visitor-facing wording is: one self-hosted script that only shows how fresh the page is; it makes no network calls and sets no cookies or storage; the date shows without it. Tests fail if a second JS file is added (except CrimeWatch's existing map and daily-sweep scripts), if the script makes network calls or sets cookies or storage, or if the stamped date is not visible as plain text with JS off. A later RFC will describe a server-side heartbeat that can retire the script.


## Follow-up (6 Dec 2026, wording typo)

The privacy sentence had a double period after "without it". It now uses a single period. Tests fail if the typo returns.

## Follow-up (6 Dec 2026, script pin)

Tests now pin the sha256 of `health-line.js` (`13b0de885e0c6d225c07789da19987e960b9334fb62203344ffebf167d85c7e4`) so any change to the script fails the tests.
The RFC now states that merging to `main` triggers the Pages deploy of the generated site.


## Follow-up (6 Dec 2026, date-only line and exact script path)

The Pages allowlist now names the exact path `_site/assets/health-line.js`. A glob of `assets/*.js` in `find -path` also matched nested and hidden `.js` files. Tests mirror that exact path and fail if a nested or hidden `.js` file would be accepted.

The visible health line now reads "Data date:" plus the calendar date (for example "Data date: 20 November 2026"), with no clock time, because the source value is a date only. The `<time datetime>` attribute is that same date (`YYYY-MM-DD`), not midnight SAST.

Amber cannot trigger while the refresh cadence is unset. That is a known item, not fixed here.
