# MediaWatch SA — Status (5 Nov 2026, Africa/Johannesburg)

## Done

| Deliverable | Path | Notes |
|-------------|------|-------|
| Hub plan | `plan.md` | Publications + sampling, scoring summary, schema drill path, worked example |
| Methodology | `docs/METHODOLOGY.md` | −2…+2 per actor, driver weights, min *n*, confidence, steelman, POPIA |
| SQL schema | `data/schema.sql` | publication → person → article\|public_post → finding (+ score_runs) |
| JSON schema | `data/schema.json` | Same model for website/API validation |
| Publications seed | `data/publications.csv` | 21 outlets; owner/editor with source URLs + date_checked |
| People seed | `data/people.csv` | Key editors; Basson & du Toit X handles API-verified |
| Worked example | `data/pilot_findings.json` | 4 public posts, 8 findings, 8 AGOA seed leads mapped |
| Seed ingest | `seed/agoa-sa-bias-casebook-2026-11-05.md` | Already present; credited |

Directories created: `seed/`, `data/`, `docs/`.

### Worked example (brief)

News24 EiC **Adriaan Basson** (@AdriaanBasson) and Assistant Editor **Pieter du Toit** (@PieterDuToit), **4 Nov 2026**:

1. Basson 07:18:49 SAST — AfriMAGA cheerleaders / tide has turned — AGAINST AfriForum (loaded_label), AGAINST Trump/US (framing).  
2. du Toit 09:07:45 SAST — AfriMAGA bet on Trump… own the damage — AGAINST AfriForum/Solidarity (loaded_label, framing, omission). Credit: **AGOA SA casebook, Case 1**.  
3. Basson RT 10:59:57 SAST of du Toit — amplification finding.  
4. Basson 18:31:22 SAST — AfriMAGA gang / Trump's dying star — loaded_label.

### Related seeds

- **Present seed (gitignored):** `seed/agoa-sa-bias-casebook-2026-11-05.md` (AGOA SA casebook).  
- **Seed sources:** AGOA SA casebook (credited); private seed material is kept out of this repo.
- **Cassian's News24 bias meter:** later located in the gitignored seed; reference only (see the Cassian seed cross-check below). Other internal briefs were checked and not imported.

### Seed format → schema map (AGOA casebook)

| Casebook element | Maps to |
|------------------|---------|
| Case 1 post URL / time / text / metrics | `public_posts` |
| Author role + News24 | `people` + `publications` |
| Claim ladder (Proven…Not established) | `findings.fact_label` + `evidence_notes` |
| AfriMAGA / verbs / causation / omissions | `findings.driver` rows |
| Steelman du Toit / groups | `steelman_for` / `steelman_against` |
| Media bias notes #1–8 | `agoa_sa_seed_leads` in pilot JSON (`verification_status=seed_lead`) until URL re-fetched |
| Ownership paragraph | `publications.owner_group` + `owner_fact_label` |

---

## Gaps

1. **Cassian News24 bias meter** seed missing — expected in `seed/`.  
2. **Article pilot** (3–5 News24/DM May–Oct 2026 articles) **not done** — deprioritised per orchestrator; X worked example is primary.  
3. Several editors' **X handles** left blank until API-verified.  
4. Some ownership/EiC cells are **Alleged / Not established** (Maroela, Daily Investor; eNCA/Sowetan need masthead confirm).  
5. AGOA notes #1–8 need **live URL fetch + exact quotes** before scoring.  
6. SQLite DB not yet instantiated from `schema.sql`.  
7. No dual-coder process staffed yet.

---

## Next steps

1. Owner decisions on open questions in `plan.md` §6 (weights, min *n*, RT scoring, actor tagging rule, City Press, Cassian drop).  
2. Ingest Cassian bias-meter export when dropped into `seed/`.  
3. Promote AGOA leads #2–4, #6 (near/in window) to full findings.  
4. Run May–Oct 2026 stratified article sample starting with News24.  
5. `sqlite3 data/mediawatch.db < data/schema.sql` and load CSVs/JSON.  
6. POPIA pass on any public export (draft register already limited to public roles).

---

## POPIA (this draft)

**Verdict: PASS for draft-only register.**  
Named people are journalists/editors in public roles; X handles only where API-verified from public profiles; quotes are from public posts. No SA IDs, phones, private emails, home addresses, or private-citizen dossiers. Basson's first-name list is preserved only inside his published quote and is not identity-resolved by MediaWatch.


## Pilot update (2026-11-05 08:43 SAST)

- Cavus defaults locked in `docs/METHODOLOGY.md` + `plan.md` §6 (each marked *Cavus default, 5 Nov 2026 (owner may override)*).
- Schema: `target_inferred`, `target_context_quote`, RT `repost_of_post_id` (no weight on original).
- `data/pilot_findings.json` retagged under Cavus AfriMAGA/RT rules (9 findings).
- **News24 May–Oct 2026 pilot:** `data/news24_pilot_findings.json` + `.csv` — **38 findings**, 21 X posts, 10 articles (4 balanced controls), stop for report.
- Cassian meter: **not present** at `seed/cassian-news24-bias-meter.md`.
- Access: opinion columns largely paywalled; X path primary.

## Skew-fix pass (5 Nov 2026 SAST)

- `sample_frame` on all findings (`keyword`|`neutral_random`|`counter_pull`); METHODOLOGY §8a–8b.
- Neutral fortnightly politics draw + counter_pulls (SAAI, FOR AfriForum/Solidarity/Trump absences, AGAINST DA/GNU) appended to `data/news24_pilot_findings.json`/.csv.
- PDT AGAINST-ANC recheck: 2× `accountability_exempt`, 2× `borderline`, 2× keep `bias`.
- Still draft: no login/publish/post.

## Favourable-bias hunt + paywalls (5 Nov 2026, Africa/Johannesburg)

- Created `data/paywall_register.csv` (21 News24 paywalled/meta items) and `docs/PAYWALLS.md` (all 21 outlets in publications.csv).
- No logins / no publish / no post. Owner will subscribe later once priorities clear.
- Appended 8 FOR findings (Ramaphosa×4, Schreiber, DA secondary, Takealot/Naspers×2) + 3 fair-good-news controls; findings total **54** (FOR 20 / AGAINST 34).
- Method: BrandStory labeled but coded as commercial FOR Naspers ecosystem; presidential bylines coded soft FOR with strong steelman; “SA exhales” / bold-reset / AGOA meta kept as controls.

## Daily Investor + Newsday pilots (draft, 2026-11-05 SAST)
- publications.csv + people.csv + docs/PAYWALLS.md updated for both outlets.
- data/dailyinvestor_pilot_findings.json|.csv (19 findings)
- data/newsday_pilot_findings.json|.csv (23 findings)
- Window May–Oct 2026; draft only — no login/publish/push.

## Paywall recovery pass (2026-11-05 SAST)

Legitimate free recovery on `data/paywall_register.csv` (21 News24 rows): **2 full** (Wayback unlocked), **12 partial** (Wayback paywall shells / OG), **7 still_blocked**. No bypass/login/UA-spoof. Method note: `docs/FREE_ACCESS.md`. Recoded F-N24-FAV-ESKOM-01 evidence/quote from Wayback full body; JG-01/02 remain headline/lede-only (partial). Draft only; no git push.

## Cassian seed cross-check (5 Nov 2026 SAST)

Seed `seed/cassian-news24-bias-meter.md` (gitignored): **0** calls mapped to findings (no checkable examples); **3** kept in `data/external_references.json`. Lean/Ground News axes **not** imported. Kyle Cowan added to `people.csv`; 11 pieces fetched, 7 coded (5 findings + 3 balanced_controls); not a random draw (see `docs/CROSSCHECK_CASSIAN.md`). See `docs/CROSSCHECK_CASSIAN.md`. Draft only; no git push.


## Change log

| Date (Africa/Johannesburg) | RFC | Env | Result | Rollback SHA |
|----------------------------|-----|-----|--------|--------------|
| 2026-11-15 | CHG-MW-001 | DEV (`dev/chg-mw-001-catchup`; not published) | PENDING REVIEW (reviewer A, previous reviewer) and owner GO | `0d88905a569e2f997bbdf7146eb398749ae93c24` |
| 2026-11-15 | CHG-MW-002 | DEV (plan only, same branch; not published) | PENDING REVIEW (reviewer A, previous reviewer) and owner GO | `d3ca635d4ff54e25e287ef3a7249fc9102b57220` (or revert `9515e9ce65d41e74bc090d49237c196d6eb7ecdd`) |
| 2026-11-15 | CHG-MW-001 review fixes | DEV (`dev/chg-mw-001-catchup`; not published) | PENDING REVIEW (reviewer A, previous reviewer) and owner GO | `9515e9ce65d41e74bc090d49237c196d6eb7ecdd` |
| 2026-11-15 | CHG-MW-001 review fixes 2 | DEV (`dev/chg-mw-001-catchup`; not published) | PENDING REVIEW (reviewer A, previous reviewer) and owner GO | `55534683a8ef6134c3a03c4b265e44561288b610` |
| 2026-11-15 | CHG-MW-001 push log | Branch pushed at `f74158a` as draft [PR #1](https://github.com/GrokForum/mediawatch-sa/pull/1), 20:50 SAST; docs-only `1a726a0` pushed to the same branch 15 Nov 22:53 SAST; not merged | PENDING owner GO for merge | close PR #1 / delete remote branch |
| 2026-11-17 | CHG-MW-001 merge (PR #1) | `main` | PR #1 merged on the owner's GO (relayed by the orchestrator); after the second history rewrite the merge is `cbbcb9e`. Recorded here by CHG-MW-002 | tag `snapshot-2026-11-17-pre-pr1` (`0d88905`) |
| 2026-11-17 | CHG-MW-002 site build (generator scaffold, 3-outlet pilot, no-paywall rule) | DEV (`dev/chg-mw-002-site-rw2` on `main` `d1029af`) | Owner GO to merge and to switch Pages, 17 Nov 2026 20:01 SAST; indexing NO GO; tests 24 passed, 2 xfailed (DI/ND driver names); popia-review PASS | `d1029af164f1fb8a150360f877e7c58b021ed92c` (revert the merge, or reset to it) |
| 2026-11-19 | CHG-MW-003 nightly build + live check (schedule on pages.yml, artifact log, no contents: write) | DEV (`dev/chg-mw-003-nightly` on `main` `8294282`) | pushed as PR #4; under review (reviewer A, reviewer B); not merged; not deployed | `8294282db5e2e9774e89695e8b75e0e4c16a759b` |
| 2026-11-19 | CHG-MW-003 review fixes (pin PyYAML==6.0.2; persist-credentials: false on both checkouts; drop actions: write) | DEV (`dev/chg-mw-003-nightly`) | pushed as PR #4; under review (reviewer A, reviewer B); not merged; not deployed | `2c512bba9aadfb14d07fce10b741cfe9632157f0` |
| 2026-11-19 | CHG-MW-003 review fixes 2 (env: for github context in run steps; split DRAFT and noindex fixtures; STATUS: pushed as PR #4) | DEV (`dev/chg-mw-003-nightly`) | pushed as PR #4; under review (reviewer A, reviewer B); not merged; not deployed | `c9efd49a5e5f58af87b5a452bedc8a999f319ade` |
| 2026-11-19 | CHG-MW-003 review fixes 3 (per-page /method/ noindex fixture; parse robots meta with html.parser; DRAFT in visible text only) | DEV (`dev/chg-mw-003-nightly`) | pushed as PR #4; under review (reviewer A, reviewer B); not merged; not deployed | `88ffa2ef3468af54b1e08255169487fd8afcaa6e` |
| 2026-11-19 | CHG-MW-004 public data manifest (`_site/manifest.json`, footer stamp, editor source links) | DEV (`dev/chg-mw-004-manifest` on `main` `8294282`) | pushed as PR #5; under review (reviewer A, reviewer B); not merged; not deployed | `8294282db5e2e9774e89695e8b75e0e4c16a759b` |
| 2026-11-19 | CHG-MW-004 review fix (role words in RFC and STATUS changelog) | DEV (`dev/chg-mw-004-manifest`) | pushed as PR #5; under review (reviewer A, reviewer B); not merged; not deployed | `923418ccb1818c08aca2a1a9c944ad4f2019584d` |
| 2026-11-19 | CHG-MW-004 review fix 2 (STATUS: pushed as PR #5, under review, not merged, not deployed) | DEV (`dev/chg-mw-004-manifest`) | pushed as PR #5; under review (reviewer A, reviewer B); not merged; not deployed | `c5924d5ed2655d3cc9c8a3fdb176cf0067ddc740` |
| 2026-11-19 | CHG-MW-004 review fix 3 (test_noindex_everywhere also asserts the visible DRAFT banner on every page) | DEV (`dev/chg-mw-004-manifest`) | pushed as PR #5; under review (reviewer A, reviewer B); not merged; not deployed | `8a9b71e4b57febc5b274c7883bde23ced407a16d` |
| 2026-11-19 | CHG-MW-005 privacy page (footer link; owner contact address privacy@grokforum.site in) | DEV (`dev/chg-mw-005-privacy` on `main` `8294282`) | pushed as PR #6; under review (reviewer A, reviewer B); not merged; not deployed | `8294282db5e2e9774e89695e8b75e0e4c16a759b` |
| 2026-11-19 | CHG-MW-005 contact address (owner decision, relayed by reviewer A: privacy@grokforum.site) | DEV (`dev/chg-mw-005-privacy` on `main` `8294282`) | pushed as PR #6; under review (reviewer A, reviewer B); not merged; not deployed | `9da4fb339058ca46b3d39e90df95d6ff9d04d9d9` |
| 2026-11-19 | CHG-MW-005 merge of CHG-MW-004 (stamp + privacy footer; allowed_top has manifest.json and privacy) and role words in the RFC | DEV (`dev/chg-mw-005-privacy`) | pushed as PR #6; under review (reviewer A, reviewer B); not merged; not deployed | `d79d28358e1b981f9c41a7d326fb61025e2faf87` |
| 2026-11-19 | CHG-MW-005 review fix (role address wording; STATUS: pushed as PR #6, under review, not merged, not deployed) | DEV (`dev/chg-mw-005-privacy`) | pushed as PR #6; under review (reviewer A, reviewer B); not merged; not deployed | `2f224786d7ce865d50c4f2233272c450b06b2c21` |
| 2026-11-19 | CHG-MW-005 review fix 3 (site-wide allowed-email test with decoded variants; honest removal sentence on the privacy page) | DEV (`dev/chg-mw-005-privacy`) | pushed as PR #6; under review (reviewer A, reviewer B); not merged; not deployed | `97792ec0380739c43361aa09785c31ed972b968b` |
| 2026-11-19 | CHG-MW-005 merge of updated CHG-MW-004 (visible DRAFT banner asserted on every page) | DEV (`dev/chg-mw-005-privacy`) | pushed as PR #6; under review (reviewer A, reviewer B); not merged; not deployed | `259ca1d69359a6351851fbfc96be3cf2cf44f216` |
| 2026-11-19 | CHG-MW-005 review fix 3b (assemble foreign-email fixtures at runtime so the test file has no other email literal) | DEV (`dev/chg-mw-005-privacy`) | pushed as PR #6; under review (reviewer A, reviewer B); not merged; not deployed | `9f1d8e4c79255177b426251105ff52700e4163f7` |
| 2026-11-20 | CHG-MW-004 merge of CHG-MW-003 (persist-credentials: false on both checkouts; live check; PyYAML pin) | DEV (`dev/chg-mw-004-manifest`) | pushed as PR #5; under review (reviewer A, reviewer B); not merged; not deployed | `79f1ba61aac02607388b14da20685e0591054464` |
| 2026-11-20 | CHG-MW-005 merge of updated CHG-MW-004 (includes CHG-MW-003 persist-credentials and live check) | DEV (`dev/chg-mw-005-privacy`) | pushed as PR #6; under review (reviewer A, reviewer B); not merged; not deployed | `e2da734271a17403385ad54f49f6c4b6c4bf71f1` |
| 2026-11-20 | CHG-MW-005 add /privacy/ to live-check SAMPLE_PATHS (safe here because this branch deploys the page) | DEV (`dev/chg-mw-005-privacy`) | local only; not pushed. The last remote commit on this branch (PR #6) remains `e2da734271a17403385ad54f49f6c4b6c4bf71f1`. This commit and later local work are unpushed; not merged; not deployed | `d77e291106e9409e27bc3b8b36be7230540cdb4c` |
| 2026-11-20 | CHG-MW-007 official wording rule (§5b, methodology 0.5-draft) and IOL/EWN Q2 murder-figure findings | DEV (`dev/chg-mw-007-police-wording` on `main` `8294282`) | public inside draft [PR #7](https://github.com/GrokForum/mediawatch-sa/pull/7) via 008; retro review PASS_WITH_CONCERNS (critic reviewer), fixes in a forward commit; not merged; not deployed | `8294282db5e2e9774e89695e8b75e0e4c16a759b` |
| 2026-11-20 | CHG-MW-008 merge of CHG-MW-007 (official wording rule and IOL/EWN findings) onto the 005 stack | DEV (`dev/chg-mw-008-collectors` on `dev/chg-mw-005-privacy`) | local branch; not pushed; no PR; not merged; not deployed | `455f27067cdda3be680fadf74ce70ddbccb74c22` |
| 2026-11-20 | CHG-MW-008 collectors, locked neutral_random_v1 sampling, and official driver recode | DEV (`dev/chg-mw-008-collectors` on `dev/chg-mw-005-privacy` + CHG-MW-007) | local branch; not pushed; no PR; not merged; not deployed | `be75dedf46442bcdabac04f344aae861787076a6` |
| 2026-11-20 | CHG-MW-008 rebuilt as a single commit on `be75ded` (identical tree to the cleaned 008 work) | DEV (`dev/chg-mw-008-collectors`) | local branch; not pushed; no PR; not merged; not deployed | `4948167836d45e6fd2e0d5add4c7db935d44a15c` |
| 2026-11-20 | CHG-MW-003 review follow-up (fail closed on a cross-host redirect; same-host redirects still followed) | DEV (`dev/chg-mw-003-nightly`) | local only; not pushed. The last remote commit on this branch remains `3ea260fc181601eac7cb38b9e3e8f6364bb4bf17`. Local head is newer and unpushed; not merged; not deployed | `587f27b2f5c57d4c21db09dd413967c484d26e0a` |
| 2026-11-20 | CHG-MW-004 review follow-up (manifest tests use independent hashlib sha256 and require a 40-hex git SHA; STATUS: last remote/PR #5 tip is 79f1ba6, local head is ahead and unpushed) | DEV (`dev/chg-mw-004-manifest`) | local only; not pushed. The last remote commit on this branch (PR #5) remains `79f1ba61aac02607388b14da20685e0591054464`. Local head is newer and unpushed; not merged; not deployed | `0964084e03de004383ad1f3ff88e0b682536e1dd` |
| 2026-11-20 | CHG-MW-005 review follow-up (STATUS: last remote/PR #6 tip is e2da734, local head is ahead and unpushed) | DEV (`dev/chg-mw-005-privacy`) | local only; not pushed. The last remote commit on this branch (PR #6) remains `e2da734271a17403385ad54f49f6c4b6c4bf71f1`. Local head is newer and unpushed; not merged; not deployed | `34f81ae93c2fa87cbd580bbffd488366e0521683` |
| 2026-11-20 | CHG-MW-008 review follow-up (fail closed on collector errors; lock candidates behind a flag and pin sha256; freeze historical scores; retag nine pre-v1 rows as `legacy_neutral`; option (b) ignores that tag for the v1 weight; frozen-weight note in the recode CSVs; missing space fixed; denylist file required; response size capped) | DEV (`dev/chg-mw-008-collectors`) | local branch; not pushed; no PR; not merged; not deployed | `6b5d88f17bf86648e860415759cf123b0575fc59` |
| 2026-11-20 | CHG-MW-008 review follow-up 2 (injectable names path for synthetic draw tests; committed fake-name fixture; `read_capped` default limit 5_000_000; paywalled draw replaced by unused[0] of its own stratum) | DEV (`dev/chg-mw-008-collectors`) | local branch; not pushed; no PR; not merged; not deployed | this commit on `dev/chg-mw-008-collectors` (rollback `fee8916a40a02f222eed88491bb560c71e7fe190`) |
| 2026-11-20 | CHG-MW-008 review follow-up 3 (runtime lock-hash and coverage checks before any write; `read_capped` 5 MB cap wired into tests; frozen article rows; SameHostRedirectHandler refuses https-to-http and port changes; STATUS: 003 local head ahead of remote 3ea260f, not pushed) | DEV (`dev/chg-mw-008-collectors`) | local branch; not pushed; no PR; not merged; not deployed | this commit on `dev/chg-mw-008-collectors` (rollback `90c06534a0c8a2accf113c9418e5016c0d52904a`) |
| 2026-11-20 | CHG-MW-009 code the locked pilot `neutral_random_v1` draw (172 fetched and coded; 8 new findings; 164 clean; sample size on the site) | DEV (`dev/chg-mw-009-pilot-register` on `4948167`) | local branch; not pushed; no PR; not merged; not deployed | `4948167836d45e6fd2e0d5add4c7db935d44a15c` |
| 2026-11-20 | CHG-MW-010 code the locked phase-2 v1 draw for Daily Maverick, GroundUp and The Citizen (180 fetched and coded; 2 new findings; 178 clean; findings shown, scores gated until owner sign-off that the pilot has been reviewed; Citizen lastmod risk flagged; M&G, IOL and broadcasters parked in `docs/LATER.md`) | DEV (`dev/chg-mw-010-phase2-trio` off `c0cc4dc`) | opened as draft [PR #11](https://github.com/GrokForum/mediawatch-sa/pull/11); under review; not merged to `main`; not deployed. `robots.txt` stays `Disallow: /` and noindex stays | this commit on `dev/chg-mw-010-phase2-trio` (rollback `c0cc4dc79003ee1de1f38bae7b73ffb5d7cf6c5c`) |
| 2026-11-21 | CHG-MW-008 review follow-up 4 (lock provisional badge text with a unit test) | DEV (`dev/chg-mw-008-collectors`) | local branch; not pushed; no PR; not merged; not deployed | this commit on `dev/chg-mw-008-collectors` (rollback `b0973f3610a7612d6ecd58693440ac130110ec0e`) |
| 2026-11-21 | CHG-MW-009 review follow-up (RFC actor n from site scorecards; lock first-unused-from-start wording; persist replacement attempts; isAccessibleForFree tests; check_staged_denylist fails closed if the denylist is missing) | DEV (`dev/chg-mw-009-pilot-register`) | local branch; not pushed; no PR; not merged; not deployed | this commit on `dev/chg-mw-009-pilot-register` |
| 2026-11-21 | CHG-MW-008 merge of CHG-MW-007 review fix `ecb4214` (neutral register wording; 007 status; contradicted-claim wording) | DEV (`dev/chg-mw-008-collectors`) | local merge; not pushed. Last remote head on this branch is draft [PR #7](https://github.com/GrokForum/mediawatch-sa/pull/7) at `00185ff`; not merged; not deployed | `00185ffc1d1310e5fab3f9b5d65c44c5786ea7ce` |
| 2026-11-21 | CHG-MW-009 merge of updated CHG-MW-008 (carries CHG-MW-007 review fix `ecb4214`) | DEV (`dev/chg-mw-009-pilot-register`) | local merge; not pushed. Last remote head on this branch is draft [PR #8](https://github.com/GrokForum/mediawatch-sa/pull/8) at `8e974eb`; not merged; not deployed | `8e974ebfa56764c3ad6cc6d59f3714b7086df8cf` |
| 2026-11-25 | CHG-MW-010 merge of updated CHG-MW-009 at `350c1d0` (carries CHG-MW-007 review fix `ecb4214` and later 008/009 review follow-ups) | DEV (`dev/chg-mw-010-phase2-trio`) | opened as draft [PR #11](https://github.com/GrokForum/mediawatch-sa/pull/11); under review; not merged to `main`; not deployed. `robots.txt` stays `Disallow: /` and noindex stays | `9e7a3427436bac29feb6c5b9f063e292ea559fe8` |
| 2026-11-25 | CHG-MW-010 forward-merge of `origin/main` at `14f60a7` (PRs #7, #8 and #9: CHG-MW-007/008/009 and the later-list are on `main`) | DEV (`dev/chg-mw-010-phase2-trio`) | opened as draft [PR #11](https://github.com/GrokForum/mediawatch-sa/pull/11); under review; not merged to `main`; not deployed. `robots.txt` stays `Disallow: /` and noindex stays | `576f3fa75e0b6f0530be3d4c1a8f7ff4b2e63ea5` |
| 2026-11-25 | CHG-MW-010 review follow-up (gate phase-2 writer scorecards; fetch_draw fail-closed test and phase-2 `--out` default; finding-page signed score is the finding's weight) | DEV (`dev/chg-mw-010-phase2-trio`) | opened as draft [PR #11](https://github.com/GrokForum/mediawatch-sa/pull/11); under review; not merged to `main`; not deployed. `robots.txt` stays `Disallow: /` and noindex stays | this commit on `dev/chg-mw-010-phase2-trio` (rollback `af9ac89ae98cd66b907d2f999abc863302c42f83`) |
| 2026-11-25 | CHG-MW-010 review follow-up 2 (hermetic fetch_draw fail-closed test; `--outlets` required; mixed-writer scorecard helper) | DEV (`dev/chg-mw-010-phase2-trio`) | opened as draft [PR #11](https://github.com/GrokForum/mediawatch-sa/pull/11); under review; not merged to `main`; not deployed. `robots.txt` stays `Disallow: /` and noindex stays | this commit on `dev/chg-mw-010-phase2-trio` (rollback `d9e49bf28858daffe7331cdfce2e4ee25ec12518`) |
| 2026-11-27 | CHG-MW-SEC-01 bump pytest 8.3.4 to 9.2.0 (PYSEC-2026-1845 / CVE-2025-71176) | DEV (`dev/chg-mw-sec-deps-2026-11` on `origin/main` `5ae6eb3`) | opened as draft [PR #12](https://github.com/GrokForum/mediawatch-sa/pull/12); test-only pytest pin 8.3.4 → 9.2.0; `robots.txt` stays `Disallow: /` and noindex stays | this commit on `dev/chg-mw-sec-deps-2026-11` (rollback base `5ae6eb3d8a7c089e6b478fc8bfb7149e73cfa30f`) |
| 2026-11-28 | CHG-MW-012 RFC: ombud and press-council findings per publication, last five years (feasibility; `ombud_ruling` record design; owner decisions recorded on 28 Nov 2026: decision 1 every outlet with good reach that has rulings, with a reach criterion and outlet list, later phases in `docs/LATER.md`; decision 3 rulings are a separate dataset, never merged with the media bias meter; a separate ruling-bias meter added inside the ruling dataset; decisions 2 and 4 to 8 and the outlet and ruling-meter sub-decisions still open; reviewer round: every outlet run through R1 to R4 with a source, stay list grandfathered, redaction rule added; docs only, no code, data or schema) | DEV (`dev/chg-mw-012-ombud-findings` on `origin/main` `ddb7e4d`) | opened as draft [PR #13](https://github.com/GrokForum/mediawatch-sa/pull/13); later commits are pushed only on an owner GO naming the head; `robots.txt` stays `Disallow: /` and noindex stays | this commit on `dev/chg-mw-012-ombud-findings` (rollback base `ddb7e4debb2e5285c4d7fb8fd6263adbddd785f2`) |
| 2026-11-28 | CHG-MW-013 Watch-network footer back-link on every built page | DEV (`dev/chg-mw-013-watch-backlink`) | merged to `main` as squash `b7597325f0ebabf9d8682d919577a3d2c2faf552` (PR #14). The merge is the Pages deploy. `robots.txt` stays `Disallow: /` and noindex stays | revert `b7597325f0ebabf9d8682d919577a3d2c2faf552` on `main` (rollback base `ddb7e4debb2e5285c4d7fb8fd6263adbddd785f2`) |
| 2026-11-28 | CHG-MW-014 E&OE notice on every built page | DEV (`dev/chg-mw-014-eoe-notice`, stacked on RFC-CHG-MW-013 `7c7765904cb30f047d7e8c670f1996d512514922`) | merged to `main` as squash `8ad4ac84d55db140699535159af36e567921e00b` (PR #15), after RFC-CHG-MW-013. The merge is the Pages deploy. `robots.txt` stays `Disallow: /` and noindex stays | revert `8ad4ac84d55db140699535159af36e567921e00b` on `main` (rollback base `b7597325f0ebabf9d8682d919577a3d2c2faf552`) |
| 2026-11-29 | CHG-MW-016 name nine stay-list outlets under R4 and close RFC-012 sub-decision L (keep all; City Press, Rapport, Maroela Media, Moneyweb, GroundUp, BizNews, Daily Investor, EWN, Newsday owner-named; decision dated 28 Nov 2026, reversed and closed 29 Nov 2026); RFC-015 removal dropped and never pushed; docs only | DEV (`dev/chg-mw-016-r4-owner-named` from `origin/main` `1b23ea4`, forward-merged with `8ad4ac84`) | push and PR need an owner GO naming the head; not merged; not deployed. A later merge to `main` is a Pages deploy and needs a named owner GO for that head. `robots.txt` stays `Disallow: /` and noindex stays | this commit on `dev/chg-mw-016-r4-owner-named` (rollback base `8ad4ac84d55db140699535159af36e567921e00b`) |
| 2026-12-01 | CHG-MW-010 forward-merge of `origin/main` at `8e52b362` (PRs #10, #12, #13, #14, #15 and #16: CHG-MW-011, CHG-MW-SEC-01, CHG-MW-012, CHG-MW-013, CHG-MW-014 and CHG-MW-016, plus the PolyForm Noncommercial / CC BY-NC-SA licences, are on `main`) | DEV (`dev/chg-mw-010-phase2-trio`) | opened as draft [PR #11](https://github.com/GrokForum/mediawatch-sa/pull/11); under review; not merged to `main`; not deployed. `robots.txt` stays `Disallow: /` and noindex stays | this commit on `dev/chg-mw-010-phase2-trio` (rollback `53508588475c2482f0449ae1da763a27da58a47f`) |
| 2026-12-01 | CHG-MW-017 add the @twatterbaas finding (Pieter du Toit on kykNET *In Gesprek*, 5 May 2025; purposive News24 register entry; handle only; News24, The Citizen and Nuusweek named without links; Ontlaer and IOL excluded from the named-him list) | DEV (`dev/chg-mw-017-twatterbaas-finding` from `origin/main` `83d76824`) | opened as draft PR #17; under review; not merged; not deployed. A later merge to `main` is a Pages deploy and needs a named owner GO for that head. `robots.txt` stays `Disallow: /` and noindex stays | this commit on `dev/chg-mw-017-twatterbaas-finding` (rollback base `83d76824917c9f046238615969749bd5f41e3660`) |
| 2026-12-02 | CHG-MW-SEC-02 add Content-Security-Policy meta on every built page (baseline M-4; same policy as watch.grokforum.site) | DEV (`dev/chg-mw-sec-02-csp-meta` from `origin/main` `83d76824`) | opened as draft [PR #18](https://github.com/GrokForum/mediawatch-sa/pull/18); not merged to `main`; not deployed. `robots.txt` stays `Disallow: /` and noindex stays | this commit on `dev/chg-mw-sec-02-csp-meta` (rollback base `83d76824917c9f046238615969749bd5f41e3660`) |
| 2026-12-02 | CHG-MW-018 GoatCounter no-JS count pixel (`p=/mediawatch/`) and official "Views for this page" SVG badge on the home page (repo-root stub and generated index, one path); generated CSP `img-src` widened to `img-src 'self' https://grokforum.goatcounter.com`; privacy-page visitor section updated; stub inline `<style>` left in place (no `style-src 'self'` on the stub). noindex and `robots.txt` `Disallow: /` unchanged. Not a live-pixel or public-counter GO. | DEV (`feat/CHG-MW-018-goatcounter-impl` from `origin/main` `0e8236cb`) | local implementation branch; not pushed; not merged; not deployed. `robots.txt` stays `Disallow: /` and noindex stays | 0e8236cb4aff648e395eabd3ed5665b07fb022c4 |
| 2026-12-03 | CHG-MW-019 data-source expansion RFC and complete source register: `data/source_register.json` (17 sources: Politicsweb as OPINION, the nine R4 outlets, seven outlets mapped for free public feeds), live feed, sitemap, robots and paywall status as probed on 3 Dec 2026 with TLS verification on (SABC News Blocked (TLS); City Press closed; Rapport, TimesLIVE mostly locked), staged rollout, and `tests/test_source_register.py`. Actor-level FOR/AGAINST stays the only active meter; the optional left/right meter stays a deferred owner decision, OFF. No collector, site or data change. `robots.txt` stays `Disallow: /` and noindex stays | DEV (`dev/chg-mw-019-source-expansion` from `origin/main` `08e618f8`) | development branch with no push, pull request or deploy requested; not merged. `robots.txt` stays `Disallow: /` and noindex stays | 08e618f8371ea250bc93f5a4984a83f25dd742b1 |
| 2026-12-05 | CHG-MW-021 Move the licences from PolyForm Noncommercial 1.0.0 and CC BY-NC-SA 4.0 to AGPL-3.0 (software) and CC BY-SA 4.0 (data and text), by owner decision of 5 Dec 2026. Verbatim official texts; `COMMERCIAL.md` reworded to offer a separate licence for closed or proprietary use (privacy@grokforum.site); earlier-versions clause. Licence and documentation files only. `robots.txt` stays `Disallow: /` and noindex stays | DEV (`rfc/CHG-MW-021-agpl-ccbysa` from `origin/main` `d8afbc62`) | pull request open; not merged | d8afbc62283382e3ff257532f785e86ba415d1cf |
| 2026-12-05 | CHG-MW-026 Next five sources: Competition Commission media inquiry, MDDA grants, GDELT coverage counts, Reuters Institute reach, archive snapshots. | DEV (`rfc/CHG-MW-022-next-sources`; draft pull request; docs only; merge gated; no deploy) | PENDING REVIEW (revised 6 Dec 2026 for the owner source decisions; RFC only: `changes/RFC-CHG-MW-026.md`; adds no host, dataset, pin or code) | `b9ca59c3285e188cc50c359dde80fd2143cb99f9` (`origin/main` before this change) |
| 2026-12-05 | CHG-MW-022 withhold headlines that identify a private person or a minor (seven articles, redacted at the source; build shows no source link for those items; regression tests and a hashed register). Privacy fix only: no score, finding or method change. `robots.txt` stays `Disallow: /` and noindex stays | DEV (`dev/chg-mw-022-headline-privacy` from `origin/main` `3d296f2e`) | local branch; not pushed; not merged; not deployed. A merge to `main` is a Pages deploy and needs a named owner GO for that head | rollback base `3d296f2e72a62c69fa0d9ff8eb6d0442ce98cb09` |
| 2026-12-05 | CHG-MW-022b follow-up to the headline-privacy review: correct the "0 hits in the tree" wording (true for headline text; 10 tracked files, 33 lines, still carry URL slugs that spell out those headlines; open item); tighten tests (every placeholder has a register row; wider risky-wording regex; slug allowlist); add missing reviewed-and-kept ids; rename the data-only withheld row to a neutral article id. Borderline ids stay kept. The review patch must not be pasted into a PR body. `robots.txt` stays `Disallow: /` and noindex stays | DEV (`dev/chg-mw-022b-headline-privacy-followup` from `ca7d158`) | local follow-up branch; not the Pages deploy candidate; not pushed; not merged; not deployed. The deploy candidate remains `dev/chg-mw-022-headline-privacy` at `ca7d15852a5f87a98c328c272ddbffc314e1b125` and needs a named owner GO | rollback base `ca7d15852a5f87a98c328c272ddbffc314e1b125` |
| 2026-12-05 | CHG-MW-022b owner decision of 5 Dec 2026: keep the source links on all six rendered article pages; the seven headlines stay withheld in the page text; slugs remain in the URLs on the live pages and in the data; a later history-rewrite plan covers the headline text only. The short-lived source-link override and its tests are removed. `robots.txt` stays `Disallow: /` and noindex stays | DEV (`dev/chg-mw-022b-headline-privacy-followup` from `5a34dd7`) | local follow-up branch; not pushed; not merged; not deployed | rollback base `5a34dd74bf54581f32e7617b17fbae43376c8850` |
| 2026-12-05 | CHG-MW-022b owner clarification of 5 Dec 2026, 23:11 SAST: crime is everyone's news; keep the source-link href as the evidence trail, but make our side anonymous. Seven items get a short anonymous summary as the heading (age and crime type allowed; no names, schools or exact places). Visible source-link text for those items is the outlet name and the date; the href is unchanged. Narrow change (anonymised items only); standing rule added to methodology §8. A later history-rewrite plan covers the headline text only. `robots.txt` stays `Disallow: /` and noindex stays | DEV (`dev/chg-mw-022b-headline-privacy-followup` from `80489fc`) | local follow-up branch; not pushed; not merged; not deployed | rollback base `80489fc6775e73a3d444960217feebecd58ef748` |
| 2026-12-06 | CHG-MW-022b owner ruling of 5 Dec 2026, 23:59 SAST: the child-victim item must use a headline-free outlet URL, or attribution only if there is not one. Unauthenticated probes were refused by the outlet (HTTP 403, challenge page), so that page is attribution only (outlet and date, no link); the other five withheld pages keep their links. Flag `child_identifying_slug` on that item only; missing `anonymised` flag added to the frozen withheld row. Standing child rule added to methodology §8. `robots.txt` stays `Disallow: /` and noindex stays | DEV (`dev/chg-mw-022b-headline-privacy-followup` from `2fcf1b9`) | local follow-up branch; not pushed; not merged; not deployed | rollback base `2fcf1b95799dfde64b2907c0ee4b1b55bbb10ce8` |
| 2026-12-06 | CHG-MW-022b owner rulings of 6 Dec 2026, 00:55 and 00:57 SAST: restore the child-victim source link; the owner accepted the legal risk (his words: the story is well known in SA, names too; restore the link). Joint memo open questions recorded: does CPA s154(3) cover a deceased victim, and do proceedings exist when no one is charged. Risk assessed as medium; legal question unsettled; owner was told. Explicit allowlist holds only `A-N24-NRV1-2026W32-1`. Private calibration case 0: no public finding against the outlet (lawyer question not taken up). See `changes/CHG-MW-022-owner-accepted-risk-2026-12-06.md`. Child rule remains the default. `robots.txt` stays `Disallow: /` and noindex stays | DEV (`dev/chg-mw-022b-headline-privacy-followup` from `0bbcdcf`) | local follow-up branch; not pushed; not merged; not deployed | rollback base `0bbcdcfafd916752019604fe276825166422d62d` |
| 2026-12-05 | CHG-MW-022 site-wide data-refresh health line on the generated draft site: stamp is the latest finding/item `data_date` in SAST (midnight), not `built_at_sast`; cadence is unset because the register is not yet published and no refresh routine is defined, so the line does not go amber; same-origin script only; live placeholder `index.html` unchanged; noindex and `robots.txt` `Disallow: /` stay | DEV (`rfc/CHG-MW-022-health-line` from `origin/main` `3d296f2e`) | development branch; not merged; not deployed. `robots.txt` stays `Disallow: /` and noindex stays | 3d296f2e72a62c69fa0d9ff8eb6d0442ce98cb09 |
| 2026-12-05 | CHG-MW-022 reviewer follow-up: Pages workflow allowlist now includes `assets/*.js` so `_site/assets/health-line.js` is accepted; a pytest mirrors that allowlist against the built site. No deploy. |
| 2026-12-06 | CHG-MW-022 owner ruling on limited JS: generated privacy page uses the approved wording (one self-hosted script that only shows how fresh the page is; no network, cookies or storage; the date shows without it); tests require exactly one JS file and that limit. Live placeholder still has no script. No deploy. |
| 2026-12-06 | CHG-MW-022 health-line branch: forward-merge `origin/main` `b9ca59c3285e188cc50c359dde80fd2143cb99f9` (headline privacy, squash of PR #24) so the live anonymous 'Outlet, date' source text, the W32-1 href with rel="nofollow noopener" and the one-id allowlist, and the owner-accepted-risk record stay in full; health-line work remains on top. The health-line RFC is kept as `changes/RFC-CHG-MW-022-health-line.md` so it does not overwrite the merged RFC. No deploy. | DEV (`rfc/CHG-MW-022-health-line` from `origin/main` `b9ca59c3`) | development branch; not merged; not deployed. `robots.txt` stays `Disallow: /` and noindex stays | b9ca59c3285e188cc50c359dde80fd2143cb99f9 |
| 2026-12-06 | CHG-MW-022 health-line branch: drop the extra period in the generated privacy wording ("without it." not "without it.."). Tests fail if the typo returns. No deploy. | DEV (`rfc/CHG-MW-022-health-line`) | development branch; not merged; not deployed | |
| 2026-12-06 | CHG-MW-022 health-line branch: tests pin the sha256 of health-line.js and require a non-empty <time> stamp; the RFC now states that merging to `main` triggers the Pages deploy of the generated site. No merge. | DEV (`rfc/CHG-MW-022-health-line`) | development branch; not merged; not deployed | |
| 2026-12-06 | CHG-MW-022 health-line branch: Pages allowlist is the exact path `_site/assets/health-line.js` (not `assets/*.js`); the visible line is "Data date:" plus the calendar date only, with a date-only `<time datetime>` (no invented midnight). Amber still cannot trigger while the refresh cadence is unset (known item, not fixed here). No merge. | DEV (`rfc/CHG-MW-022-health-line`) | development branch; not merged; not deployed | |
