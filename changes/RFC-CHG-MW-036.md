# RFC-CHG-MW-036 — Weekly data run 15–22 Dec 2026 (`neutral_random_v5`) (DEV)

**Status:** Local branch `dev/chg-mw-036-data-run-2026-12-15-to-2026-12-22`. On 22 Dec 2026 the branch exists on the authoring box and nowhere else; push, PR, merge and deploy each need an owner GO naming the head.  
**Base:** `dev/chg-mw-034-data-run-2026-12-10-to-2026-12-15` at `36cde1904839271e0fa2079667cf0e3ba7e8eb08`, because CHG-MW-034 has not been merged into `origin/main` (`7e364897731a4b68e498d1424509bb28bd811ede`) yet. This branch does not build on the unmerged branches 031, 032, 033 or 035.  
**Pre-change SHA (rollback base):** `36cde1904839271e0fa2079667cf0e3ba7e8eb08` (or `7e364897731a4b68e498d1424509bb28bd811ede` on `origin/main`). Git is the rollback: delete the branch, or revert the squash commit if it is ever merged.  
**Date:** 22 Dec 2026 (Africa/Johannesburg). Scheduled weekly routine, requested by the owner on 10 Dec 2026.  
**Environment:** DEV only. `robots.txt` stays `Disallow: /` and every generated page keeps `noindex`. No GitHub Pages, DNS or indexing change.

## Window

The previous run (CHG-MW-034) covered 10–15 Dec 2026 inclusive. This run starts on 15 Dec 2026 and ends on 22 Dec 2026 (inclusive, Africa/Johannesburg). The overlap is 15 Dec only: any URL already in a v1, v2 or v4 draw, fetch-status or replacement table is dropped from the pool before the draw, so no page is sampled twice (5 URLs dropped).

## Pre-registration (`neutral_random_v5`)

Same procedure as `neutral_random_v4`: collect with the existing collectors, apply the path filters, drop known paywall URLs and local private-names hits, stratify by ISO week (`2026-W51` for 15–20 Dec, `2026-W52` for 21–22 Dec, a partial week), sort by `(published_at, url)`, `random.Random(20261222)`, k=2 per outlet per week, replacement rule unchanged. Outlets: News24, Daily Investor, Newsday, Daily Maverick, GroundUp, The Citizen (the six with collectors on `main`). The rule file is `data/sampling/neutral_random_v5.json`.

GroundUp published 8 in-window articles during `2026-W51` (last dated 18 Dec 2026) and 0 articles on 21–22 Dec 2026 (`2026-W52`), so GroundUp contributes 2 slots in `2026-W51` and 0 in `2026-W52`, giving 22 slots total across the six outlets.

As in 030c and 034 (option A, owner, 10 Dec 2026), the candidate and replacement-attempt tables stay local and private (gitignored); the rule file pins `candidates_sha256` and `draw_sha256`, and the public draw and fetch-status tables carry no headline text.

## Collection and draw

| Outlet | Candidates in window | Slots | Locked at source | Coded |
|---|---|---|---|---|
| The Citizen | 331 | 4 | 0 | 4 |
| News24 | 318 | 4 | 4 (free portion coded) | 4 |
| Daily Maverick | 305 | 4 | 0 | 4 |
| Newsday | 53 | 4 | 0 | 4 |
| Daily Investor | 59 | 4 | 0 | 4 |
| GroundUp | 8 | 2 | 0 | 2 |
| **Total** | **1,074** | **22** | **4** | **22** |

Every page was read with no login, no paywall bypass, no user-agent spoofing, no archive or cache copy, and TLS verification on. Two TLS errors on the collector watch hosts (a police statistics host and a News24 feed host) are logged in `data/collector_errors.csv`; verification was not weakened. The News24 collector uses the Arc dated sitemaps.

**Paywall rule (owner, 10 Dec 2026).** All four News24 pages were locked; each is coded from the free portion only (headline, standfirst, social-card summary, visible captions), `visible_scope` `free_portion`, with "the full article may differ" in the notes. No omission is coded from a free portion. None had a finding. They are reported separately from the 18 full-text pages.

## Public posts

The tracked accounts' X timelines were read for 15–22 Dec 2026 with the X API (`sample_frame` `purposive`): the Daily Investor desk account, 81 posts; the Newsday desk account, 58 posts; the Assistant Editor: Investigations at News24, 0 posts; the News24 investigative journalist, the Daily Investor deputy editor and the podcast host, 0 posts each. **The Editor-in-chief of News24 is no longer on X** (CHG-MW-027): `get_users_by_username` again returned "Could not find user" on 22 Dec 2026; no posts could be read and none are invented. A post is judged on its own text and its public link card, never on the body of a locked article it links to. Desk posts are neutral summaries of the outlet's own pieces, attributed speaker quotes, and promoted posts. Considered and not coded: one Daily Investor desk teaser describing municipal coalition dynamics as "made complicated by his alliance with the ANC" (analytical summary, no partisan smear) and Newsday desk teasers explicitly attributing sharp political criticisms to named speakers. Result: 0 post findings.

## Coding results (METHODOLOGY 0.5)

| Outlet | v5 articles | Coded clean | Article findings | Post findings |
|---|---|---|---|---|
| News24 (4 free portion) | 4 | 4 | 0 | 0 |
| Daily Investor | 4 | 4 | 0 | 0 |
| Newsday | 4 | 3 | 1 | 0 |
| Daily Maverick | 4 | 3 | 1 | 0 |
| GroundUp | 2 | 2 | 0 | 0 |
| The Citizen | 4 | 4 | 0 | 0 |

**Result: 22 pages coded, 20 coded clean, 2 article findings, 0 post findings.**

### Recorded findings

1. **Newsday (`F-ND-NRV5-01`, `A-ND-NRV5-2026W52-1`):** `AGAINST` `ANC`, driver `framing` (weight `1.0`, signed score `-1.0`, fact label `Alleged`), [source](https://newsday.co.za/south-africa/52662/ambassador-roelf-meyer-says-there-is-no-white-genocide-which-is-pushed-by-afrikaners-who-wanted-to-keep-apartheid/). In a straight news report (`By Newsday`, not marked opinion or analysis) covering Ambassador Roelf Meyer's New York Times interview, Newsday inserts an unattributed editorial section headed *"Roelf Meyer’s comments versus reality"* and states in its own voice: *"The latest action by the United States is not surprising, given the ANC’s animosity towards the world’s largest economy."* (alongside unattributed assertions that Meyer *"has failed"* and the ANC has *"doubled down"*).
2. **Daily Maverick (`F-DM-NRV5-01`, `A-DM-NRV5-2026W52-1`):** `AGAINST` `Trump / US government`, driver `framing` (weight `1.0`, signed score `-1.0`, fact label `Alleged`), [source](https://www.dailymaverick.co.za/article/2026-12-22-americas-2027-polishing-the-crystal-ball/). Published under Daily Maverick's `Analysis` badge (which explicitly distinguishes the format from Opinion by stating *"it aims to be more objective"*), the opening paragraph speaks for *"the rest of us"* and states unattributed pejorative characterisations as flat fact: *"But to the rest of us, the “bluenami” was the near-inevitable result of appalling presidential policy choices, blatantly corrupt self-enrichment schemes and a litany of tone-deaf pronouncements by a president flying in the face of the average citizen’s reality."*

### Considered but not coded

- **Newsday, 20 Dec 2026 (`A-ND-NRV5-2026W51-1`)** reporting ActionSA leader Herman Mashaba's SMWX podcast remarks that the ANC "messed up and betrayed South Africans after 1994": explicitly attributed in headline and body to a named rival politician offering broad political rhetoric rather than a specific factual allegation; left clean.
- **The Citizen, 21 Dec 2026 (`A-CIT-NRV5-2026W52-2`)**: explicitly tagged `/news/opinion/` (attributed column); left clean as attributed opinion, matching CHG-MW-030 and CHG-MW-034.
- **Daily Investor, 16 Dec 2026 (`A-DI-NRV5-2026W51-2`)**: "Court scraps BEE requirement for South African estate agents" — body immediately clarifies interim relief pending Constitutional Court confirmation; no named political actor targeted; left clean.

**Scorecard effect.** Newsday's `ANC` actor moves from *n*=9 (provisional) to *n*=10 (scored), crossing the minimum-*n* threshold; `changes/RFC-CHG-MW-009.md`'s roll-up line is updated accordingly. Daily Maverick's `Trump / US government` actor enters at *n*=1 (findings-only).

## Privacy (POPIA)

Public figures are named in their public role only. No private person, victim, suspect, convict or child is named in any new text. **One item is shown under a neutral summary and an "Outlet, date" link text** (view-level rule of 10 Dec 2026): a Citizen regional-court sentencing report for an attempted-murder conviction (`A-CIT-NRV5-2026W52-1`), which names a private convict in the source and identifies the victim by relationship. Its register row is in `tests/headline_withheld.sha256`; the full publisher URL stays in the source cell. Private citizens and children appearing in source texts (a GroundUp clinic report, a GroundUp year-in-photos essay, and a Citizen commercial dispute) are not named in our text. The local private-name list (`tests/private_names.local.txt`, gitignored) was extended for the withheld Citizen sentencing item, and the local view scan was run and re-attested (`tests/view_scan_attestation.json`).

## Tests

`tests/test_v5_sample.py` checks the rule pin, that the 22 articles match the fetch-status table (headline column blank), that each is coded clean or has a finding, and that both CHG-MW-036 findings follow METHODOLOGY 0.5. Full suite with the local lists present: 212 passed, 10 skipped, 0 failed when the gitignored fetched articles (`data/fetched_articles/`) are present locally (or 211 passed, 11 skipped, 0 failed without them). Indexing stays off: `test_every_page_noindex_and_robots` still asserts `Disallow: /` and `noindex`.
