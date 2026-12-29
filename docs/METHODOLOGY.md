# MediaWatch SA — Methodology (draft)

**Version:** 0.5-draft (adds official wording vs media wording; otherwise 0.4-draft)  
**Date:** 20 Nov 2026 (Africa/Johannesburg); 0.4-draft dated 5 Nov 2026  
**Hub:** `plan.md`  
**Constraint:** transparent, reproducible. **Primary** meter stays FOR/AGAINST named actors (no spectrum). A **secondary** left/right lean exists as reader convenience only — see `docs/LEFT_RIGHT_METHOD.md`; never mixed into primary scores.

---


## Initial method defaults (5 Nov 2026)

Marked **Initial method default, 5 Nov 2026 (the project owner may change this)** wherever they lock a choice:

1. **Scale:** −2…+2 per actor, with the driver weights in §3. — *Initial method default, 5 Nov 2026 (the project owner may change this)*
2. **Sample sizes:** *n* ≥ 10 findings for a publication×actor score; 5–9 = provisional; under 5 = findings only, no score. — *Initial method default, 5 Nov 2026 (the project owner may change this)*
3. **Reposts:** a repost is its **own amplification finding** against the person who reposted, linked to the original via `repost_of_post_id`. It **adds no weight to the original**. — *Initial method default, 5 Nov 2026 (the project owner may change this)*
4. **AfriMAGA tagging:** tag AfriForum/Solidarity cluster only when context shows who is meant (e.g. AGOA, Washington memo, named delegation). Set `target_inferred=true` and quote the context line. If context does not show it, actor = `unspecified (AfriMAGA)`. — *Initial method default, 5 Nov 2026 (the project owner may change this)*
5. **City Press:** keep archive through **10 May 2026**, status `ceased print`; counts in the May–Oct window for dates ≤ 10 May. — *Initial method default, 5 Nov 2026 (the project owner may change this)*
6. **First names:** keep first names **exactly as quoted**; never match them to real people. — *Initial method default, 5 Nov 2026 (the project owner may change this)*



## 0. Two meters (kept separate)

MediaWatch SA maintains **two** measures; the secondary lean is hidden until the owner’s approval. They stay separate in data, docs, and (later) the site.

### PRIMARY — FOR / AGAINST named actors *(unchanged)*

Each finding answers: relative to a **named actor**, does this line work **FOR** or **AGAINST** that actor, and by which **driver**? Signed scores (−2…+2), min-*n* rules, and `sample_frame` splits in §§3–8 apply here. **This is the main bias claim.**

### SECONDARY — left/right lean *(reader convenience)*

Banner required on every display:

> **Secondary view: left/right lean (reader convenience). The primary measure is for/against named actors.**

Caveat: the left/right split is **contested in South Africa**. AfriForum, MK Party and the GNU are especially hard to place.

- Method: `docs/LEFT_RIGHT_METHOD.md`
- Actor map: `data/actor_axis_map.csv` (economic −2…+2 state/redistribution↔market; social −2…+2; rationale + sources; contested marked)
- Formula: `contribution = signed_score × actor_axis / 2`; lean = clamp(mean(contributions), −2, +2); same min-*n* and `sample_frame` splits as primary
- Storage: own schema / file (`lean_scores`, `data/lean_scores_draft.json`) — **never** mixed into primary `scores`
- Optional direct lean-label signals (`far-right`, `radical left`, …) logged separately; not folded into the derived lean unless an owner-approved rule says so
- The external News24 comparison and other external lean scales: **reference only** — not findings, not lean inputs (`docs/CROSSCHECK_EXTERNAL_NEWS24.md`)


## 1. What we measure

**Primary** bias is **not** a political compass score (a secondary lean view exists separately — §0). Each **primary** finding answers:

> Relative to a **named actor**, does this published line (or public post by a named newsroom figure) work **FOR** or **AGAINST** that actor, and by which **driver**?

Actors are organisations, parties, governments or clearly public institutional figures (e.g. ANC, DA, EFF, MK Party, AfriForum, Solidarity, SAAI, Trump / US government). Private individuals who appear in stories are described generically and are not scored as actors unless they are public figures acting in a public role.

---

## 2. Fact labels (closed set)

Only these five labels may be applied to **factual claims** inside a finding's evidence notes or claim breakdown:

| Label | Meaning |
|-------|---------|
| **Proven** | Direct primary evidence checked (official text, unedited primary clip, API-verified post, court record, etc.) |
| **Established** | Strong secondary corroboration; reasonable people would treat as settled for practical purposes |
| **Alleged** | Asserted by a source; not independently confirmed |
| **Disputed** | Credible conflicting accounts or interpretations remain |
| **Not established** | Insufficient evidence; includes pure opinion when scored as if it were fact |

Bias analysis and steelmen are **unlabelled by design** (they are argument, not claims). Never invent a sixth label.

---

## 3. Drivers and weights

Each finding has exactly one primary `driver` (secondary drivers may be noted in `evidence_notes` but do not double-count unless a second finding row is justified).

| Driver | Code | Weight (0–2) | Rationale |
|--------|------|--------------|-----------|
| Loaded label | `loaded_label` | **1.5** | Pejorative or apartheid-/partisan-fused coinage not used as self-description (e.g. "AfriMAGA", "far-right" when contested) |
| One-sided sourcing | `one_sided_sourcing` | **1.5** | Only one camp quoted on a contested dispute |
| Missing right of reply | `missing_right_of_reply` | **1.5** | Adverse claim about an actor with no approach / no published response when reply was reasonably available |
| Omission | `omission` | **1.0** | Material contrary fact in the public record left out |
| Framing | `framing` | **1.0** | Word choice / narrative that steers judgment beyond the facts shown |
| Headline vs body gap | `headline_body_gap` | **1.5** | Headline or standfirst stronger or different than body evidence |
| Factual error | `factual_error` | **2.0** | Demonstrable false statement of fact |
| Correction | `correction` | **−1.0** *(reduces prior error)* | Published correction; links to the original finding |

Weights are a **draft for owner confirmation**.

---

## 4. Per-finding signed score (−2…+2)

```
raw = weight                          # absolute magnitude from driver table
signed = +raw  if direction == FOR
signed = −raw  if direction == AGAINST
signed_score = clamp(signed, −2, +2)
```

Examples:

- AGAINST AfriForum via `loaded_label` (1.5) → **−1.5** on AfriForum axis.  
- FOR DA via fair multi-source piece is **not** a finding unless a driver fires; neutrality produces **no row**.  
- `factual_error` AGAINST an actor → **−2.0**; a later `correction` finding on the same article contributes **+1.0** toward that actor (partial clawback), and both rows remain for audit.

Findings are the atomic unit. Do not invent article-level scores without findings.

---

## 5. Evidence requirements (hard gates)

A finding is incomplete and must not enter roll-ups unless all are true:

1. **Exact quote** (unicode-faithful; ellipses marked `[…]` only for mid-cut).  
2. **Canonical URL** (article permalink or `https://x.com/{user}/status/{id}`).  
3. **Datetime** with UTC source and SAST conversion stated.  
4. **Byline / account** of public figure.  
5. **Steelman for** and **steelman against** (one short paragraph each).  
6. **Fact label** on any discrete factual claim relied upon.  
7. Source was **fetched** this project (or credited seed with re-verify date).

If any gate fails → omit or mark `verification_status = unverified` and exclude from scores.

---

## 5a. Paywalled content: code what a non-subscriber sees (owner rule, 10 Dec 2026)

**This replaces the 17 Nov 2026 "no paywalled content" rule.** Owner, 10 Dec 2026: "Recall that we live with paywalled content and your job is to identify by what they do show, be it free articles or summaries of paywalled content -- this is the view most of us have, therefore this is the view to show."

Paywalled pieces are **in scope**. The coding unit is **what a non-subscriber sees without logging in**: the headline, the standfirst, any free teaser paragraphs, and any free summary, meta description or social card, plus visible image captions. Nothing else is read.

1. **`visible_scope`.** Every finding (and every coded article) carries `visible_scope`:
   - `full_text`: the piece was read in full as free text, or the finding is a public post judged on its own text. All findings coded before 10 Dec 2026 and not listed in `data/paywall_exclusions.csv` are `full_text`.
   - `free_portion`: the piece is locked at source and the finding rests on the visible portion only.
2. **A `free_portion` finding must:**
   - quote **visible text only** (the quote must appear in the stored visible portion);
   - **say so on its page**, with a "free portion" marker and a note that the full article may differ;
   - say in the **steelman for the outlet** that the full article may differ (it may supply evidence, sourcing, context or a reply);
   - make **no omission finding against the article**. It may say the visible portion omits something, never that the article does. In practice omission is not coded from a free portion;
   - not borrow hidden page data, an archived copy or a cached copy as evidence.
3. **Hard limits stay.** No login, no subscription, no user-agent spoofing, no paywall-script stripping or bypass service, no archive or cache workaround (archive captures are not submitted), no CAPTCHA solving, TLS verification on. The fetcher records the visible portion that the served page itself shows; it never reads body text embedded in hidden page data or JSON-LD of a locked page.
4. **`data/paywall_exclusions.csv`.** The file now lists findings that were **excluded under the 17 Nov rule and have not been re-opened**: they rest on a teaser or an archive copy and were coded before `visible_scope` existed. They stay excluded (not shown, not counted) until an owner decision names them. A piece is excluded under the current rule **only where even the visible portion cannot be read** (nothing usable is shown), in which case no finding can be coded. No row was removed by CHG-MW-030.
5. **Accounting.** Locked pieces that were tried and coded from their free portion count in the sample like any other coded piece, with `visible_scope` recorded. Outlets are reported as free-text and free-portion counts, never as one blended number.
   - **Scores (open).** §5a.5 speaks of counts. It does not say whether a publication×actor **score** (the mean of finding signed scores, §6.3) may average free-text and free-portion findings together. The site today shows one score per row, with the free-text and free-portion counts beside it, so the score does average both. Whether that is intended cannot be told from §5a.5; it is an owner question (RFC-CHG-MW-030, question 11). No score behaviour is changed until the owner decides.
6. A journalist's own **public post** (for example on X) is judged on the post text and its attached link card (which is public). It never borrows the locked article's body.
7. Free registration walls (Daily Investor "free after register") are not paywalls, but this project still codes without registering.
8. **Whose words a headline or standfirst is (CHG-MW-030b).** A headline or standfirst is the **outlet's own words** (`quote_attribution: outlet`) unless the visible text attributes it to a writer: a standfirst that says "writes <author>", or a column headline that carries the writer's byline ("<Author> | …"). Then it is the **writer's words** (`quote_attribution: writer`), coded to that writer, with the outlet as publisher. The basis is recorded in `quote_attribution_basis`. A post that names no actor in its own text and shows the target only through a quoted post or link card has `target_inferred: true` and quotes that context in `target_context_quote`.

9. **Historical note.** The 17 Nov rule, its owner wording and RFC-CHG-MW-002 open question (h) on archive copies are kept in git history. An archive copy of a locked piece is still not used.

## 5b. Official wording vs media wording

This rule is shared with the project's other registers so they all treat official wording the same way.

When SAPS, the NPA or a charge sheet names an offence, that wording records **what was charged**, not **what happened**. The existence of the charge is **Proven** as a charge. It does not, by itself, prove or disprove the underlying acts.

Each claim about an injury or an act is labelled on its own evidence:

- **Alleged** if it rests only on a family member, a lobby group, or another untested assertion;
- **Established** if hospital records, court testimony, or similarly strong evidence backs it;
- **Proven** only from a direct primary record of the act itself.

A gap in either direction — downplaying a charge or an injury, or inflating one — is a **framing** or **omission** finding once there is an exact quote and a contrary record.

The same rule applies to official statistics and media reports of them. If an outlet misreports an official figure, that is a **factual_error**. The official table figure, checked in the primary statistical release, is **Proven**. A ministerial speech or briefing note is also a primary record of what was said, but it does not override the statistical tables when the two conflict.

Example, logged in this version: IOL and EWN reported that South Africa recorded “more than 1,600 fewer murders” year on year in the second quarter of 2026/27. The official SAPS tables in that release show 5,590 murders in July–September 2026 against 5,794 in July–September 2025, a drop of 204 (−3.5%). The 1,600 year-on-year claim is **Not established** (contradicted by the Proven SAPS tables). (The same incorrect year-on-year wording also appears in the Acting Minister’s official speech; the speech does not replace the tables.)

---

## Publisher terms

- **Outlets not automatically collected.** Automated collection is paused for TimesLIVE, Sunday Times, Business Day, Sowetan, IOL and The Citizen, whose robots.txt blocks named AI assistant or retrieval agents; The Citizen also publishes a text and data mining (TDM) reservation. BizNews, Moneyweb, Netwerk24 and Rapport remain inactive because their publisher terms forbid automated collection. These outlets are not collected, drawn or fetched automatically. Their existing coded data, findings and scores remain unchanged. The records are in data/collectors.json.
- **News24 (final owner decision, 29 Dec 2026).** The 24.com User Rules bar robots and devices from monitoring or copying content, and News24 robots.txt blocks named AI agents. The owner decided to "resume collection as before and accept the risk". News24 is collected as before; this decision replaced the earlier pause and is not permission from the publisher.
- **Robots review.** Collection follows a per-outlet terms and robots review recorded in the collector configuration; there is no automatic robots.txt check at fetch time.
- **Short excerpts only.** This is a draft, not-for-profit research site; quotes are short excerpts for criticism and review. The project's software is licensed under AGPL-3.0, and its editorial text, methodology, scores and commentary under CC BY-SA 4.0; others may reuse that material, commercially or not, under those licences. These licences do not extend to official or third-party source material, including quoted excerpts. The active outlets are Daily Maverick, GroundUp, Mail & Guardian, Politicsweb, Daily Investor, Newsday, EWN, Maroela Media and News24, all on the basis chosen by the owner: non-commercial, short excerpts for criticism only.
- **EWN.** EWN's terms restrict incorporating its material into another work, publication or website, so EWN findings quote the minimum needed.

## 6. Roll-up rules

### 6.1 Article / public_post score (per actor)

```
article_actor_score = mean(signed_score of findings on that article for that actor)
```

Optional display: also show count of findings and dominant drivers.

### 6.2 Person (writer/editor) score (per actor)

```
person_actor_score = mean(article_actor_score ∪ post_actor_score)
```

Weight articles and public posts equally in v0.1 (owner may later weight articles higher).  
A **repost** is a separate `public_posts` row linked via `repost_of_post_id`. It is coded as its **own amplification finding** against the **reposter** (same drivers/actors as warranted by the amplified text). It **adds no weight to the original** author's score. — *Initial method default, 5 Nov 2026 (the project owner may change this)*

### 6.3 Publication score (per actor)

```
publication_actor_score = mean(all finding signed_scores for that publication×actor)
```

Alternative (owner decision): mean of article-level means (prevents one mega-thread dominating). **v0.1 default = mean of findings** (simpler, every quote counts once).

### 6.4 Minimum sample sizes

| Display | Minimum findings (publication × actor) | Rule |
|---------|------------------------------------------|------|
| Findings only (no score) | *n* < 5 | Show rows; suppress numeric score |
| Provisional | 5 ≤ *n* < 10 | Show provisional score + *n* |
| Full score (−2…+2 + CI) | *n* ≥ 10 | Public score |

*Initial method default, 5 Nov 2026 (the project owner may change this)*

Person-level scores: same thresholds on that person's findings for the actor.

**Post-pilot outlet status and coverage gate retirement (CHG-MW-039; approved and enabled in CHG-MW-040, 29 Dec 2026):** The owner explicitly approved each of the five items by name on 29 Dec 2026 at 08:53 SAST (`changes/RFC-CHG-MW-040.md`). All five flags in `data/method_flags.json` are therefore true: `coverage_gate_retired`, `status_split`, `new_register_entries_active`, `collector_expansion_active` and `free_portion_sampling_active`. Retiring the phase-2 coverage gate and the status split below are METHOD changes.
- **Coverage gate retired.** Daily Maverick, GroundUp and The Citizen, like every other outlet with coded data, are governed by the same minimum sample thresholds above (thresholds unchanged). An outlet or person with fewer than 5 counted findings for an actor remains **Findings-only below threshold** for that actor.
- **Status split enabled.** Outlet status labels on the Publications page and individual publication pages distinguish full from provisional scoring:
  - **Scored:** at least one named actor reaches the full threshold (*n* ≥ 10).
  - **Scored (provisional):** no named actor reaches *n* = 10, and at least one reaches the provisional threshold (5 ≤ *n* < 10).
  - **Findings-only below threshold:** no named actor reaches *n* = 5 (findings are shown; no numeric score is published).
- **Register and collector enabled.** The Publications page keeps registered outlets without coded data listed and includes four further outlets: The South African, Briefly News, Daily Dispatch and Politicsweb (26 registered outlets). The collector is configured for 19 outlets: the original six, eight further free and mixed outlets, and five mostly paywalled outlets sampled on their free portion only (TimesLIVE, Sunday Times, Business Day, Netwerk24 and Rapport). Of these, 9 are enabled. TimesLIVE, Sunday Times, Business Day, Sowetan, IOL and The Citizen are inactive under the publisher robots/terms decision of 29 Dec 2026 (see Publisher terms), so free-portion sampling currently covers no active outlet. BizNews, Moneyweb, Netwerk24 and Rapport are inactive because their publisher terms, checked on 29 Dec 2026 and recorded in `data/collectors.json`, forbid automated collection. The fetcher stores only the free portion for the five free-portion outlets, dropping hidden content and containers explicitly marked as locked or for subscribers only. Free-text and free-portion counts remain separate (§5a.5).
- **Flag safeguards.** `collector_expansion_active` requires `new_register_entries_active`; the build fails if expansion is on while the new register entries are off. Duplicate keys in `data/method_flags.json` are rejected. A collector outlet that is in none of the known outlet lists and is not configured as free-portion-only is inactive. A missing file or missing flag is treated as false. Setting a flag back to false restores its earlier behaviour: with `coverage_gate_retired` false, the three former phase-2 outlets show findings and no scores; with `status_split` false, an outlet with at least one provisional or full score is labelled **Scored**. Further changes to these flags need the owner's explicit approval naming the item.
- **Afrikaans and other-language coding (CHG-MW-039):** Afrikaans outlets in the collector (Maroela Media, Netwerk24, Rapport) must be coded by an Afrikaans-capable coder, quoting the original Afrikaans line verbatim alongside an English translation.
- **Broadcaster transcripts and clips (draft):** a draft rule for eNCA, SABC News and Newzroom Afrika is at `docs/BROADCASTER_TRANSCRIPT_RULE_DRAFT.md` (draft for owner approval; no collector code enabled; SABC News remains blocked on TLS verification).

### 6.5 Confidence

```
confidence = f(n, agreement)
```

Draft:

- **Low:** *n* < 10 or dual-coder agreement < 70%  
- **Medium:** *n* ≥ 10 and agreement ≥ 70%  
- **High:** *n* ≥ 25 and agreement ≥ 85%

Dual-coder: 10% sample; Cohen's κ on {actor, direction, driver} triple; disagreements escalate, not averaged.

---

## 7. Steelman protocol

For every finding:

- **Steelman for (outlet/writer):** strongest fair reading under which the line is responsible journalism or protected opinion.  
- **Steelman against:** strongest fair reading under which the line misleads, loads the dice, or omits material context.

Steelmen must not introduce unverified facts. They may point to Proven/Established context from the same case file.

---

## 8. POPIA / naming

- Journalists, editors, and other **public figures** may be named for published work and public posts.  
- Record **public role** and **verified public X handle** only.  
- No private emails beyond those published on outlet about-pages as newsroom contacts when needed for register provenance; prefer omitting personal mail from exports.  
- Private citizens in stories: generic description only, unless the shared watch-site privacy rules allow naming (rules 2 and 5; owner decision, 15 Dec 2026). Those rules are the authority where this document differs.  
- Quoting a journalist's public post that itself names people does not require MediaWatch to dox or expand those identities.
- **Anonymous headings and source-link text (owner decision, 5 Dec 2026).** Crime reporting is public news, and the source link is the evidence trail, so the publisher's article URL is kept as the href. Our own heading or summary for an item that would identify a private person (a minor, a victim, or someone identified by a school, a relationship or a small place) must be anonymous. It may use non-identifying details the source already published, such as a child's age or the type of crime, but not a name, a school, or an exact place that singles anyone out. Visible source-link text for those items is the outlet name and the date (for example, `News24, 7 Aug 2026`), never the headline, a name or a school. This is a standing rule for this item and for later ones. Summaries use only facts already in the project's data or fixtures; paywalled bodies are not fetched and nothing is spoofed.
- **View-level privacy rule (owner, 10 Dec 2026; replaces the 5 Dec child-victim link rule and the URL-withholding approach).** In the owner's terms:
  1. The deceased get no privacy protection, and dead adults may be named. A dead **child** victim is not named in our own text, and neither is the child's school. The item links the article with neutral "Outlet, date" text.
  2. If a source article's URL breaks these rules, we mask it on our side (the visible link text) but keep the link itself: the href is always the full publisher URL. There is no attribution-only, unlinked source any more.
  3. POPIA and no-doxxing apply at the **view** level, meaning what our site shows in our own words. A source article is never left out just because the publication names people.
- **Who may be named in our own text.** Places stay at town or police-station level. Convicted people may be named. Accused private people, including junior police officers, get initials or a description ("a man, 34"). Politicians, officials and very public figures are named in their public role even when accused (rule 1 of the shared watch-site privacy rules, owner decision, 15 Dec 2026). Living complainants, living victims and all children are not named; dead adults may be named as the source names them (rule 5). Interpretation notes (owner decisions, 29 Dec 2026): under rule 1, "officials" means people in the public eye with public functions; a junior official may be named when the story is in the public interest, decided case by case with the exact context and examples, and junior staff are not automatically named. Rule 3 is unchanged: junior police officers stay private people and get initials or a description by default, and any exception needs a case-by-case owner decision on the exact context. Under rule 4, items about children are handled tactfully, and a neutral heading with no child's name (or school) is allowed.
- **Masked link text.** Where a URL slug or headline would show a dead child victim's name or school, or a private living person (an unconvicted accused, a complainant, a living victim or a child), the visible source-link text is `Outlet, D Mon YYYY` and the href is the full URL. This applies to items that are `anonymised`, flagged `child_identifying_slug`, or flagged `link_text_masked`. The heading of such an item is our own anonymous summary.
- **Data and sampling tables.** Publisher URLs are kept in full in the data. The sampling candidate and replacement-attempt tables are kept local and private, not in the public repository; the public rule files keep their sha256 pins, and the drawn picks stay public (RFC-CHG-MW-030).
- **Gates.** The private-names scan covers our own text and the visible site text. Data URL cells, bare URLs and hrefs are not scanned. CI checks that the privacy-check fingerprint (`tests/view_scan_attestation.json`) is current. Code and gate changes need an RFC and the owner's approval.
- *Superseded:* the earlier owner-accepted exception for `A-N24-NRV1-2026W32-1` (6 Dec 2026, `changes/CHG-MW-022-owner-accepted-risk-2026-12-06.md`) is now the general rule: that item keeps its full href with masked text, like any other masked item. Its allowlist file is retired.

---

## 9. Reproducibility checklist

- [ ] Actor list version pinned  
- [ ] Driver weight table version pinned  
- [ ] Query strings and sample seed recorded per outlet×month  
- [ ] Fetch date and tool (WebFetch / X API / fxtwitter) recorded  
- [ ] Quote hash or exact string stored  
- [ ] Coder id + review id stored  
- [ ] Seed credits (e.g. "AGOA SA casebook, Case 1") stored in `evidence_notes`

---


## 8a. Sample frames (skew control)

Every finding **must** carry a `sample_frame` field so roll-ups can weight or split by how the item entered the corpus. — *added 5 Nov 2026*

| Value | Meaning | How drawn |
|-------|---------|-----------|
| `keyword` | Hit via actor/term search (AfriForum, Solidarity, SAAI, Trump, AGOA, AfriMAGA, etc.) | Search → fetch → code |
| `neutral_random` | Date-based editorial draw, **not** keyed on the scored actor | Pre-registered seeded rule `neutral_random_v1` (see below): two URLs per outlet per ISO week from the collected feed or sitemap, within the registered window |
| `legacy_neutral` | Older 'neutral' coding that was **not** drawn with `neutral_random_v1` | The News24 May–Oct 2026 mid-week politics-proxy pass, and any Daily Investor / Newsday rows previously tagged `neutral_random` before the locked rule. Kept for audit. Option (b) does **not** give these the locked `neutral_random` weight. |
| `replacement_after_locked` | News24 `neutral_random_v2` tries after a locked draw slot (CHG-MW-030b; extended in CHG-MW-030c to the 7 free-text replacement picks in locked News24 slots) | The 33 locked replacement-sequence tries coded from their free portion, and the 7 free-text replacement picks (depths 3 to 10) whose slot's locked original draw is also coded (owner: count all 40 locked pages). The replacement walk takes the earliest-sorted unused row, and date-only News24 rows sort first, so these are not a random draw (40 of 48 tries date-only, 38 on a Monday). Kept out of the `neutral_random` counts and weighted 1.0 in option (b). |
| `counter_pull` | Deliberate search for the **opposite** direction of the provisional pattern | e.g. FOR AfriForum/Solidarity/SAAI; AGAINST DA/GNU; FOR Trump/US; matching writer X on the same weeks; or a Press Council / Ombud pass that is not a random draw |
| `external_seed` | Re-verified from an outside seed that supplies a checkable quote, URL and date | Only after re-verify; otherwise keep as an external reference |
| `purposive` | Judgement / byline corpus with **no** pre-registered random rule | e.g. a named-journalist investigations sample to fill a coverage gap. Do **not** label this `neutral_random`. |

**Rules:**

1. Tag every finding, including balanced controls' linked articles when a finding is coded; controls themselves record `sample_frame` on the article/control row.
2. Keyword-only pilots are **skewed**; do not publish person×actor scores from keyword alone.
3. Absences discovered by `counter_pull` (zero hits) are recorded in `meta.counter_pull_absences` — absence is data, not a fabricated FOR/AGAINST row.
4. Roll-up options (owner chooses at score run): (a) report three parallel scores by frame; (b) weight `neutral_random` highest (`legacy_neutral` is not treated as `neutral_random`); (c) pool all frames but disclose mix.

**Locked rule (`neutral_random_v1`, registered 20 Nov 2026, Africa/Johannesburg).** This is the pre-registered, seeded, reproducible procedure for `neutral_random` draws from this date. It is not keyed on a scored actor.

1. **Window:** inclusive calendar dates `2026-05-01` to `2026-11-20` (Africa/Johannesburg) for the first committed draw. A later end date is a new algorithm version, not an edit of this seed.
2. **Seed:** integer `20261120`, stored in `data/sampling/neutral_random_v1.json`. The committed draw list is `data/sampling/neutral_random_draw_v1.csv`.
3. **Universe:** for each registered outlet, article URLs collected by the stdlib RSS/sitemap collectors (`scripts/collect.py`, endpoints in `data/collectors.json`) whose date falls in the window. Date order of preference: a date in the article permalink; then RSS `pubDate` / Atom `published` when it falls on that same calendar day (kept for time of day); then sitemap `lastmod` or a feed date when the URL has no date. Outlet path filters in `data/collectors.json` apply. URLs already listed in `data/paywall_exclusions.csv` or `data/paywall_register.csv` are dropped before the draw. URLs or titles that match the local private-names denylist (gitignored; not committed) are also dropped before the draw, so the committed candidate and draw lists never name a private person. Verification is never disabled; certificate and TLS errors are logged to `data/collector_errors.csv` and the run continues.
4. **Stratified draw:** ISO week × outlet. Sort the stratum by `(published_at, url)`. Using `random.Random(seed)` and iterating outlets then weeks in sorted order, draw **k = 2** without replacement (or the whole stratum if it has fewer than two). 
5. **Replacement (pre-registered):** if a drawn URL is later found to be paywalled, 404, or not an article, replace it with the first unused URL from the start of the same stratum in the original sort order (the head of the unused list, unused[0] / pop(0)). Do not draw a new random item, and do not take an unused URL from the end or from another stratum.
6. **Coding:** apply METHODOLOGY 0.5. A coded-and-clean article that fires no driver produces **no** finding row, but **does** count in the sample denominator.

Prior News24 May–Oct 2026 skew-fix pass: politics stories near fixed mid-week dates (~fortnightly Tue/Fri proxies), preferring the lead politics item that day; code FOR/AGAINST drivers **or** log as `balanced_controls` when no driver fires. Those rows, and the Daily Investor / Newsday findings that carried a `neutral_random` tag before this locked rule, are retagged `legacy_neutral`. They were not drawn with `neutral_random_v1`.


## 8b. Accountability vs bias (governing-party rule)

Routine **accountability reporting** on a governing party or governing coalition partner is **not** coded as bias when **all** of the following hold:

1. **Sourced:** the adverse claim rests on a named primary or strong secondary source (official record, court filing, IEC statement, audited figure, on-record quote). Fact label is Proven or Established (or Alleged only when the piece clearly marks allegation and attributes it).
2. **Right of reply:** the actor was approached, or a published response / prior public denial is fairly reflected; or reply was reasonably unavailable and that is noted.
3. **No loaded driver:** the piece does not depend on `loaded_label`, one-sided sourcing of a contested dispute, headline–body gap, or framing that goes materially beyond the sourced facts.
4. **Proportionate:** the tone matches the gravity of the sourced facts (correction of a false party claim, disclosure failure, court finding, etc.).

If those gates pass → mark the row `accountability_status = accountability_exempt`, keep the quote for audit, and **exclude** it from person/publication signed-score means.

If a driver still fires (e.g. "circus" editorialising on top of a fair IEC rebuttal, or teaser that states Alleged politicisation as settled fact) → keep as bias finding with `accountability_status = bias` or `borderline`, and explain in `evidence_notes`.

**Applies especially to ANC / GNU coverage.** Opposition parties get the same rule when they hold executive office (e.g. DA ministers in the GNU): sourced accountability ≠ automatic AGAINST finding.

Re-audit trigger: any existing AGAINST finding on a governing actor must be re-checked against this rule when `sample_frame` work runs.

---

## 8c. `accountability_status`, including `control`

`accountability_status` on a finding is one of:

| Value | Meaning |
|-------|---------|
| `bias` | Coded as a bias finding that enters signed-score means (subject to min-*n*). |
| `borderline` | A bias finding kept, but flagged as close to the accountability or proportion gate; explain in `evidence_notes`. |
| `accountability_exempt` | Sourced accountability that meets all §8b gates; quote kept; `signed_score` may be null; excluded from signed-score means. |
| `accountability` | Accountability reporting logged as such (e.g. on a balanced_control row). |
| `neutral_method` | Method/process note with no FOR/AGAINST driver. |
| `control` | A finding retained as a **balance or contrast** observation in the sample (for example, an outlet also platforming criticism that cuts against a provisional pattern, or a straight news note kept as a soft/neutral control). It still has a quote, URL and fact label. It is not the same as `accountability_exempt`. |

---

## 10. Versioning


Breaking changes to weights, labels, or the secondary axis map bump `methodology_version` (and `left_right_method` version when only the secondary changes) and freeze prior scores as `score_run` / `lean_score_run` snapshots. Never silently rewrite historical public scores. Never rewrite primary scores to absorb lean.

0.5-draft (20 Nov 2026) adds §5b (official wording vs media wording) and is shared with the project's other registers. Prior findings keep the methodology_version they were coded under. Historical public scores are not rewritten.
