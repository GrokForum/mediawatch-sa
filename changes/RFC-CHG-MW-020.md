# RFC-CHG-MW-020 — Non-commercial licence: confirm the live set, add an earlier-versions clause, close scope gaps (RFC-only)

**Superseded:** by CHG-MW-021 (5 Dec 2026). The owner chose AGPL-3.0 and CC BY-SA 4.0 instead of the PolyForm Noncommercial / CC BY-NC-SA set this draft describes. Kept as history; do not implement.
**Status:** DRAFT — RFC text only. No licence file is changed, nothing is implemented, reviewed, merged or deployed.
**Environment:** DEV — branch `rfc/non-commercial-licence-update` in GrokForum/mediawatch-sa, cut from `origin/main` `08e618f8371ea250bc93f5a4984a83f25dd742b1`. Does not point at a production host, database, mailbox or DNS. This RFC changes no `LICENSE`, `LICENSE-DATA` or `COMMERCIAL.md`; the proposed texts are quoted below for the owner to approve or change. Any implementation, merge or publish needs a separate pull request and a quoted owner GO on the exact head. This RFC does not authorise a push, pull request, merge or deploy.
**Pre-change SHA (rollback base):** `08e618f8371ea250bc93f5a4984a83f25dd742b1` (`origin/main` when this RFC started, 3 Dec 2026, Africa/Johannesburg).
**Date:** 3 Dec 2026 (Africa/Johannesburg)
**Repo:** https://github.com/GrokForum/mediawatch-sa (PUBLIC, repository and site source). Live host (unchanged by this RFC): https://mediawatch.grokforum.site/
**Owner ask:** t1005u ("Do A through E"), carrying the owner's licence intent of 29 and 30 Nov 2026 (restated below).

**Why RFC-CHG-MW-020:** `changes/` holds `RFC-CHG-MW-001` to `-005`, `-007` to `-014`, `-016` to `-018`, `-SEC-01` and `-SEC-02`, and `INC-MW-001`. `-006` and `-015` are unused gaps; `-019` is claimed by the data-source expansion RFC, so `-020` is the next free id and no remote branch or open pull request uses it.

Rollback is git: leave this branch unmerged, or check out `08e618f8`. The live site and every live licence file are unchanged by this RFC.

## Owner intent (29 and 30 Nov 2026, as given)

1. Free **non-commercial** use of the code, the data and the text, with clear credit to **grokforum.site**.
2. Any **commercial or for-profit** use needs a **written commercial licence agreement** that gives the publisher a share. Contact: **privacy@grokforum.site**.
3. **Not retroactive.** Copies already published under an earlier MIT (code) or CC BY 4.0 (data and text) licence stay under those licences for those earlier commits and releases. The new licence applies from the point it is adopted.
4. RFC first: exact proposed texts go in an RFC for the owner to pick or approve before any live licence file changes.

## Current state (verified 3 Dec 2026 at `08e618f8`)

The owner's intent (items 1 and 2) is **already live** on `main` of this repository. This RFC therefore does not propose a first licence. It records what is there, and proposes the remaining delta.

- `LICENSE`: PolyForm Noncommercial License 1.0.0, official text unchanged, with a project header ("Copyright (c) 2026 grokforum.site", "Required Notice: Credit: grokforum.site (https://grokforum.site)") and a "Scope by path" list.
- `LICENSE-DATA`: Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0), official text unchanged, attribution "Credit: grokforum.site (https://grokforum.site)", with a "Scope by path" list.
- `COMMERCIAL.md` (950 bytes): free non-commercial use with credit; commercial use needs a written licence that includes a revenue share for the licensor (grokforum.site); contact privacy@grokforum.site.
- `README.md`: a "Licence" section that summarises the above.
- Added to `main` on 30 Nov 2026 by commit `8e52b362`, after four review rounds on the branch `rfc/licence-noncommercial`.

Checks run on this repository on 3 Dec 2026:

- `git log -S` for "MIT License" and for "CC BY 4.0" / "Attribution 4.0" across all refs finds no earlier MIT or CC BY 4.0 licence file or notice committed here. The earliest licence file in git is the 30 Nov 2026 commit above. If copies went out under MIT or CC BY 4.0 somewhere else (a page footer, a release note, another repository), the owner should say where; see Open questions.
- `git grep` for "retroactive" and "prospective" finds nothing in the tracked tree, so the non-retroactivity intent (item 3) is **not written down** anywhere in the licence set.
- This repository is also the published site (root `index.html`, `CNAME`, GitHub Pages); no separate site repository was found, so the licence files are served from the same tree.

## Findings

1. **Non-retroactivity is not stated.** The live `LICENSE`, `LICENSE-DATA`, `COMMERCIAL.md` and README say nothing about earlier copies. A licence already granted for a copy someone received is generally not withdrawn by a later change of licence (this is not legal advice), but a user reading only the current files cannot tell that. A short, explicit clause removes the doubt.
2. **`COMMERCIAL.md` is thin.** It states the rule briefly. It gives no example of what counts as commercial, says nothing of how to ask or what to include, and does not say that nothing is agreed until a written agreement is signed.
3. **Scope gaps in this repository:**

   1. The project's own scores, classifications and commentary live in `data/pilot_findings.json` and other findings files, but both licence files exclude `*_pilot_findings.json` and "other findings files under `data/`" wholesale as outlet material (headlines, article metadata, quotations). Read literally, the scored findings that are the project's main product are excluded from `LICENSE-DATA` too.
   2. `data/people.csv`, `data/publications.csv`, `data/paywall_register.csv`, `data/schema.sql` and `data/schema.json` are not listed in either scope. They are project-compiled registers and schema, not outlet text.
   3. `CNAME` is not listed.

## Options (licence choice)

The live set is Option A. The table lets the owner keep it or switch.

| Option | Code | Data and text | For | Against |
|---|---|---|---|---|
| **A. Keep (recommended)** | PolyForm Noncommercial 1.0.0 | CC BY-NC-SA 4.0 | Already live in all six repositories and reviewed through four rounds. PolyForm is written for software, has a defined "noncommercial purposes" test, a "Required Notice" credit line, an explicit patent licence and a 32-day cure period. CC BY-NC-SA is widely understood; ShareAlike keeps non-commercial adaptations of the editorial text under the same terms. | Neither is an OSI open-source licence (the repository files already say so). PolyForm treats use by charities, educational institutions and government institutions as a permitted purpose whatever the funding, which is wider than "no for-profit use". ShareAlike is stricter than the "BY-NC" wording in the owner's note. |
| **B. Drop ShareAlike** | PolyForm Noncommercial 1.0.0 | CC BY-NC 4.0 | Matches the owner's literal "BY-NC" wording. Simpler for non-commercial re-users, who need not relicense their adaptation. | Replaces about 490 lines of `LICENSE-DATA` in each repository and in each site copy. The 30 Nov commits stay BY-NC-SA, so this option is itself a real case of non-retroactivity and the earlier-versions clause is then essential. Loses ShareAlike. |
| **C. CC BY-NC 4.0 for everything** | CC BY-NC 4.0 | CC BY-NC 4.0 | One licence to read. | Creative Commons advises against its licences for software; no patent grant; no notice-and-cure terms; weaker fit for code. Not recommended. |
| **D. Bespoke text** | Custom | Custom | Could say exactly what the owner means, including the revenue share. | Needs legal drafting and review; unfamiliar terms deter reuse and invite disputes. Not recommended without legal advice. |

Neither this RFC nor the proposed texts are legal advice. A lawyer should read the final texts before the first commercial agreement is signed.

## Proposed texts (exact; for the owner to approve or edit)

### 1. "Earlier versions" section for `LICENSE` and `LICENSE-DATA`

Insert after the "Required Notice" (code) or "Attribution" (data) line and before "Scope by path". It sits in the project header; the official PolyForm and Creative Commons texts below it stay byte-for-byte unchanged.

````markdown
## Earlier versions

This licence applies to this repository from commit `8e52b362` (30 Nov 2026) onward. A copy of this repository, a release, or a set of published site files that was obtained before that point keeps whatever licence it was obtained under, if any, for the material in that copy. Nothing in this licence withdraws or narrows a licence that was already granted for an earlier version.

Changes and additions made after that point are licensed under this licence only. Where the same material appears in an earlier copy and in a later one, each copy keeps the licence it came with.
````

The clause names commit `8e52b362` so the date is checkable in git. If the owner wants a wider carve-out (for example copies published on a site repository before that point), the wording changes here before implementation.

### 2. `COMMERCIAL.md` (full replacement)

Same text in every repository, so the files stay identical (the five root files and the `site-files/` copy in the PublicFunds repository are byte-identical today). It does not publish a revenue-share figure and adds no new contact address.

````markdown
# Commercial use

This project is a not-for-profit exercise.

**Free non-commercial use.** The public licences in `LICENSE` (software, PolyForm Noncommercial License 1.0.0) and `LICENSE-DATA` (the project's editorial text, methodology, scores and commentary, and the arrangement and presentation of the site, CC BY-NC-SA 4.0) allow free non-commercial use of this project's code, data and text, with credit to grokforum.site (https://grokforum.site). They are not Open Source Initiative “open source” licences.

**Commercial or for-profit use needs a written agreement.** Using that material for a commercial or for-profit purpose requires a written commercial licence agreement with the project before the use starts. Examples: a paid product or service, a service funded by advertising or sponsorship, or use inside a for-profit business. Any such agreement will give the licensor (grokforum.site) a share of the revenue. The share, and how it is measured, are set in the written agreement and are not published here.

**How to ask.** Write to privacy@grokforum.site. That is the only published contact address. Say who you are, what you want to use and how you would use it. Nothing is agreed until both sides have signed a written agreement; silence or a reply is not a licence.

**Earlier versions.** A copy obtained before the licence in `LICENSE` and `LICENSE-DATA` took effect keeps whatever licence it was obtained under, if any. The licences here apply to later versions. See the “Earlier versions” section in each licence file.

**Official and third-party material.** Official and third-party source material is not offered for relicensing by this project. Official-source figures, including derived aggregates and extracts, stay under the source's terms.

This file is not legal advice and does not change the licences.
````

### 3. README "Licence" section: one added bullet

````markdown
- **Earlier versions.** The licences above apply from the commit shown in each licence file. Copies obtained before that keep whatever licence they were obtained under, if any.
````

### 4. Scope-list fixes for this repository

- `LICENSE-DATA`: split the findings exclusion. Headlines, article metadata, URLs and quotations stay with the outlets. The project's own scores, classifications, notes and commentary in the findings files, and the compiled registers (`people.csv`, `publications.csv`, `paywall_register.csv`), are added to "Scope by path".
- `LICENSE`: list `data/schema.sql` and `data/schema.json` as software, and `CNAME` as a site file.

## Scope — files that change (later implementation, not this RFC)

- `LICENSE`
- `LICENSE-DATA`
- `COMMERCIAL.md`
- `README.md` (Licence section)
- `docs/STATUS.md` (one row, with the implementation)
- this RFC (outcome line)

The implementation pull request carries the full diff and the rendered text; this RFC only fixes the wording the owner approves.

## What stays

- The official PolyForm Noncommercial License 1.0.0 text and the official CC BY-NC-SA 4.0 text, unchanged (unless the owner picks Option B, in which case only the CC text is swapped).
- The "Official and third-party material (not under this licence)" sections, including the upstream-source exclusions.
- `Credit: grokforum.site (https://grokforum.site)` as the required notice and attribution.
- `privacy@grokforum.site` as the only published contact address.
- Indexing: the live site stays DRAFT, `noindex, nofollow`, `robots.txt` `Disallow: /`.
- All code, data, pins and tests, except the files listed above.

## Out of scope

- Any revenue-share percentage, price, template agreement or signed agreement.
- A contributor licence or contribution policy for third-party pull requests (none exists yet; the owner may want one before accepting outside contributions, because ShareAlike and a commercial licence both depend on who owns the contributed text).
- Registering trade marks or changing the site name.
- Publishing to any site repository, pushing, merging or deploying.

## POPIA / privacy

- The texts contain the approved role mailbox `privacy@grokforum.site` and the organisation name `grokforum.site` only. No person's name, ID number, phone number, home address or private email is added.
- The clause and the `COMMERCIAL.md` text are about copyright terms; they do not collect or publish anything about a user. Asking by email means the sender chooses what to disclose; no reply template is added.
- Licensing a path (including drafts and registers) is not a decision to publish it. Nothing here changes what is published or who is named.

## Success proof (for the later implementation)

1. Each licence file's official text is byte-identical to the current text below the project header (diff check).
2. The "Earlier versions" section is present in `LICENSE` and `LICENSE-DATA`, and `COMMERCIAL.md` matches the approved text in all six repositories.
3. The scope-list fixes in this RFC are listed and no path outside them changes licence status.
4. The review kit scan is clean; existing tests pass; no `noindex`, `robots.txt` or CSP change.
5. For repositories with a site-repository copy, the copy is updated by the normal publish path with its own owner GO, or the RFC records that it was deliberately left for a later step.

## Success (this RFC-only change)

- One new RFC file only (repository practice: the `docs/STATUS.md` row is added with the implementation, as for CHG-MW-018); no live licence file is touched.
- No absolute box paths, agent names, secrets or personal information in the diff.

## Rollback

Git. Before implementation: delete the branch or do not merge it. After an implementation merge: `git revert` the squash commit on `main`. Reverting restores the licence texts of `08e618f8`; it does not and cannot recall copies already obtained under the newer text. Pre-change commit: `08e618f8371ea250bc93f5a4984a83f25dd742b1`.

## Open questions for the owner

1. **Option A or B?** Keep CC BY-NC-SA 4.0 (live), or switch the data and text licence to CC BY-NC 4.0 to match the "BY-NC" wording?
2. **PolyForm carve-out.** PolyForm Noncommercial counts charities, educational institutions and government institutions as permitted users whatever their funding. Accept that, or ask for a narrower bespoke clause (Option D)?
3. **Earlier MIT / CC BY 4.0.** Git history in this repository shows no MIT or CC BY 4.0 licence. Where were those licences published, if anywhere? The "Earlier versions" clause is written to cover them either way.
4. **Approve the texts.** Is the "Earlier versions" clause and the full `COMMERCIAL.md` text above acceptable, including the examples of commercial use and the sentence that the revenue-share terms are set in the written agreement and not published?
5. **Scope fixes.** Approve the repository-specific scope changes in section 4.

## Seen, not touched

- Live `LICENSE`, `LICENSE-DATA`, `COMMERCIAL.md` and the README Licence text.
- Whether any finding quotation needs a separate notice under the outlets' terms. This RFC only changes who is licensed to reuse the project's own wording, not the outlets' rights.
- The other five watch repositories. Each has its own RFC of the same shape; the licence texts are kept identical across them.
- GoatCounter, CSP, `robots.txt`, the DRAFT banners and every built page.

## Approval

This RFC does not write a CAB and does not ask for a GO. It needs two reviewer passes. Implementation needs a quoted owner GO naming this RFC and the chosen option (A or B). A GO about something else, silence, or another bot's approval is not a GO.

Outcome (to be filled by the implementation): SUCCEEDED / FAILED.
