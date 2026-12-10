# CHG-MW-027 — Basson's X account is no longer on X: source notes, completed repost texts, person note

**Status:** DRAFT. Local branch only. Needs an independent review and the owner's GO naming the exact head before any push, pull request or merge.
**Environment:** DEV. Data, the static-site generator, tests and documentation only. Does not point at a production host, database, mailbox or DNS. Merging to `main` would trigger the Pages deploy of the generated site, so the merge is gated on the owner's GO. No archive capture is submitted, nobody is contacted, nothing is posted.
**Pre-change SHA (rollback base):** `02d996600689c5468b7a66ec184044b865f8d208` (`origin/main` when this change started, 9 Dec 2026, Africa/Johannesburg).
**Date:** 9 Dec 2026 (Africa/Johannesburg)
**Owner ask (9 Dec 2026):** build four follow-ups from the Basson X note: (1) a "no longer on X" note on each Basson X finding (wording later revised on owner input, see Review round 3); (2) complete the cut-off repost texts from the live originals; (3) record on his person record and page that the account is no longer on X, reason Not established (wording later revised on owner input, see Review round 3); (4) a small RFC for a structured source-availability field (RFC-CHG-MW-028, Proposed only).

Rollback is git: leave the branch unmerged, or revert the merge, or check out `02d996600689c5468b7a66ec184044b865f8d208`.

## What was found (9 Dec 2026, SAST)

| Fact | Label |
|---|---|
| The X API returns "User is unavailable" for the account's user id and "Could not find user" for the username. All 14 cited posts return "unavailable". | Proven |
| The account was already reported gone in public X posts by 10:27 SAST on 8 Dec 2026; later posts on 9 Dec say "deactivated" and "closed his account". No official confirmation. | Established |
| X shows the account as not existing, the page X shows for a deactivated or deleted account; a suspension shows "Account suspended" instead. A public X post by Ernst Roets (public figure; previously AfriForum, now Lex Libertas), 9 Dec 2026 13:24 SAST, says "Adriaan Basson closed his account." and carries a screenshot of that X page. [Roets post](https://x.com/ErnstRoets/status/2130624601445081330). | Established |
| The account holder closed it. The Roets post and screenshot point this way, and the owner states it (owner input, 10 Dec 2026). No statement by Basson or News24 was found. | Established |
| It is not a handle change: the register's X API check on 9 Dec 2026 finds that user id 189506833 no longer resolves ("User is unavailable"), not that it now carries another username. | Established |
| The exact time it was closed. | Not established |
| Why it was closed. No statement by Basson or News24 was found; public posts only speculate. | Not established |

Sources for the account status: the Roets post above (link only; the screenshot image is not stored in this repository) and the register's X API check of 9 Dec 2026.

Steelman: closing an account is the holder's right and is not itself evidence of anything, including anything about the posts. The register records that the source can no longer be opened and does not infer a motive.

## Local evidence held

The register holds, for each of the 14 posts, a structured record taken from X API and X public-search reads on 5 Nov 2026: full text (or the platform's cut-off repost text), post time and, for 13 of 14, engagement metrics. No raw API capture and no screenshot is held. No Wayback snapshot of any cited post was found (the Wayback listing services did not all respond, so this is "none found"). archive.today returned a CAPTCHA and was not checked. No new archive capture is submitted here; that would be a publish-type action and needs an owner decision.

## Change

1. **Source note on 21 Basson X findings.** Three optional finding fields: `source_availability` (`unavailable`), `source_availability_checked_on` (`2026-12-09`), `source_record_on` (`2026-11-05`). The generator shows a "Source status" row on the finding page and on the X post page: *Source no longer on X. The account @AdriaanBasson is no longer on X as of 9 Dec 2026. X shows it as not existing rather than suspended, which points to the account holder closing it (Established). Why it was closed is Not established. This quote is kept from MediaWatch SA's record of the post, read through the X API / public search on 5 Nov 2026 (posted … SAST).* For a repost the wording says the repost is kept from the record and links the original post, which was still available on 9 Dec 2026. 16 of the 21 findings are on the built site; the other 5 (the 4 Nov 2026 worked example in `data/pilot_findings.json`) are not built into the site and get the fields as data only. Quotes, source links and fact labels are not changed; tests pin the label, the URL and the exact quote text of all 21 (the quote by the sha256 of its text at base `02d99660`, in JSON and in the CSV mirror; see Review round 2).
2. **Completed repost texts.** The post records of three reposts gain `original_post_url`, `original_post_author`, `original_post_text` and `original_post_read_on` (`2026-12-09`): the repost of the Assistant Editor's post (`…2117904674011701623`), the repost of the News24 post (`…2070944913068282244`), both read through the X public API on 9 Dec 2026, and the repost of Max du Preez's post (`…2068487600944345149`), whose text was already complete but whose original link is needed for the note. Link-shortener URLs are removed from the stored original text. The generator shows the original text, author, read date and link on the X post page. The recorded `text` of the repost and the finding `quote` are **not** rewritten: the F-N24-AB-X-12 quote still ends "AfriMAGA…" as recorded, and the post page shows the completed original ("…and the AfriMAGA mob.").
3. **Person record and page.** `data/people.csv` gains `x_availability` (`unavailable`), `x_availability_checked_on` and `x_availability_reason`, set for the Basson row (`2026-12-09`, `Not established`). The reason must be one of the five fact labels, else the build fails. The writer page keeps the link to the handle and adds the account-status note (wording below, Review round 3)." `plan.md` and `docs/STATUS.md` carry the same fact.
4. **Companion RFC.** `changes/RFC-CHG-MW-028.md` (Proposed): a structured source-availability field for all findings. Nothing in it is implemented beyond the Basson findings above.

## Exact files

- `data/news24_pilot_findings.json`, `data/news24_pilot_findings.csv`, `data/pilot_findings.json`
- `data/people.csv`
- `data/schema.json` (optional properties added; no required field changes)
- `scripts/build_site.py`
- `tests/test_source_availability.py` (new)
- `plan.md`, `docs/STATUS.md`
- `changes/RFC-CHG-MW-027.md` (this file), `changes/RFC-CHG-MW-028.md`

## What stays

No fact label, quote, source URL, score, weight or method changes. The built site stays noindex, `robots.txt` stays `Disallow: /`, no indexing is requested, no new script, tracker or network call is added. No other person or finding is touched. Basson's columns and articles on news24.com are not affected.

## Success

- `pytest -q` passes, including the new tests: every one of the 21 findings has the three fields and the frozen label and URL; the CSV mirror matches; the 16 built finding pages and the X post pages show the exact note; the three originals are recorded with URL and read date; the person page shows the note and keeps the handle link; unknown values and a missing handle or date fail the build; no motive wording appears; no other finding or person gets a note.
- The review kit is clean.

## Seen, not touched

- `data/schema.sql` drift (known, out of scope): the SQL model does not declare the new optional fields (`source_availability`, `source_availability_checked_on`, `source_record_on` on findings; the four `original_post_*` fields on public posts; the three `x_availability*` fields on people). The SQL model is not loaded by the site. RFC-CHG-MW-028 covers it if the field is adopted.
- `scripts/validate_schema.py` coverage (known, out of scope): it checks `news24_pilot_findings.json` but not `data/pilot_findings.json`, so the 5 Basson X findings there are not schema-validated by it (0 rows of that file). The new fields are optional, so no record fails. Tests in `tests/test_source_availability.py` check those findings directly.
- The post record `…2059884023493558530` has no `posted_at_sast` and no metrics (an older record). Review round 2: the post time now comes from the record's own UTC `created_at`, converted to SAST (2026-05-28 08:26), and falls back to the finding's time only if the record has none. This also fills the previously blank "Date (SAST)" row on that post page. The same conversion fills one other previously blank date, on the du Toit post page `…2092299566422892752` (2026-08-25 19:14 SAST) and in that writer's item list. Side effect on the du Toit pages, no data change. Correction (review): the Basson writer's own item list also gained that date for the post `…2059884023493558530`, so the earlier "no other page changes" was wrong. Apart from the Basson pages (16 finding pages, 11 X post pages, the person page) and these two du Toit pages, no page changes.
- Three other repost records in the register may also be cut off. Not checked here.
- `data/people.csv` still gives the 5 Nov 2026 handle check (`x_handle_checked_on`); the new columns carry the 9 Dec 2026 result.

## Rollback

Git, as above.

## Sign-off

Independent review (expert, shadow, charter, drift) on the exact head, then the owner's GO naming that head for any push or merge.

## Review round 2 (9 Dec 2026)

Both reviewers returned PASS_WITH_CONCERNS on head `05cb1f0a8d50d493cca3c1e84cbb8638eb19fe60`. This round, in one forward commit:

1. All 21 Basson X quotes are pinned by the sha256 of the exact quote text at base `02d99660`, in JSON and in the CSV mirror. Any edit, including a tail edit, fails a test. The earlier check compared a page to the same data it was built from and is replaced.
2. The motive-wording test now covers every changed page (16 finding pages, 11 X post pages, the person page) and a broader term list. It reads only the generated note elements, because the quoted posts themselves contain "because" and "suspension". The person note must equal the approved wording exactly. A test shows that adding "after the suspension" to the person note is caught.
3. The table row that set a separate News24 event beside the account closing is removed from this RFC entirely.
4. The note says "read through the X API / public search", matching what the post records credit.
5. The X post page shows every distinct source note, not only the first.
6. Post time: see "Seen, not touched".

Test counts on this round's head: 167 passed and 2 skipped with the gitignored local names file present; 164 passed and 5 skipped without it. The 3 extra skips are the denylist-dependent tests. The earlier head ran 161/2 and 158/5; this round replaces one check and adds six tests (19 in `tests/test_source_availability.py`).

## Review round 3: fresh single-commit branch (10 Dec 2026)

The owner chose a fresh single-commit branch, `dev/chg-mw-027b-basson-x-availability`, cut from `origin/main` `02d996600689c5468b7a66ec184044b865f8d208` and carrying the whole change as one commit, for a recheck by both reviewers before his GO. The earlier branch is left untouched.

1. **Account-status wording.** The earlier notes said "unavailable", which left open whether the account was closed by its holder or suspended by X. Owner input (10 Dec 2026): Basson deactivated the account himself, and a suspension would show differently on X. The person note and the finding and post notes now use one shared status sentence:

   > The account @AdriaanBasson is no longer on X as of 9 Dec 2026. X shows it as not existing rather than suspended, which points to the account holder closing it (Established). Why it was closed is Not established.

   The finding and post notes begin "Source no longer on X." and then keep the existing text about the register's record ("This quote is kept from MediaWatch SA's record of the post, read through the X API / public search on 5 Nov 2026 (posted … SAST)"; for a repost, "The repost is kept …" and the original-post link). The person note ends "Findings that cite its posts keep the quotes recorded earlier."
   Sources: the Roets post linked in the table above, and the register's X API check of 9 Dec 2026. The sentence gives no motive. The stored machine value `source_availability` / `x_availability` stays `unavailable`; only the displayed wording changed.
   The motive-word test exempts only the exact contrast phrase "rather than suspended"; adding "after the suspension" still fails.
2. **RFC section 1** now says the quotes are pinned by sha256, not only the label and URL.
3. **Correction** of the "no other page changes" line: the Basson writer's item list also gained a date (see "Seen, not touched").
4. **Malformed timestamps.** `utc_to_sast_minute` returned an empty string for a malformed timestamp, which let the build fall back silently to the finding's time. It now raises a build error, like a timestamp without a zone. Tests cover malformed values and the fallback path.
5. **Stale wording (follow-up, 10 Dec 2026).** The quoted finding-note example in section 1 of this RFC still showed the earlier "unavailable" wording. It now quotes the new finding note exactly. The owner-ask line above and the 9 Dec 2026 row in `docs/STATUS.md` are brought into line. The stored field value `unavailable` is unchanged.
