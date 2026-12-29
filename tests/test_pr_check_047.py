"""Pull request workflow builds and tests a clean checkout without deploying (RFC-CHG-MW-047)."""
import ast
import re
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
PR = ROOT / ".github" / "workflows" / "pr-check.yml"
PAGES = ROOT / ".github" / "workflows" / "pages.yml"
CLEAN = "Check that local-only files are absent"


def load(path):
    return yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)


def job():
    jobs = load(PR)["jobs"]
    assert list(jobs) == ["build-and-test"]
    return jobs["build-and-test"]


def test_triggers_every_pull_request_to_main_and_manual_runs():
    assert load(PR)["on"] == {"pull_request": {"branches": ["main"]}, "workflow_dispatch": ""}
    assert job()["name"] == "pr-check / build-and-test"


def test_read_only_and_never_deploys():
    doc = load(PR)
    j = job()
    assert doc["permissions"] == {"contents": "read"}
    assert j["permissions"] == {"contents": "read"}
    for scope in (doc, j, *j["steps"]):
        assert "environment" not in scope
        assert "if" not in scope
        assert "continue-on-error" not in scope
    actions = [s["uses"] for s in j["steps"] if "uses" in s]
    assert actions == [
        "actions/checkout@11d5960a326750d5838078e36cf38b85af677262",
        "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065",
    ]
    pages_actions = [s["uses"] for s in load(PAGES)["jobs"]["build"]["steps"] if "uses" in s]
    assert all(a in pages_actions for a in actions)
    assert j["steps"][0]["with"] == {"fetch-depth": "0", "persist-credentials": "false"}
    raw = PR.read_text(encoding="utf-8")
    for forbidden in ("pages: ", "id-token", "secrets.", "upload-pages-artifact", "deploy-pages", "pull_request_target"):
        assert forbidden not in raw


def test_install_build_and_tests_match_pages():
    pr = job()
    pages = load(PAGES)["jobs"]["build"]["steps"]
    steps = pr["steps"]
    assert pr["runs-on"] == load(PAGES)["jobs"]["build"]["runs-on"]
    assert [s for s in steps if "uses" in s] == pages[:2]
    runs = [s["run"] for s in steps if "run" in s]
    expected = [s["run"] for s in pages if "run" in s]
    assert runs == [steps[1]["run"], *expected]
    assert steps[1]["name"] == CLEAN
    assert "python -m pytest -q" in runs
    test_step = next(s for s in steps if s.get("run") == "python -m pytest -q")
    assert pr["env"] == {"CI": "true"}
    assert test_step["env"] == {"CI": "true"}


def run_clean_check(root):
    script = next(s["run"] for s in job()["steps"] if s.get("name") == CLEAN)
    return subprocess.run(["bash", "-e", "-c", script], cwd=root, capture_output=True, text=True)


def test_clean_checkout_check_accepts_clean_tree(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "fixture.txt").write_text("synthetic")
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "ignored.local.txt").write_text("synthetic")
    result = run_clean_check(tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("name", [
    "tests/private_names.local.txt",
    "tests/anonymised_surnames.local.txt",
    "nested/another.local.json",
    ".hidden.local.txt",
    "seed/a.txt",
    "data/fetched_articles/a.txt",
    "data/sampling/x_candidates.csv",
    "data/sampling/x_replacement_attempts.csv",
])
def test_clean_checkout_check_rejects_local_only_files(tmp_path, name):
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("synthetic")
    result = run_clean_check(tmp_path)
    assert result.returncode != 0


@pytest.mark.parametrize("name", [
    "tests/private_names.local.txt",
    "tests/anonymised_surnames.local.txt",
    "tests/withheld_salt.local.txt",
    ".env",
    "nested/production.env",
    "drafts-local",
    "archive-walk",
    "private-evidence.txt",
    "nested/private-evidence.txt",
    "seed",
    "data/fetched_articles",
])
def test_clean_checkout_check_rejects_dangling_symlink(tmp_path, name):
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.symlink_to(tmp_path / "missing")
    assert run_clean_check(tmp_path).returncode != 0


PRIVATE_PATTERNS = [
    ("-name '*.env'", ".env"),
    ("-name '*.env'", "nested/production.env"),
    ("-path ./drafts-local", "drafts-local/nested/a.txt"),
    ("-path ./archive-walk", "archive-walk/nested/a.txt"),
    ("-name 'private-evidence.txt'", "private-evidence.txt"),
    ("-name 'private-evidence.txt'", "nested/private-evidence.txt"),
]


@pytest.mark.parametrize("tracked", [False, True], ids=["present", "tracked"])
@pytest.mark.parametrize("condition,name", PRIVATE_PATTERNS)
def test_clean_checkout_check_rejects_private_patterns(tmp_path, condition, name, tracked):
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("synthetic-content-not-for-logs")
    if tracked:
        subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
        subprocess.run(["git", "add", "-f", "--", name], cwd=tmp_path, check=True)
    result = run_clean_check(tmp_path)
    assert result.returncode != 0
    assert "synthetic-content-not-for-logs" not in result.stdout + result.stderr

    # Removing the matching condition lets the same file through, so the check above
    # depends on that condition.
    script = next(s["run"] for s in job()["steps"] if s.get("name") == CLEAN)
    disabled = " -o " + condition
    assert script.count(disabled) == 1
    mutated = subprocess.run(
        ["bash", "-e", "-c", script.replace(disabled, "")],
        cwd=tmp_path, capture_output=True, text=True,
    )
    assert mutated.returncode == 0, mutated.stdout + mutated.stderr


def test_clean_checkout_check_covers_never_committed_paths(tmp_path):
    tree = ast.parse((ROOT / "tests" / "test_frozen_manifest.py").read_text(encoding="utf-8"))
    prefixes = [
        prefix
        for fn in ast.walk(tree)
        if isinstance(fn, ast.FunctionDef) and fn.name == "test_never_committed_paths_are_not_tracked"
        for call in ast.walk(fn)
        if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and call.func.attr == "startswith"
        for arg in call.args
        for prefix in ast.literal_eval(arg)
    ]
    assert prefixes
    for i, name in enumerate([*(prefix + "a.txt" for prefix in prefixes), "nested/file.local.txt"]):
        root = tmp_path / str(i)
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("synthetic")
        assert run_clean_check(root).returncode != 0, name


def test_timeout_and_concurrency_cancel_superseded_runs():
    doc = load(PR)
    expression = "${{ github.event.pull_request.number || github.ref }}"
    assert job()["timeout-minutes"] == "20"
    assert doc["concurrency"] == {
        "group": "pr-check-" + expression,
        "cancel-in-progress": "true",
    }
    assert "concurrency" not in job()
    raw = PR.read_text(encoding="utf-8")
    assert re.findall(r"\$\{\{.*?\}\}", raw) == [expression]
