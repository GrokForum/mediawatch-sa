# RFC-CHG-MW-043 — Neutral wording for public documentation

**Environment:** DEV  
**Pre-change SHA (rollback base):** `f200d63ee494a69923c6d09c720476498285282f`  
**Date:** 29 Dec 2026 (Africa/Johannesburg)

## Goal

Make the website, repository documentation and dataset notes readable to the public by removing internal discussions about how changes were prepared and published. Keep the substance of each change, the technical checks, and the project owner's decisions.

## Changes

- The site label for a purposive sample describes it as a judgement sample without a pre-registered random rule and marks it "(provisional)", because `changes/RFC-CHG-MW-002.md` still lists acceptance of this sample frame as an open question.
- `docs/`, `plan.md` and the change records in `changes/` use neutral wording. The status log retains the description of each change and its rollback reference.
- The comparison with an external News24 bias meter is now `docs/CROSSCHECK_EXTERNAL_NEWS24.md`, with a neutral name; references to it are updated.
- Notes and metadata in `data/` use neutral wording.
- `scripts/build_site.py` no longer contains specific internal names.
- `scripts/public_wording.py` and `tests/test_public_wording.py` check the built site and all tracked repository files, including scripts, tests, configuration and licences, for internal process wording. Generic patterns are committed in `scripts/public_wording_patterns.json`; this definitions file is itself checked for specific names. Specific names are read from an optional uncommitted file (`tests/agent_names.local.txt` or the file named by `MEDIAWATCH_AGENT_NAMES_FILE`). When no such file is available, the checks use the SHA-256 hashes in `tests/fixtures/agent_name_hashes.txt`. The same name checks run in `tests/test_site.py`. Detection covers phrases split across lines, markup inside words and zero-width characters.
- The display filter removes internal notes from the arguments presented for and against each finding, using the committed generic patterns and any optional local names.
- Comments, documentation strings and other text in scripts and tests use neutral wording.
- Automated technical checks retain their existing commands, file names and result messages.
- The privacy-rules test uses a neutral heading and pins the ten published rules by a new sha256. The ten rules themselves are unchanged. The original shared rules file, whose heading is not published, has sha256 `f6cde1ea89012d262997dcc350015ed3be709dc9c6bcbbdab8e1f24f19bda85c`.
- Published pages and the README describe the datasets as the initial sample and the second sample. Data file names are unchanged.
- The external News24 comparison dataset remains private outside the repository; the reference data and comparison document state that it must be retained.
- Historical commit references and approval conditions remain recorded in the change records and status log, in neutral wording.
- The display filter removes only process annotations and keeps other notes in the displayed analysis.
- Schema validation summaries use the rule that produced each error.

## What stays

Source quotations, fact labels, scores, sampling rules, collection settings, indexing controls and licences are unchanged. Existing Git history and pull request descriptions are not altered.

Three of the 226 stored steelmen of published findings, all in `data/news24_pilot_findings.json`, and the three matching rows in `data/news24_pilot_findings.csv`, changed only by removing hidden internal annotations. The displayed steelman text is unchanged. One of those annotations also recorded a coding rule: the repost counts against the reposter only. That rule is kept in the finding's evidence notes in both files.

## Success criteria

The full test suite passes both with and without the local privacy files. The rebuilt site differs only in the intended wording and its build metadata. The secret scan finds no secrets, and the privacy-check fingerprint is current.

## Rollback

Revert the commits for this change with Git.

## Seen, not touched

Older commit messages and existing pull request descriptions retain some of their original wording. Technical rollback instructions continue to refer to Git where needed.
