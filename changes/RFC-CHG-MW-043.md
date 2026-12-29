# RFC-CHG-MW-043 — Neutral wording for public documentation

**Environment:** DEV  
**Pre-change SHA (rollback base):** `f200d63ee494a69923c6d09c720476498285282f`  
**Date:** 29 Dec 2026 (Africa/Johannesburg)

## Goal

Make the website, repository documentation and dataset notes readable to the public by removing internal discussions about how changes were prepared and published. Keep the substance of each change, the technical checks, and the project owner's decisions.

## Changes

- The site label for a purposive sample describes it as a judgement sample without a pre-registered random rule.
- `docs/`, `plan.md` and the change records in `changes/` use neutral wording. The status log retains the description of each change and its rollback reference.
- The comparison with an external News24 bias meter is now `docs/CROSSCHECK_EXTERNAL_NEWS24.md`, with a neutral name; references to it are updated.
- Notes and metadata in `data/` use neutral wording.
- `scripts/build_site.py` no longer contains specific internal names.
- `scripts/public_wording.py` and `tests/test_public_wording.py` check the built site and tracked documentation for internal process wording. Additional names are read from an optional uncommitted file (`tests/agent_names.local.txt` or the file named by `MEDIAWATCH_AGENT_NAMES_FILE`). The generic checks also run when that file is absent.

## What stays

Findings, source quotations, fact labels, scores, sampling rules, collection settings, indexing controls and licences are unchanged. Existing Git history and pull request descriptions are not altered.

## Success criteria

The full test suite passes both with and without the local privacy files. The rebuilt site differs only in the intended wording and its build metadata. The secret scan finds no secrets, and the privacy-check fingerprint is current.

## Rollback

Revert the commits for this change with Git.

## Seen, not touched

Older commit messages and existing pull request descriptions retain some of their original wording. Technical rollback instructions continue to refer to Git where needed.
