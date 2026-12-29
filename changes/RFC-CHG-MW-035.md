# CHG-MW-035 — Wave 2 shared groundwork: sitemap.xml, llms.txt, manifest keys and geography note

**Status:** DRAFT. Local branch only. Needs an independent review and the owner's GO naming the exact head before any push, pull request or merge.
**Environment:** DEV. The static-site generator, the Pages workflow allowlist, tests and documentation only. Does not point at a production host, database, mailbox or DNS. Merging to `main` would trigger the Pages deploy of the generated site, so the merge is gated on the owner's GO.
**Pre-change SHA (rollback base):** `7e364897731a4b68e498d1424509bb28bd811ede` (`origin/main` when this change started, 20 Dec 2026, Africa/Johannesburg).
**Branch:** `dev/chg-mw-035-wave2-shared-groundwork`.
**Date:** 20 Dec 2026 (Africa/Johannesburg)
**Owner approval:** owner GO t1357u and the owner's "GO all 7" of 20 Dec 2026 for the Watch sites shared groundwork. This record does not itself authorise a push, pull request, merge or deploy.

## Summary

The site builder now writes two files at the site root: `/sitemap.xml` (Sitemap 0.9, every public HTML page) and `/llms.txt` (a short plain-text guide for readers and AI agents, marked DRAFT and not indexed). `manifest.json` gains the RFC-WD-006 minimum keys and records that geography is optional for MediaWatch SA (`exempt_optional`). Indexing stays off: `robots.txt` stays `Disallow: /`, every page keeps `noindex, nofollow` and the visible DRAFT banner, and `changes/` is untouched.

## Reason

The Watch directory's shared groundwork (Wave 1, merged and tagged `geo-v1.0.0`) asks each watch site, in Wave 2, to publish a builder-generated `sitemap.xml` and `llms.txt`, to publish a manifest with the RFC-WD-006 minimum keys, and to adopt the shared geography key or record a reviewed exemption. Owner GO t1357u allows `sitemap.xml` and `llms.txt` while `noindex` stays on, which adjusts the earlier RFC-WD-006 rule that kept both files off while `indexable` is false.

## Change

1. **`scripts/build_site.py`: `/sitemap.xml`.** After the HTML pages are written, the builder lists every built `*.html` file, maps `index.html` to `/` and `x/index.html` to `/x/`, and writes Sitemap 0.9 XML (`<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">`) with `<loc>` (absolute `https://mediawatch.grokforum.site` URL) and `<lastmod>`. On this base the sitemap lists 561 URLs: the home page, `/method/`, `/privacy/`, `/coverage/`, `/corrections/` and every publication, writer, article, post and finding page. `404.html` (the builder writes none today), anything under `changes/` and anything under `data/` are excluded by rule. `<lastmod>` is the manifest `data_date` (the latest rendered finding or item date), not the build clock, so rebuilding the same inputs gives the same file. The home page comes first; the rest are sorted by URL path.
2. **`scripts/build_site.py`: `/llms.txt`.** Plain-text Markdown: `# MediaWatch SA`, a one-line summary, `Status: DRAFT (not indexed; robots.txt Disallow: /; noindex, nofollow)`, the licence line `Software: AGPL-3.0. Data and text: CC BY-SA 4.0.` with the `COMMERCIAL.md` note and the third-party terms note, a static-HTML note (one self-hosted script only shows data freshness; every page reads without it), `Data as of:` (the manifest `data_as_of`), `Contact: privacy@grokforum.site`, and links to the home page, `/method/`, `/privacy/`, `/coverage/`, `/corrections/`, `/sitemap.xml`, `/manifest.json` and the Watch directory dataset catalogue `https://watch.grokforum.site/data/index.json`.
3. **`scripts/build_site.py`: `manifest.json`.** All existing keys stay as they are (`schema`, `kind`, `build`, `built_at_sast`, `data_date`, `data_refreshed_sast`, `data_cadence`, `data_window`, `counts`, `inputs`). Added keys:
   - `site_id`: `"mediawatch"`.
   - `data_as_of`: the same value as `data_date`.
   - `cadence_days`: `null`. RFC-WD-006 describes this key as a positive integer, but no refresh cadence has been agreed for MediaWatch SA (`data_cadence` is `"unset"`), so no number is invented. See "Open points".
   - `indexable`: `false`.
   - `methodology_url`: `https://mediawatch.grokforum.site/method/`.
   - `geo_key_status`: `"exempt_optional"`, and `geo_key_note`: "Geography is optional for MediaWatch SA (RFC-WD-004: no municipal dimension). The register has no municipal columns, so no geo-ref.lock.json is pinned."
   - `sitemap_url` and `llms_url`: the two new root files.
4. **`.github/workflows/pages.yml`.** The "Check only allowed file types" step also allows the exact paths `_site/sitemap.xml` and `_site/llms.txt`. Without this, the Pages build would fail on the two new files. No other workflow step changes.
5. **Tests.** `tests/test_site.py`: the three allowlist mirrors (allowed top-level names, allowed file types, Pages workflow mirror) also accept `sitemap.xml` and `llms.txt` at the site root only. `tests/test_wave2_groundwork.py` (new) checks:
   - `sitemap.xml` exists, parses as Sitemap 0.9, lists every built HTML page once with an absolute `<loc>` and an ISO `<lastmod>` equal to `data_date`, includes the home page and the section pages, excludes `404.html`, `changes/` and `data/` (also when such files are placed in a test output folder), is deterministic across builds, and rejects a non-ISO `lastmod`;
   - `llms.txt` exists, starts with `# MediaWatch SA`, carries the DRAFT / not-indexed status line, the canonical licence line, `COMMERCIAL.md` and the third-party note, the sole contact `privacy@grokforum.site`, links to `/method/`, `/privacy/`, `/sitemap.xml`, `/manifest.json` and the dataset catalogue, shows the manifest `data_as_of`, and never claims the site is indexed;
   - `manifest.json` has `site_id`, `data_as_of`, `cadence_days`, `indexable: false` and `methodology_url`, keeps every existing key, records `geo_key_status: "exempt_optional"`, and no `geo-ref.lock.json` exists;
   - guardrails: `robots.txt` is exactly `User-agent: *` / `Disallow: /` (source and built) and does not advertise the sitemap; every built HTML page has `<meta name="robots" content="noindex, nofollow">` and the DRAFT banner; `changes/` is present and tracked; no email other than `privacy@grokforum.site` appears in the built site; the new files carry no private paths; the workflow allows the two new exact paths.
6. **`tests/view_scan_attestation.json`**: refreshed by the local view-level private-names scan after the change.
7. **`docs/STATUS.md`**: one change-log row.

## Geography key

RFC-WD-004 says geography is optional for MediaWatch SA and that its adoption change may record an explicit reviewed exemption ("no municipal dimension"). The Watch directory dataset catalogue (`https://watch.grokforum.site/data/index.json`) lists MediaWatch SA with `"geo_key_status": "exempt_optional"`. The register is organised by publication, writer, article or post, and finding; it has no municipal columns. This change therefore adds no municipal columns and no `geo-ref.lock.json`, and records `exempt_optional` in `manifest.json`. If the owner later wants a geography key, a follow-up change would pin `geo-ref.lock.json` to `watch-directory` tag `geo-v1.0.0`.

## Catalogue entry check (20 Dec 2026)

`https://watch.grokforum.site/data/index.json` lists MediaWatch SA with `manifest_url` `https://mediawatch.grokforum.site/manifest.json`, one dataset (`mediawatch_manifest_v1`, `json_url` the same manifest), `methodology_url` `https://mediawatch.grokforum.site/method/`, `indexable: false` and `geo_key_status: "exempt_optional"`. The live `https://mediawatch.grokforum.site/manifest.json` answers 200 at that path, so the manifest URL matches. The live `/sitemap.xml` and `/llms.txt` answer 404 until this change is merged and deployed.

## Privacy rules

The ten shared watch-site privacy rules are already staged in CHG-MW-033 (local branch `dev/chg-mw-033-privacy-rules`), which adds them word for word to `/privacy/` and to the method page's Privacy section and is waiting for the owner's GO. This change does not edit the privacy page or the method page, so it does not conflict with CHG-MW-033. It keeps the sole contact address `privacy@grokforum.site`, which the new tests check across the built site.

## What stays

`robots.txt` (`Disallow: /`), `<meta name="robots" content="noindex, nofollow">` on every page, the visible DRAFT banner, `changes/`, `CNAME`, the placeholder `index.html` and the contact address are unchanged. No finding, quote, source link, fact label, score or data file changes. No new script, tracker or network call. Nothing is added to `robots.txt`; the sitemap is not advertised there while indexing is off.

## Risk

Low. The change adds two static root files, adds manifest keys, and widens one CI allowlist by two exact paths. Possible issues: a page missing from or wrongly listed in the sitemap (guarded by the test that compares the sitemap with the built HTML files), a drift from the DRAFT status or licence wording (guarded by exact-string tests), or the Pages allowlist rejecting the new files (guarded by the workflow mirror test).

## Rollback

Git: leave the branch unmerged, or, if it is ever merged, revert the merge commit. The rollback base is `7e364897731a4b68e498d1424509bb28bd811ede`.

## Open points

1. **`cadence_days`.** RFC-WD-006 asks for a positive integer. MediaWatch SA has no agreed refresh cadence, so the key is `null` here. The owner or the shared-groundwork coordinator may set a cadence, or accept `null` with the `"unset"` cadence note.
2. **`<lastmod>`.** Every URL carries the site data date. A page changed only by a code or template change keeps the older date until the data date moves.
3. **Commit identity.** Commits on this branch use `MediaWatch publisher <noreply@mediawatch.grokforum.site>`, the standing rule for this repository. The shared groundwork plan names a different neutral publisher identity; both pass the review kit's identity check.

## Sign-off

Push, pull request, merge and any deploy each require a named owner GO on a reviewed head.
