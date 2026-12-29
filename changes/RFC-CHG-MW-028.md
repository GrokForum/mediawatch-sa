# CHG-MW-028 — A structured source-availability field on every finding (proposal)

**Status:** PROPOSED. A proposal only. Nothing in this RFC is implemented beyond the 21 Basson X findings in CHG-MW-027. Adopting it needs the project owner’s approval.
**Pre-change SHA (for any later implementation):** the head of `origin/main` when work starts; CHG-MW-027 was cut from `02d996600689c5468b7a66ec184044b865f8d208`.
**Date:** 9 Dec 2026 (Africa/Johannesburg)

## Why

The register links to sources it does not control. On 9 Dec 2026 an editor's X account, and every post the register cites from it, stopped being reachable. CHG-MW-027 handled that with a small pilot: three optional fields and one generated note. Articles can also be removed, edited or paywalled later. A single, checked field would let the register say, the same way everywhere, what it can and cannot show, without changing a quote, a link or a fact label.

## Proposed field set (per finding)

| Field | Type | Allowed values | Meaning |
|---|---|---|---|
| `source_availability` | string or null | `available`, `unavailable`, `altered`, `unchecked` (null means `unchecked`) | State of the cited source at the last check. `unavailable`: the link no longer opens the cited item. `altered`: it opens but the cited line has changed or been removed. |
| `source_availability_checked_on` | date `YYYY-MM-DD` | required when the value is not `unchecked` | When it was last checked. |
| `source_record_on` | date `YYYY-MM-DD` | required for `unavailable` and `altered` | Date of the register's own record that the quote is kept from. The record must exist (full text and time; see Evidence rules). |
| `source_availability_reason` | fact label or null | Proven, Established, Alleged, Disputed, Not established | Label for the reason (for example why an account is gone). Defaults to `Not established`; never a motive without a sourced report. |

Only `unavailable` is implemented today (CHG-MW-027). The other values are proposals.

## Who sets it

An author of a data change sets it, with the check date and the evidence in the change record. A second, separate check verifies (the link, the API response or the archive result) and that the record exists. It is never set by a build step, a scheduled job or an automated crawler: a transient error must not mark a source unavailable. The owner decides any wording change and any third-party archive submission.

## Evidence rules

- `unavailable` and `altered` need a local record of the quote with its timestamp, from the original read. If none exists the finding is flagged for reassessment instead of keeping its label.
- The fact label of the finding describes the claim, not whether the link opens. It does not change because a source is gone. A label may change only if the evidence behind it was the live page and no record exists; that is a separate, explained decision.
- Archive copies (for example Wayback) are recorded only when they already exist. Submitting a new capture is a publish-type action and needs the owner's approval.
- No motive is inferred. The generated text says the reason is as labelled, and a source must back any reason stronger than `Not established`.

## How the site shows it

- A "Source status" row on the finding page, and on the item (article or post) page, with fixed generated wording (CHG-MW-027 wording for X posts; a generic wording for other sources).
- The source link stays, as the evidence trail, whether or not it still opens.
- A person page note when an account is unavailable (already in CHG-MW-027 for the Basson record).
- No new script, tracker, network call or badge. No score or ranking changes.

## Data model

- Add the four fields as optional properties in `data/schema.json` and, if adopted, as nullable columns in `data/schema.sql` and the findings CSVs.
- Existing findings stay valid without them.

## Tests (for an implementation)

- Build fails on an unknown value, a missing check date, or `unavailable` / `altered` without `source_record_on`.
- The fact label, quote and URL of every finding are unchanged by the field (frozen map).
- Pages show the note exactly when the field is set, and never otherwise.
- The reason must be a closed fact label.
- No motive words on generated pages.
- A schema test that the field set matches this RFC.

## Rollback

Git: the fields are optional, so reverting the change leaves every existing record valid.

## Out of scope

Implementing this beyond the Basson findings, an automated link checker, third-party archiving, and any change to scoring.

## Open questions for the owner

1. Is `altered` wanted now, or only `unavailable`?
2. Should a finding with `unavailable` and no local record be hidden from the built site until checked, or shown with a "not preserved" note?
3. How often should the register recheck sources, and who runs it?

## Recorded history and approval conditions

- Adopting this proposal requires the project owner's approval.
