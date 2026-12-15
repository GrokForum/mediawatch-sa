# RFC-CHG-MW-034 — Weekly data run 10–15 Dec 2026 (`neutral_random_v4`) (DEV)

**Status:** Local branch `dev/chg-mw-034-data-run-2026-12-10-to-2026-12-15`. On 15 Dec 2026 the branch exists on the authoring box and nowhere else; push, PR, merge and deploy each need an owner GO naming the head. Pushing, opening a PR, merging or deploying each need an owner GO naming the head.  
**Base:** `origin/main` at `7e364897731a4b68e498d1424509bb28bd811ede`, the squash commit of CHG-MW-030c (#28), which is merged. This branch does not build on the unmerged branches 031, 032 or 033.  
**Pre-change SHA (rollback base):** `7e364897731a4b68e498d1424509bb28bd811ede`. Git is the rollback: delete the branch, or revert the squash commit if it is ever merged.  
**Date:** 15 Dec 2026 (Africa/Johannesburg). Scheduled weekly routine, requested by the owner on 10 Dec 2026.  
**Environment:** DEV only. `robots.txt` stays `Disallow: /` and every generated page keeps `noindex`. No GitHub Pages, DNS or indexing change.

## Window

The previous run (CHG-MW-030c) covered 20 Nov to 10 Dec 2026 inclusive, as `docs/STATUS.md`, `changes/RFC-CHG-MW-030.md`, the v2 rule file and the 030c squash commit all state. This run starts on 10 Dec 2026 and ends on 15 Dec 2026 (inclusive, Africa/Johannesburg). The overlap is 10 Dec only: any URL already in a v1 or v2 draw, fetch-status or replacement table is dropped from the pool, so no page is sampled twice (1 URL dropped).

## Pre-registration (`neutral_random_v4`)

Same procedure as `neutral_random_v2`: collect with the existing collectors, apply the path filters, drop known paywall URLs and local private-names hits, stratify by ISO week (2026-W50 for 10–13 Dec, 2026-W51 for 14–15 Dec, a partial week), sort by (published_at, url), `random.Random(20261215)`, k=2 per outlet per week, replacement rule unchanged. Outlets: News24, Daily Investor, Newsday, Daily Maverick, GroundUp, The Citizen (the six with collectors on `main`). The rule file is `data/sampling/neutral_random_v4.json`.

**Naming.** CHG-MW-031 (unmerged) already uses `neutral_random_v3` for its new-outlet draw, so this window is `v4` to avoid a file and id clash when 031 merges. **CHG-MW-031's new outlets are not on `main`**, so this run covers the same six outlets as 030c. Nothing here depends on 031.

As in 030c (option A, owner, 10 Dec 2026) the candidate and replacement-attempt tables stay local and private (gitignored); the rule file pins the candidate hash and the draw hash, and the public draw and fetch-status tables carry no headline text. The draw reproduces byte for byte from the rule file and the candidates (checked).

## Collection and draw

| Outlet | Candidates in window | Slots | Locked at source | Coded |
|---|---|---|---|---|
| The Citizen | 222 | 4 | 0 | 4 |
| News24 | 271 | 4 | 3 (free portion coded) | 4 |
| Daily Maverick | 232 | 4 | 0 | 4 |
| Newsday | 50 | 4 | 0 | 4 |
| Daily Investor | 53 | 4 | 0 | 4 |
| GroundUp | 22 | 4 | 0 | 4 |
| **Total** | **850** | **24** | **3** | **24** |

Every page was read with no login, no paywall bypass, no user-agent spoofing, no archive or cache copy, and TLS verification on. Two TLS errors on the collector watch hosts (a police statistics host and a News24 feed host) are logged in `data/collector_errors.csv`; verification was not weakened. The News24 collector uses the Arc dated sitemaps set up in 030.

**Paywall rule (owner, 10 Dec 2026).** Three News24 pages were locked; each is coded from the free portion only (headline, standfirst, social-card summary, visible captions), `visible_scope` `free_portion`, with "the full article may differ" in the notes. No omission is coded from a free portion. None had a finding. They are reported separately from the 21 full-text pages.

## Public posts

The tracked accounts' X timelines were read for 10–15 Dec 2026 with the X API (`sample_frame` `purposive`): the Newsday desk account, 52 posts; the Daily Investor desk account, 64 posts; the Assistant Editor: Investigations at News24, 0 posts (newest post 3 Dec 2026); the News24 investigative journalist, the Daily Investor deputy editor and the podcast host, 0 posts each. **The Editor-in-chief of News24 is no longer on X** (CHG-MW-027): the API again returned "could not find user" on 15 Dec 2026; no posts could be read and none are invented. A post is judged on its own text and its public link card, never on the body of a locked article it links to. Desk posts are neutral summaries of the outlet's own pieces plus promoted posts. Considered and not coded: one desk post that calls a government mission abroad "a mess" in its own voice (an institution, no named actor); one post that relays a named economist's view that government policies are "explicitly anti-growth" (names no party); posts that report what a named person said.

## Coding results (METHODOLOGY 0.5)

| Outlet | v4 articles | Coded clean | Article findings | Post findings |
|---|---|---|---|---|
| News24 (3 free portion, 1 full text) | 4 | 4 | 0 | 0 |
| Daily Investor | 4 | 4 | 0 | 0 |
| Newsday | 4 | 4 | 0 | 0 |
| Daily Maverick | 4 | 4 | 0 | 0 |
| GroundUp | 4 | 4 | 0 | 0 |
| The Citizen | 4 | 4 | 0 | 0 |

**Result: 24 pages coded, 0 findings.** No article or post finding is recorded for this run.

### Considered but not coded

- **Newsday, 15 Dec 2026, "Ramaphosa promised economic growth of 3% but the country struggles to achieve 1%"** (`A-ND-NRV4-2026W51-2`, [source](https://newsday.co.za/south-africa/48247/ramaphosa-promised-economic-growth-of-3-but-the-country-struggles-to-achieve-1/)). A `headline_body_gap` finding against the President (`F-ND-NRV4-01`, Alleged) was first proposed for this page and has been **withdrawn after independent review blocked it**. Reason: "struggles to achieve 1%" is an idiom for growth stuck at around 1%, not a claim that growth fell short of 1%. METHODOLOGY defines `headline_body_gap` as a headline or standfirst "stronger or different than body evidence"; on the idiom reading this headline is neither. The withdrawn finding's own evidence notes said whether the headline meant a quarterly or a longer-run rate was Not established, which left the reading open.
  - *Steelman for the outlet:* the body reports 1.1% growth for 2025, 0.4% quarter-on-quarter growth in Q3 2026 after a contraction, and bank forecasts of 1.3% to 1.7%, all clustered around 1%, inside a "low growth trap" frame. Compressing that into "struggles to achieve 1%" is ordinary shorthand, and the real contrast the headline draws is with the 3% promise, which the body supports.
  - *Steelman for the withdrawn finding:* read literally, "struggles to achieve 1%" says the country could not reach 1%, while the body reports 1.1% for 2025 and a 1.3% forecast for 2026, so the headline puts the failure in stronger terms than the body's figures and ties it to the President.
  - The page stays coded, now as coded clean (0 findings).

Two Citizen opinion pieces on the local elections (both guest columns; one is written from inside the ANC, as the text shows) were left clean as attributed opinion, as the 030 guest columns were. An attributed "slams ... as rogue" News24 headline on a prosecutions dispute reports what a named official said and was left clean.

**Scorecard effect.** None. With the proposed Newsday finding withdrawn, Newsday's President actor stays at *n*=4 (findings-only), as on `origin/main`; the RFC-CHG-MW-009 roll-up line is unchanged. No actor crosses a threshold.

## Privacy (POPIA)

Public figures are named in their public role only. No private person, victim, suspect or child is named in any new text. **One item is shown under a neutral summary and an "Outlet, date" link text** (view-level rule of 10 Dec 2026): a GroundUp report of a march by bereaved families of gang-violence victims, which names victims and children in the source. Its register row is in `tests/headline_withheld.sha256`; the full publisher URL stays in the source cell. Five risky-wording headlines were reviewed and listed in `tests/headline_reviewed_ids.txt`: a News24 advertising-watchdog item, a News24 item on prosecution officials (public officials in their public role), a Daily Maverick report on a foreign ex-president's charges, a Daily Maverick constitutional-court ruling headline (names no one), and a Daily Maverick mine-accident agency headline (names no one). The Citizen item on a forfeiture order names a private suspect in the source and nationality in its headline; our text names no one. The shadow-schools feature names no child or school in our text. Nothing was withheld beyond the one item above. The local view scan was run and re-attested.

## Tests

`tests/test_v4_sample.py` checks the rule pin, that the 24 articles match the fetch-status table (headline column blank), that each is coded clean or has a finding, and that the run records no finding (the method check on run findings is kept, with the expected count at 0). The CHG-MW-030 tests are unchanged and pass. Full suite with the local lists present: 208 passed, 10 skipped, 0 failed, but only when the gitignored fetched articles (`data/fetched_articles/`) are present locally; without them it is 207 passed, 11 skipped, 0 failed. Indexing stays off: `test_every_page_noindex_and_robots` still asserts `Disallow: /` and `noindex`.

## Review

The independent code review blocked the first draft of this change at `c1533a8`, because of the proposed Newsday headline finding. This forward commit removes that finding, records the page as coded clean, and restores every scorecard place that changed because of it to its `origin/main` state.

A later forward commit re-attests the view scan after the local private-name lists were extended, on the privacy review's concern, to cover this week's sensitive items; the lists themselves are local and not committed.

## Owner questions

1. CHG-MW-031 owns the name `neutral_random_v3`; this run is `v4`. Confirm.
