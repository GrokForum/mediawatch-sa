# MediaWatch SA — Status (5 Nov 2026, Africa/Johannesburg)

## Done

| Deliverable | Path | Notes |
|-------------|------|-------|
| Hub plan | `plan.md` | Publications + sampling, scoring summary, schema drill path, worked example |
| Methodology | `docs/METHODOLOGY.md` | −2…+2 per actor, driver weights, min *n*, confidence, steelman, POPIA |
| SQL schema | `data/schema.sql` | publication → person → article\|public_post → finding (+ score_runs) |
| JSON schema | `data/schema.json` | Same model for website/API validation |
| Publications seed | `data/publications.csv` | 26 outlets, all listed since CHG-MW-040; owner/editor with source URLs + date_checked |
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

**Update, 9 Dec 2026 (CHG-MW-027; reworded 10 Dec 2026, owner input):** The account @AdriaanBasson is no longer on X as of 9 Dec 2026. X shows it as not existing rather than suspended, which points to the account holder closing it (Established). Why it was closed is Not established. Sources: a public X post by a public figure, 9 Dec 2026 13:24 SAST, [link](https://x.com/ErnstRoets/status/2130624601445081330) ("closed his account"; its screenshot shows X's "does not exist" page, not "Account suspended"), and the register's X API check of 9 Dec 2026 (user id 189506833 no longer resolves, so not a handle change). The posts above and every other Basson X finding keep their quotes and fact labels; each now carries a "source no longer on X" note, and the register's record of the posts is dated 5 Nov 2026.

### Related seeds

- **Present seed (gitignored):** `seed/agoa-sa-bias-casebook-2026-11-05.md` (AGOA SA casebook).  
- **Seed sources:** AGOA SA casebook (credited); private seed material is kept out of this repo.
- **External News24 bias meter:** later located; reference only (see the external comparison below). Other preliminary material was checked and not imported.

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

1. **External News24 bias meter** was not yet available.  
2. **Article pilot** (3–5 News24/DM May–Oct 2026 articles) **not done** — deferred; X worked example is primary.  
3. Several editors' **X handles** left blank until API-verified.  
4. Some ownership/EiC cells are **Alleged / Not established** (Maroela, Daily Investor; eNCA/Sowetan need masthead confirm).  
5. AGOA notes #1–8 need **live URL fetch + exact quotes** before scoring.  
6. SQLite DB not yet instantiated from `schema.sql`.  
7. No dual-coder process staffed yet.

---

## Next steps

1. Owner decisions on open questions in `plan.md` §6 (weights, min *n*, RT scoring, actor tagging rule, City Press, external News24 bias meter).  
2. Assess the external News24 bias meter if it becomes available.  
3. Promote AGOA leads #2–4, #6 (near/in window) to full findings.  
4. Run May–Oct 2026 stratified article sample starting with News24.  
5. `sqlite3 data/mediawatch.db < data/schema.sql` and load CSVs/JSON.  
6. POPIA pass on any public export (draft register already limited to public roles).

---

## POPIA (this draft)

**Privacy safeguards:** the initial register met the following privacy conditions.  
Named people are journalists/editors in public roles; X handles only where API-verified from public profiles; quotes are from public posts. No SA IDs, phones, private emails, home addresses, or private-citizen dossiers. Basson's first-name list is preserved only inside his published quote and is not identity-resolved by MediaWatch.


## Pilot update (2026-11-05 08:43 SAST)

- Initial method defaults recorded in `docs/METHODOLOGY.md` + `plan.md` §6 (each marked *Initial method default, 5 Nov 2026*).
- Schema: `target_inferred`, `target_context_quote`, RT `repost_of_post_id` (no weight on original).
- `data/pilot_findings.json` retagged under the initial AfriMAGA/repost rules (9 findings).
- **News24 May–Oct 2026 pilot:** `data/news24_pilot_findings.json` + `.csv` — **38 findings**, 21 X posts, 10 articles (4 balanced controls), recorded for the pilot.
- External News24 bias meter: **not present** at this stage.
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
- Window May–Oct 2026; draft only — no login or publication.

## Paywall recovery pass (2026-11-05 SAST)

Legitimate free recovery on `data/paywall_register.csv` (21 News24 rows): **2 full** (Wayback unlocked), **12 partial** (Wayback paywall shells / OG), **7 still_blocked**. No bypass/login/UA-spoof. Method note: `docs/FREE_ACCESS.md`. Recoded F-N24-FAV-ESKOM-01 evidence/quote from Wayback full body; JG-01/02 remain headline/lede-only (partial).

## External News24 comparison (5 Nov 2026 SAST)

Private external News24 comparison: **0** calls mapped to findings (no checkable examples); **3** kept in `data/external_references.json`. Lean/Ground News axes **not** imported. Kyle Cowan added to `people.csv`; 11 pieces fetched, 7 coded (5 findings + 3 balanced_controls); not a random draw (see `docs/CROSSCHECK_EXTERNAL_NEWS24.md`). See `docs/CROSSCHECK_EXTERNAL_NEWS24.md`.


## Change log

This log describes each change and the earlier commit used as its rollback reference.

| Date (Africa/Johannesburg) | Change | Rollback SHA |
|----------------------------|-------|--------------|
| 2026-11-15 | CHG-MW-001 | `0d88905a569e2f997bbdf7146eb398749ae93c24` |
| 2026-11-15 | CHG-MW-002 | `d3ca635d4ff54e25e287ef3a7249fc9102b57220` (or revert `9515e9ce65d41e74bc090d49237c196d6eb7ecdd`) |
| 2026-11-15 | CHG-MW-001 additional changes | `9515e9ce65d41e74bc090d49237c196d6eb7ecdd` |
| 2026-11-15 | CHG-MW-001 additional changes 2 | `55534683a8ef6134c3a03c4b265e44561288b610` |
| 2026-11-17 | CHG-MW-001 merge (PR #1). PR #1 merged with the project owner’s approval. | tag `snapshot-2026-11-17-pre-pr1` (`0d88905`) |
| 2026-11-17 | CHG-MW-002 site build (generator scaffold, 3-outlet pilot, no-paywall rule). Owner decision (17 Nov 2026, 20:01 SAST): approved merging and switching Pages; search-engine indexing remains disabled. Tests: 24 passed, 2 xfailed (DI/ND driver names). | `d1029af164f1fb8a150360f877e7c58b021ed92c` (revert the merge, or reset to it) |
| 2026-11-19 | CHG-MW-003 nightly build + live check (schedule on pages.yml, artifact log, no contents: write) | `8294282db5e2e9774e89695e8b75e0e4c16a759b` |
| 2026-11-19 | CHG-MW-003 additional changes (pin PyYAML==6.0.2; persist-credentials: false on both checkouts; drop actions: write) | `2c512bba9aadfb14d07fce10b741cfe9632157f0` |
| 2026-11-19 | CHG-MW-003 additional changes 2 (env: for github context in run steps; split DRAFT and noindex fixtures) | `c9efd49a5e5f58af87b5a452bedc8a999f319ade` |
| 2026-11-19 | CHG-MW-003 additional changes 3 (per-page /method/ noindex fixture; parse robots meta with html.parser; DRAFT in visible text only) | `88ffa2ef3468af54b1e08255169487fd8afcaa6e` |
| 2026-11-19 | CHG-MW-004 public data manifest (`_site/manifest.json`, footer stamp, editor source links) | `8294282db5e2e9774e89695e8b75e0e4c16a759b` |
| 2026-11-19 | CHG-MW-004 additional change (documentation wording) | `923418ccb1818c08aca2a1a9c944ad4f2019584d` |
| 2026-11-19 | CHG-MW-004 additional change 2 (documentation update) | `c5924d5ed2655d3cc9c8a3fdb176cf0067ddc740` |
| 2026-11-19 | CHG-MW-004 additional change 3 (test_noindex_everywhere also asserts the visible DRAFT banner on every page) | `8a9b71e4b57febc5b274c7883bde23ced407a16d` |
| 2026-11-19 | CHG-MW-005 privacy page (footer link; owner contact address privacy@grokforum.site in) | `8294282db5e2e9774e89695e8b75e0e4c16a759b` |
| 2026-11-19 | CHG-MW-005 contact address (owner decision (19 Nov 2026): privacy@grokforum.site) | `9da4fb339058ca46b3d39e90df95d6ff9d04d9d9` |
| 2026-11-19 | CHG-MW-005 merge of CHG-MW-004 (stamp + privacy footer; allowed_top has manifest.json and privacy) | `d79d28358e1b981f9c41a7d326fb61025e2faf87` |
| 2026-11-19 | CHG-MW-005 additional change (contact address wording) | `2f224786d7ce865d50c4f2233272c450b06b2c21` |
| 2026-11-19 | CHG-MW-005 additional change 3 (site-wide allowed-email test with decoded variants; honest removal sentence on the privacy page) | `97792ec0380739c43361aa09785c31ed972b968b` |
| 2026-11-19 | CHG-MW-005 merge of updated CHG-MW-004 (visible DRAFT banner asserted on every page) | `259ca1d69359a6351851fbfc96be3cf2cf44f216` |
| 2026-11-19 | CHG-MW-005 additional change 3b (assemble foreign-email fixtures at runtime so the test file has no other email literal) | `9f1d8e4c79255177b426251105ff52700e4163f7` |
| 2026-11-20 | CHG-MW-004 merge of CHG-MW-003 (persist-credentials: false on both checkouts; live check; PyYAML pin) | `79f1ba61aac02607388b14da20685e0591054464` |
| 2026-11-20 | CHG-MW-005 merge of updated CHG-MW-004 (includes CHG-MW-003 persist-credentials and live check) | `e2da734271a17403385ad54f49f6c4b6c4bf71f1` |
| 2026-11-20 | CHG-MW-005 add /privacy/ to live-check SAMPLE_PATHS (privacy page) | `d77e291106e9409e27bc3b8b36be7230540cdb4c` |
| 2026-11-20 | CHG-MW-007 official wording rule (§5b, methodology 0.5-draft) and IOL/EWN Q2 murder-figure findings | `8294282db5e2e9774e89695e8b75e0e4c16a759b` |
| 2026-11-20 | CHG-MW-008 merge of CHG-MW-007 (official wording rule and IOL/EWN findings) onto the 005 stack | `455f27067cdda3be680fadf74ce70ddbccb74c22` |
| 2026-11-20 | CHG-MW-008 collectors, locked neutral_random_v1 sampling, and official driver recode | `be75dedf46442bcdabac04f344aae861787076a6` |
| 2026-11-20 | CHG-MW-008 rebuilt as a single commit on `be75ded` (identical tree to the cleaned 008 work) | `4948167836d45e6fd2e0d5add4c7db935d44a15c` |
| 2026-11-20 | CHG-MW-003 additional changes (fail closed on a cross-host redirect; same-host redirects still followed) | `587f27b2f5c57d4c21db09dd413967c484d26e0a` |
| 2026-11-20 | CHG-MW-004 additional changes (manifest tests use independent hashlib sha256 and require a 40-hex git SHA) | `0964084e03de004383ad1f3ff88e0b682536e1dd` |
| 2026-11-20 | CHG-MW-005 additional changes | `34f81ae93c2fa87cbd580bbffd488366e0521683` |
| 2026-11-20 | CHG-MW-008 additional changes (fail closed on collector errors; lock candidates behind a flag and pin sha256; freeze historical scores; retag nine pre-v1 rows as `legacy_neutral`; option (b) ignores that tag for the v1 weight; frozen-weight note in the recode CSVs; missing space fixed; denylist file required; response size capped) | `6b5d88f17bf86648e860415759cf123b0575fc59` |
| 2026-11-20 | CHG-MW-008 additional changes 2 (injectable names path for synthetic draw tests; committed fake-name fixture; `read_capped` default limit 5_000_000; paywalled draw replaced by unused[0] of its own stratum) | `fee8916a40a02f222eed88491bb560c71e7fe190` |
| 2026-11-20 | CHG-MW-008 additional changes 3 (runtime lock-hash and coverage checks before any write; `read_capped` 5 MB cap wired into tests; frozen article rows; SameHostRedirectHandler refuses https-to-http and port changes) | `90c06534a0c8a2accf113c9418e5016c0d52904a` |
| 2026-11-20 | CHG-MW-009 code the locked pilot `neutral_random_v1` draw (172 fetched and coded; 8 new findings; 164 clean; sample size on the site) | `4948167836d45e6fd2e0d5add4c7db935d44a15c` |
| 2026-11-20 | CHG-MW-010 code the locked phase-2 v1 draw for Daily Maverick, GroundUp and The Citizen (180 fetched and coded; 2 new findings; 178 clean; findings shown, scores gated until the project owner approved publication after assessing the pilot; Citizen lastmod risk flagged; M&G, IOL and broadcasters parked in `docs/LATER.md`) | `c0cc4dc79003ee1de1f38bae7b73ffb5d7cf6c5c` |
| 2026-11-21 | CHG-MW-008 additional changes 4 (lock provisional badge text with a unit test) | `b0973f3610a7612d6ecd58693440ac130110ec0e` |
| 2026-11-21 | CHG-MW-009 additional changes (RFC actor n from site scorecards; lock first-unused-from-start wording; persist replacement attempts; isAccessibleForFree tests; check_staged_denylist fails closed if the denylist is missing) | this commit on `dev/chg-mw-009-pilot-register` |
| 2026-11-21 | CHG-MW-008 merge of CHG-MW-007 additional change `ecb4214` (neutral register wording; 007 status; contradicted-claim wording) | `00185ffc1d1310e5fab3f9b5d65c44c5786ea7ce` |
| 2026-11-21 | CHG-MW-009 merge of updated CHG-MW-008 (carries CHG-MW-007 additional change `ecb4214`) | `8e974ebfa56764c3ad6cc6d59f3714b7086df8cf` |
| 2026-11-25 | CHG-MW-010 merge of updated CHG-MW-009 at `350c1d0` (carries CHG-MW-007 additional change `ecb4214` and later 008/009 additional changes) | `9e7a3427436bac29feb6c5b9f063e292ea559fe8` |
| 2026-11-25 | CHG-MW-010 forward-merge of `origin/main` at `14f60a7` (PRs #7, #8 and #9: CHG-MW-007/008/009 and the later-list are on `main`) | `576f3fa75e0b6f0530be3d4c1a8f7ff4b2e63ea5` |
| 2026-11-25 | CHG-MW-010 additional changes (gate phase-2 writer scorecards; fetch_draw fail-closed test and phase-2 `--out` default; finding-page signed score is the finding's weight) | `af9ac89ae98cd66b907d2f999abc863302c42f83` |
| 2026-11-25 | CHG-MW-010 additional changes 2 (hermetic fetch_draw fail-closed test; `--outlets` required; mixed-writer scorecard helper) | `d9e49bf28858daffe7331cdfce2e4ee25ec12518` |
| 2026-11-27 | CHG-MW-SEC-01 bump pytest 8.3.4 to 9.2.0 (PYSEC-2026-1845 / CVE-2025-71176) | `5ae6eb3d8a7c089e6b478fc8bfb7149e73cfa30f` |
| 2026-11-28 | CHG-MW-012 RFC: ombud and press-council findings per publication, last five years (feasibility; `ombud_ruling` record design; owner decisions recorded on 28 Nov 2026: decision 1 every outlet with good reach that has rulings, with a reach criterion and outlet list, later phases in `docs/LATER.md`; decision 3 rulings are a separate dataset, never merged with the media bias meter; a separate ruling-bias meter added inside the ruling dataset; decisions 2 and 4 to 8 and the outlet and ruling-meter sub-decisions still open; every outlet run through R1 to R4 with a source, stay list grandfathered, redaction rule added; docs only, no code, data or schema) | `ddb7e4debb2e5285c4d7fb8fd6263adbddd785f2` |
| 2026-11-28 | CHG-MW-013 Watch-network footer back-link on every built page. Merged to `main` as squash `b7597325f0ebabf9d8682d919577a3d2c2faf552`. | revert `b7597325f0ebabf9d8682d919577a3d2c2faf552` on `main` (rollback base `ddb7e4debb2e5285c4d7fb8fd6263adbddd785f2`) |
| 2026-11-28 | CHG-MW-014 E&OE notice on every built page. Merged to `main` as squash `8ad4ac84d55db140699535159af36e567921e00b`. | revert `8ad4ac84d55db140699535159af36e567921e00b` on `main` (rollback base `b7597325f0ebabf9d8682d919577a3d2c2faf552`) |
| 2026-11-29 | CHG-MW-016 name nine stay-list outlets under R4 and close RFC-012 sub-decision L (keep all; City Press, Rapport, Maroela Media, Moneyweb, GroundUp, BizNews, Daily Investor, EWN, Newsday owner-named; decision dated 28 Nov 2026, reversed and closed 29 Nov 2026); RFC-015 removal dropped and not implemented; docs only | `8ad4ac84d55db140699535159af36e567921e00b` |
| 2026-12-01 | CHG-MW-010 forward-merge of `origin/main` at `8e52b362` (PRs #10, #12, #13, #14, #15 and #16: CHG-MW-011, CHG-MW-SEC-01, CHG-MW-012, CHG-MW-013, CHG-MW-014 and CHG-MW-016, plus the PolyForm Noncommercial / CC BY-NC-SA licences, are on `main`) | `53508588475c2482f0449ae1da763a27da58a47f` |
| 2026-12-01 | CHG-MW-017 add the @twatterbaas finding (Pieter du Toit on kykNET *In Gesprek*, 5 May 2025; purposive News24 register entry; handle only; News24, The Citizen and Nuusweek named without links; Ontlaer and IOL excluded from the named-him list) | `83d76824917c9f046238615969749bd5f41e3660` |
| 2026-12-02 | CHG-MW-SEC-02 add Content-Security-Policy meta on every built page (baseline M-4; same policy as watch.grokforum.site) | `83d76824917c9f046238615969749bd5f41e3660` |
| 2026-12-02 | CHG-MW-018 GoatCounter no-JS count pixel (`p=/mediawatch/`) and official "Views for this page" SVG badge on the home page (repo-root stub and generated index, one path); generated CSP `img-src` widened to `img-src 'self' https://grokforum.goatcounter.com`; privacy-page visitor section updated; stub inline `<style>` left in place (no `style-src 'self'` on the stub). noindex and `robots.txt` `Disallow: /` unchanged. This did not authorise a live counter. | 0e8236cb4aff648e395eabd3ed5665b07fb022c4 |
| 2026-12-03 | CHG-MW-019 data-source expansion RFC and complete source register: `data/source_register.json` (17 sources: Politicsweb as OPINION, the nine R4 outlets, seven outlets mapped for free public feeds), live feed, sitemap, robots and paywall status as probed on 3 Dec 2026 with TLS verification on (SABC News Blocked (TLS); City Press closed; Rapport, TimesLIVE mostly locked), staged rollout, and `tests/test_source_register.py`. Actor-level FOR/AGAINST stays the only active meter; the optional left/right meter stays a deferred owner decision, OFF. No collector, site or data change. `robots.txt` stays `Disallow: /` and noindex stays | 08e618f8371ea250bc93f5a4984a83f25dd742b1 |
| 2026-12-05 | CHG-MW-021 Move the licences from PolyForm Noncommercial 1.0.0 and CC BY-NC-SA 4.0 to AGPL-3.0 (software) and CC BY-SA 4.0 (data and text), by owner decision of 5 Dec 2026. Verbatim official texts; `COMMERCIAL.md` reworded to offer a separate licence for closed or proprietary use (privacy@grokforum.site); earlier-versions clause. Licence and documentation files only. `robots.txt` stays `Disallow: /` and noindex stays | d8afbc62283382e3ff257532f785e86ba415d1cf |
| 2026-12-05 | CHG-MW-022 withhold headlines that identify a private person or a minor (seven articles, redacted at the source; build shows no source link for those items; regression tests and a hashed register). Privacy fix only: no score, finding or method change. `robots.txt` stays `Disallow: /` and noindex stays | rollback base `3d296f2e72a62c69fa0d9ff8eb6d0442ce98cb09` |
| 2026-12-05 | CHG-MW-022b headline-privacy clarification: correct the "0 hits in the tree" wording (true for headline text; 10 tracked files, 33 lines, still carry URL slugs that spell out those headlines; open item); tighten tests (every placeholder has a register row; wider risky-wording regex; slug allowlist); add missing ids for items assessed and retained; rename the data-only withheld row to a neutral article id. Borderline ids stay kept. `robots.txt` stays `Disallow: /` and noindex stays | rollback base `ca7d15852a5f87a98c328c272ddbffc314e1b125` |
| 2026-12-05 | CHG-MW-022b owner decision of 5 Dec 2026: keep the source links on all six rendered article pages; the seven headlines stay withheld in the page text; slugs remain in the URLs on the live pages and in the data; a later history-rewrite plan covers the headline text only. The short-lived source-link override and its tests are removed. `robots.txt` stays `Disallow: /` and noindex stays | rollback base `5a34dd74bf54581f32e7617b17fbae43376c8850` |
| 2026-12-05 | CHG-MW-022b owner clarification of 5 Dec 2026, 23:11 SAST: crime is everyone's news; keep the source-link href as the evidence trail, but make our side anonymous. Seven items get a short anonymous summary as the heading (age and crime type allowed; no names, schools or exact places). Visible source-link text for those items is the outlet name and the date; the href is unchanged. Narrow change (anonymised items only); standing rule added to methodology §8. A later history-rewrite plan covers the headline text only. `robots.txt` stays `Disallow: /` and noindex stays | rollback base `80489fc6775e73a3d444960217feebecd58ef748` |
| 2026-12-06 | CHG-MW-022b owner ruling of 5 Dec 2026, 23:59 SAST: the child-victim item must use a headline-free outlet URL, or attribution only if there is not one. Unauthenticated probes were refused by the outlet (HTTP 403, challenge page), so that page is attribution only (outlet and date, no link); the other five withheld pages keep their links. Flag `child_identifying_slug` on that item only; missing `anonymised` flag added to the frozen withheld row. Standing child rule added to methodology §8. `robots.txt` stays `Disallow: /` and noindex stays | rollback base `2fcf1b95799dfde64b2907c0ee4b1b55bbb10ce8` |
| 2026-12-06 | CHG-MW-022b owner rulings of 6 Dec 2026, 00:55 and 00:57 SAST: restore the child-victim source link; the owner accepted the legal risk (his words: the story is well known in SA, names too; restore the link). Joint memo open questions recorded: does CPA s154(3) cover a deceased victim, and do proceedings exist when no one is charged. Risk assessed as medium; legal question unsettled; owner was told. Explicit allowlist holds only `A-N24-NRV1-2026W32-1`. Private calibration case 0: no public finding against the outlet (lawyer question not taken up). See `changes/CHG-MW-022-owner-accepted-risk-2026-12-06.md`. Child rule remains the default. `robots.txt` stays `Disallow: /` and noindex stays | rollback base `0bbcdcfafd916752019604fe276825166422d62d` |
| 2026-12-05 | CHG-MW-022 site-wide data-refresh health line on the generated draft site: stamp is the latest finding/item `data_date` in SAST (midnight), not `built_at_sast`; cadence is unset because the register is not yet published and no refresh routine is defined, so the line does not go amber; same-origin script only; live placeholder `index.html` unchanged; noindex and `robots.txt` `Disallow: /` stay | 3d296f2e72a62c69fa0d9ff8eb6d0442ce98cb09 |
| 2026-12-05 | CHG-MW-022 additional changes: Pages workflow allowlist now includes `assets/*.js` so `_site/assets/health-line.js` is accepted; a pytest mirrors that allowlist against the built site. No deploy. | — |
| 2026-12-06 | CHG-MW-022 owner ruling on limited JS: generated privacy page uses the approved wording (one self-hosted script that only shows how fresh the page is; no network, cookies or storage; the date shows without it); tests require exactly one JS file and that limit. Live placeholder still has no script. No deploy. | — |
| 2026-12-06 | CHG-MW-022 health line: forward-merge `origin/main` `b9ca59c3285e188cc50c359dde80fd2143cb99f9` (headline privacy, squash of PR #24) so the live anonymous 'Outlet, date' source text, the W32-1 href with rel="nofollow noopener" and the one-id allowlist, and the owner-accepted-risk record stay in full; health-line work remains on top. The health-line RFC is kept as `changes/RFC-CHG-MW-022-health-line.md` so it does not overwrite the merged RFC. No deploy. | b9ca59c3285e188cc50c359dde80fd2143cb99f9 |
| 2026-12-06 | CHG-MW-022 health line: drop the extra period in the generated privacy wording ("without it." not "without it.."). Tests fail if the typo returns. No deploy. |  |
| 2026-12-06 | CHG-MW-022 health line: tests pin the sha256 of health-line.js and require a non-empty <time> stamp; the RFC now states that merging to `main` triggers the Pages deploy of the generated site. No merge. |  |
| 2026-12-06 | CHG-MW-022 health line: Pages allowlist is the exact path `_site/assets/health-line.js` (not `assets/*.js`); the visible line is "Data date:" plus the calendar date only, with a date-only `<time datetime>` (no invented midnight). Amber still cannot trigger while the refresh cadence is unset (known item, not fixed here). No merge. |  |
| 2026-12-09 | CHG-MW-027 mark the 21 Basson X findings (16 on the built site) "source no longer on X" with the quote kept from the register's record of 5 Nov 2026; complete three repost texts from the live originals (read 9 Dec 2026); note on the person record and page that the account is no longer on X (closed by its holder Established; why Not established; wording revised 10 Dec 2026). Quotes, links and fact labels unchanged. Companion proposal RFC-CHG-MW-028 (structured source-availability field for all findings) is Proposed only. | `02d996600689c5468b7a66ec184044b865f8d208` |
| 2026-12-10 | CHG-MW-027b update to CHG-MW-027, reworded on owner input: the person note and the finding and post notes now say the account is no longer on X and that X shows it as not existing rather than suspended, which points to the account holder closing it (Established); why it was closed is Not established. Malformed post timestamps now fail the build instead of falling back silently. RFC corrections: quote pinning by sha256; the Basson writer's item list also gained a date. | `02d996600689c5468b7a66ec184044b865f8d208` |
| 2026-12-10 | CHG-MW-030 data run 20 Nov–10 Dec 2026: pre-registered `neutral_random_v2` (seed 20261210, 48 slots); News24 collector moved to Arc dated sitemaps; fetcher now rejects News24 `paywall_access` locked pages and bare home pages; 48 free articles coded (45 clean, 3 Newsday findings) and the tracked X timelines read (7 post findings). Newsday DA moves to provisional (*n*=5). Indexing stays off. | `02d996600689c5468b7a66ec184044b865f8d208` |
| 2026-12-10 | CHG-MW-030 revision 2, owner rule of 10 Dec 2026 (code what a non-subscriber sees; replaces the 17 Nov no-paywall rule): new `visible_scope` field (`full_text` or `free_portion`); the fetcher captures the visible portion of locked pages; METHODOLOGY §5a, PAYWALLS and FREE_ACCESS rewritten; 42 locked News24 pages coded from their free portion (3 column findings, 39 clean) plus 1 post finding; the 20 old exclusions are untouched; free-portion findings say so on their pages. | `02d996600689c5468b7a66ec184044b865f8d208` |
| 2026-12-10 | CHG-MW-030b, privacy update to revision 2: 27 v2 URLs (8 withheld crime, private-person or child items, 10 that name the same people, 9 that match the local names lists) are replaced by the News24 date-id tail and a salted hash, with the full URLs and salt kept local; candidates and draw hashes re-pinned (as-drawn hashes kept); salted register rows; per-item slug allowlist; a local names scan over data and the built site; X post fetch times corrected; one steelman wording fix. All 40 locked News24 pages count (owner, 10 Dec). The v1 slugs already on `main` are a separate change. Indexing stays off. | `a7374f8274b7893b52d99474974f4f850214cd90` |
| 2026-12-10 | CHG-MW-030b additional privacy protection: withheld v2 URLs become `withheld-<16 hex>` HMAC tokens with no tail (the CHG-MW-032 scheme); withheld rows lose source URL, title, byline and exact date (ISO week only); 28 rows withheld; unsalted as-drawn hashes replaced by keyed ones; draw still reproduces from the local tables; crime/child-word and all-slug withholding scripted as a one-step switch, not applied (owner decision); adversarial re-identification check recorded with one residual (replacement try order); the 33 extra locked tries and their 3 findings tagged `replacement_after_locked`, outside the `neutral_random` counts, with the selection effect disclosed; free-text and free-portion counts shown separately; PDT-04 target inferred; attribution rule (METHODOLOGY §5a.8); shared name matcher and privacy-check fingerprint (CI fails when stale); cheap CI tamper checks against a frozen manifest. Indexing stays off. | `42c87d4a802eb8e1410817e26be13f99e87bfbd3` |
| 2026-12-10 | CHG-MW-030c, rebuild under the owner privacy rule of 10 Dec 2026 (view-level privacy; full source links kept, only our link text masked; replaces the 5 Dec child-victim link rule and the URL-withholding approach): one fresh commit from `origin/main` carrying the 20 Nov–10 Dec data run, with the 28 withheld v2 URLs restored in full and plain hash pins; candidate and replacement-attempt tables (v1 and v2) no longer tracked, kept local and private (owner, option A; v1 pin stays at 132469fa; no history rewrite); masked 'Outlet, date' link text with full href; slug and names gates moved to the view level with a privacy-check fingerprint; kept from the 030b additional changes: `replacement_after_locked` frame, free-text/free-portion split, METHODOLOGY §5a.8, PDT-04 target, CI manifest checks. Indexing stays off. | `a7374f8274b7893b52d99474974f4f850214cd90` |
| 2026-12-10 | CHG-MW-030c corrections: 7 free-text News24 v2 replacement picks (depths 3 to 10) and their 7 coded-clean controls re-tagged from `neutral_random` to `replacement_after_locked`, so News24 v2 has 8 `neutral_random` pages (one per slot) and 40 `replacement_after_locked`; no finding changes; new `tests/test_semantic_ci.py` (no local files) fails on a replacement pick re-tagged `neutral_random`, an edited v2 draw row (pin `draw_sha256` in the v2 rule file), PDT-04 `target_inferred` reverted, or `quote_attribution` removed; `detect_paywalled` no longer skips a free-portion finding: it runs the paywall-register check and fails the build on a conflict; METHODOLOGY §5a.5: whether a score may average free text and free portion is left as an owner question; RFC notes CHG-MW-032 dropped (this change owns the v1 pin 132469fa) and that 029b is rebuilt on top; `is_locator` now `fullmatch`es a whole URL or path, so text after a leading URL is scanned; the two slug tests strip URLs from text cells (rule 2); RFC states the CI privacy-check record is only a freshness fingerprint, not proof that the scan was honest; restored-candidate count reconciled (27 against `42c87d4`, 28 against `e819224`); public role of the person in `A-DM-NRV1-2026W24-2` recorded with sources, owner question 12. | — |
| 2026-12-15 | CHG-MW-034 weekly data run 10–15 Dec 2026: pre-registered `neutral_random_v4` (seed 20261215, 24 slots, two ISO-week strata, k=2); 24 pages coded (24 clean, 0 findings; one proposed Newsday headline finding not recorded); tracked X timelines read (0 post findings; the Editor-in-chief of News24 is no longer on X); one crime and bereaved-family item shown under a neutral summary; Newsday's President actor stays findings-only (*n*=4), as on `origin/main`. Indexing stays off. | `7e364897731a4b68e498d1424509bb28bd811ede` |
| 2026-12-20 | CHG-MW-035 Wave 2 shared groundwork: builder writes `/sitemap.xml` (Sitemap 0.9, every public HTML page, `<lastmod>` = data date; excludes `404.html`, `changes/`, `data/`) and `/llms.txt` (DRAFT, not indexed; AGPL-3.0 / CC BY-SA 4.0; contact `privacy@grokforum.site`); `manifest.json` gains `site_id`, `data_as_of`, `cadence_days` (null: no agreed cadence), `indexable: false`, `methodology_url`, and `geo_key_status: exempt_optional` (geography optional, RFC-WD-004; no `geo-ref.lock.json`); Pages allowlist adds the two exact root paths. Ten shared privacy rules stay staged in CHG-MW-033. `robots.txt` stays `Disallow: /` and noindex stays | rollback base `7e364897731a4b68e498d1424509bb28bd811ede` |
| 2026-12-22 | CHG-MW-036 weekly data run 15–22 Dec 2026: pre-registered `neutral_random_v5` (seed 20261222, 22 slots, two ISO-week strata, k=2; GroundUp published 0 articles in 2026-W52); 22 pages coded (20 clean, 2 findings: `F-ND-NRV5-01` AGAINST ANC on Newsday, `F-DM-NRV5-01` AGAINST Trump / US government on Daily Maverick); tracked X timelines read (81 Daily Investor desk, 58 Newsday desk, 0 each for four journalists/hosts, 0 post findings; the Editor-in-chief of News24 is no longer on X); one regional-court sentencing item shown under a neutral summary; Newsday's ANC actor moves to *n*=10 (scored). | `36cde1904839271e0fa2079667cf0e3ba7e8eb08` |
| 2026-12-29 | CHG-MW-037 weekly Monday cadence, backlog fold-in (033–036), shared watch-site style header/footer alignment (spec sha256 `be5561d8`), owner 29 Dec rule 1/4 interpretation notes, and weekly data run 22–29 Dec 2026 (`neutral_random_v6`, seed 20261229, 18 pages coded: 17 clean, 1 finding `F-DM-NRV6-01` AGAINST Trump / US government on Daily Maverick; 0 X post findings; 0 headlines withheld); `data_cadence` set to `weekly` and `cadence_days` to 7; banner and `/method/` state "updated weekly, normally on Monday mornings (SAST)". No schedule enabled. Indexing stays off. | `7e364897731a4b68e498d1424509bb28bd811ede` |
| 2026-12-29 | CHG-MW-037 corrections: `F-DM-NRV6-01` corrected to `loaded_label` weight 1.5 and signed score −1.5; added `F-DM-NRV6-02` AGAINST Ernst Roets (primary target) and `F-DM-NRV6-03` AGAINST Lex Libertas, so v6 has 18 pages coded, 17 clean and 3 findings; driver-weight test added; rule 3 retained explicitly in the rule 1 interpretation note; DRAFT banner changed to `div`. no new schedule added; the existing nightly deploy cron in pages.yml is unchanged. Indexing stays off. | `7e364897731a4b68e498d1424509bb28bd811ede` |
| 2026-12-29 | CHG-MW-038 Publications view after the pilot: the Publications page lists all 22 registered outlets, with one cumulative table over every coded sample (earlier coding, `neutral_random_v1`, `v2`, `v4`, `v5`, `v6`, error watch, public posts), a per-sample breakdown, a status per outlet (Scored / Findings-only below threshold / Scores held by the coverage gate / Not yet collected / Closed) and the data-as-of date; all counts generated from data; outdated pilot framing removed; phase-2 sentence says "coded samples". No scoring, method or collector change: the phase-2 coverage gate stays until an owner decision, and retiring it, status wording and the source-expansion order are listed as unresolved questions in the RFC. Indexing stays off. | `96c320b5a2a2ad8df28614e58068c4b81c3aed34` |
| 2026-12-29 | CHG-MW-039 post-pilot recommendations (seven proposals, 29 Dec 2026; not decisions at that date). Retiring the phase-2 coverage gate and the Scored / Scored (provisional) / Findings-only status split are METHOD changes that take effect only with the owner's explicit approval naming them; the 13 collector outlets, the 4 new register entries and free-portion sampling likewise take effect only with the owner's explicit approval naming them. `data/method_flags.json` has a separate flag for the coverage gate retirement, the status split, the new register entries, the collector expansion and free-portion sampling; all default to false (the behaviour on `main`) and each flips only on the owner's explicit approval naming that item. Proposals: retire the phase-2 coverage gate so Daily Maverick, GroundUp and The Citizen use the normal n thresholds; split outlet status into "Scored" (n >= 10) and "Scored (provisional)" (n 5-9); separate free-text and free-portion counts per METHODOLOGY §5a.5; exclude pre-10-Dec paywalled/teaser/Wayback rows without shown findings and deduplicate canonical article URLs (a URL in several samples counts in the earliest draw, then by sample name; earlier coding first); enforce free-portion-only storage in the fetcher; derive breakdown samples dynamically and list coded outlets by count; expand `data/collectors.json` to 19 outlets (+8 free/mixed, +5 free-portion-only after fresh 29 Dec access checks with TLS on); add The South African, Briefly News, Daily Dispatch and Politicsweb to `data/publications.csv` (26 outlets); draft broadcaster transcript/clip rule (`docs/BROADCASTER_TRANSCRIPT_RULE_DRAFT.md`, SABC News TLS failure re-confirmed); update manifest counts/window and coverage plan page. | `ee17398475972ddb326fa7dc6c11cff559a65372` |
| 2026-12-29 | CHG-MW-040 method-flag flip: the owner approved each of five items by name on 29 Dec 2026 at 08:53 SAST; all five flags in `data/method_flags.json` are true. The phase-2 coverage gate is retired with unchanged thresholds; outlet status is split into "Scored" and "Scored (provisional)"; 26 registered outlets are listed; 19 collector outlets are enabled, including 5 free-portion-only outlets whose fetcher stores only the free portion. With current data no new numeric score appears, because Daily Maverick, GroundUp and The Citizen are below n = 5 for every actor; Daily Investor changes label from "Scored" to "Scored (provisional)". Item 7, the broadcaster rule, remains a draft. Also: unknown collector outlets fail closed, duplicate flag keys are rejected, and collector expansion requires the new register entries. This enables the proposals recorded in CHG-MW-039 (PR #31, `525adca4`). See `changes/RFC-CHG-MW-040.md`. | `525adca40218de31b1cc604f862b072e2d49adae` |
| 2026-12-29 | CHG-MW-040 corrections: the free-portion reader drops hidden content and explicitly locked containers; publisher terms recorded for all 13 new collector outlets; BizNews, Moneyweb, Netwerk24 and Rapport are inactive in the collector because their terms forbid automated collection, leaving 15 of 19 configured collector outlets active; coverage text mentions free-portion sampling and a test checks the RFC-040 supersession wording. | `525adca40218de31b1cc604f862b072e2d49adae` |
| 2026-12-29 | CHG-MW-042 outlet terms decisions: following the owner's decisions of 29 Dec 2026 at 10:02 SAST, automated News24 collection is paused and new News24 articles are added by manual reading only; existing News24 data, findings and scores remain. No permission request to Media24. Mail & Guardian, Politicsweb, IOL, TimesLIVE, Sunday Times, Business Day, Sowetan and EWN continue on a non-commercial basis with short excerpts for criticism. 14 of 19 configured collector outlets are active. See changes/RFC-CHG-MW-042.md. | 3be0d9629abd7ff751cc895a524487b5dc84d5fe |
| 2026-12-29 | CHG-MW-042, the owner's final decisions of 29 Dec 2026 at 10:24 SAST: News24 resumes automated collection as before, with the owner accepting the risk; automated collection is paused for TimesLIVE, Sunday Times, Business Day, Sowetan, IOL and The Citizen. The earlier decision at 10:02 SAST had paused News24 collection and limited it to manual reading. Nine of 19 configured collector outlets are active; no active outlet uses free-portion-only sampling. Existing data, findings and scores and all method flags are unchanged. See changes/RFC-CHG-MW-042.md. | 3be0d9629abd7ff751cc895a524487b5dc84d5fe |
| 2026-12-29 | CHG-MW-042 wording clarification: the coverage page and methodology now state that there is no automatic robots.txt check at fetch time; method wording on the site and its licences aligned with COMMERCIAL.md; The Citizen and IOL marked as historical on the coverage page; RFC cites the prior legal research and records the deferred missing-entry issue under known issues. No collector logic change. | 3be0d9629abd7ff751cc895a524487b5dc84d5fe |
| 2026-12-29 | CHG-MW-043 neutral wording for the site, documentation and data notes, with automated checks for public wording | `f200d63ee494a69923c6d09c720476498285282f` |
