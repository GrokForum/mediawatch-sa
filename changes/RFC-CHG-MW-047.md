# RFC-CHG-MW-047: Build and test pull requests from a clean checkout

**Base:** `origin/main` `1492d8219f847c29a61f76618e94e92d22890c11`.
**Date:** 29 Dec 2026 (Africa/Johannesburg).
**Environment:** DEV.

## 1. Purpose

Add a pull-request check so that a failure in a clean build or test run is found before a change reaches `main`. This addresses problem PRB-WN-2026-002. GitHub Pages run [52471402487](https://github.com/GrokForum/mediawatch-sa/actions/runs/52471402487) for CHG-MW-040 (`a36a93439e88feac4370ebd3503a5d5f4cf5d673`) failed because three tests depended on the local-only private-names list, which continuous integration does not have. The deployment was skipped. CHG-MW-041 corrected those tests, and CHG-MW-042 brought the correction to `main`.

Project owner rule, 29 December 2026: the project owner approved this change as a follow-up to incident INC-003: a pull-request check that runs the full build and tests from a clean checkout and never deploys.

## 2. Design

`.github/workflows/pr-check.yml` runs on every pull request to `main`, with no path filter, and on `workflow_dispatch`. Its single job is named `pr-check / build-and-test`.

The job:

1. Checks out the code with the same pinned `actions/checkout` as `.github/workflows/pages.yml`, without persisting credentials.
2. Fails if `tests/private_names.local.txt`, any other `*.local.*` file, any `*.env` file, any `private-evidence.txt` file, `drafts-local/`, `archive-walk/` or another local data directory is present.
3. Installs Python 3.12 and the pinned packages from `requirements.txt`, as `pages.yml` does.
4. Builds the full site with `python scripts/build_site.py --out _site`.
5. Runs the full suite with `python -m pytest -q` and `CI=true`.
6. Runs the same indexing and output file-type checks as `pages.yml`.

The job stops after 20 minutes. A new run for the same pull request cancels the superseded run; manual runs are grouped by reference.

Workflow and job permissions are `contents: read` only. The workflow has no Pages or id-token permission, deploys nothing and uploads no artifacts.

## 3. Files

- `.github/workflows/pr-check.yml`: new workflow.
- `tests/test_pr_check_047.py`: checks the triggers, permissions, pinned actions, consistency with `pages.yml`, and the local-only file check.
- `changes/RFC-CHG-MW-047.md`: this record.
- `tests/view_scan_attestation.json`: refreshed privacy-scan fingerprint.

## 4. What stays

`.github/workflows/pages.yml` and its deployment behaviour are unchanged. Application code, data and the built site are unchanged.

## 5. Verification

Lint the workflow, run the tests normally and with `CI=true` in a fresh clone without local-only files, and run secret, privacy and wording checks. Running the same build and tests from a clean checkout of `a36a9343` reproduces the original failure.

## 6. Rollback

Revert the squash commit of this change with a forward commit. If `pr-check / build-and-test` has been made a required status check, remove that requirement first so that pull requests are not blocked by a check that no longer runs. No data migration is involved.

## 7. Follow-up: required status check

Making this a required check is a separate change to repository settings, approved after this change is merged. Once the workflow has run and reported `pr-check / build-and-test`, add that job name as a required status check on `main`, leaving any other protection settings as they are.
