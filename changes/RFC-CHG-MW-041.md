# RFC-CHG-MW-041: Use the synthetic private-names fixture in draw tests

**Environment:** DEV. Branch `dev/chg-mw-041-ci-test-names-fixture`.
**Pre-change SHA (rollback base):** `a36a93439e88feac4370ebd3503a5d5f4cf5d673`.

## Goal and scope

The Pages run 52471402487 for `main` `a36a9343` failed because three CHG-MW-040 tests called the sampler without a test names file. CI does not have the local-only private-names list.

This test-only change passes `names_path=ROOT / "tests" / "fixtures" / "synthetic_private_names.txt"` in:

- `tests/test_method_flag_flip.py`: `test_unknown_outlet_is_neither_drawn_nor_fetched` (both parameters).
- `tests/test_review_fixes_040.py`: `test_outlets_whose_terms_forbid_automated_collection_are_inactive`.

The other tests were checked; their draw calls already use a test names file or intentionally test a missing file.

## What stays

Application code, data and the built site are unchanged. A live draw still requires the local private-names list.

## Verification

Run the full test suite with the local private-names list temporarily absent, as in CI, and again with the list present. Run gitleaks and the review checks against `origin/main`.

## Rollback

Revert this change with a forward commit.
