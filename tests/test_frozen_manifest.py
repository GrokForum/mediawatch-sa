"""Cheap CI tamper checks (CHG-MW-030b, reviewer non-blocking item 6).

These run in CI with no local files. A legitimate change to a pinned value must rerun
scripts/build_frozen_manifest.py in the same commit and explain it in its RFC.
"""
from __future__ import annotations

import ast
import inspect
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_frozen_manifest  # noqa: E402
import fetch_draw  # noqa: E402

MANIFEST = json.loads((ROOT / "tests" / "frozen_manifest.json").read_text(encoding="utf-8"))
CURRENT = build_frozen_manifest.build()


def test_seed_window_and_rule_are_frozen():
    assert CURRENT["v2_rule"] == MANIFEST["v2_rule"]
    assert CURRENT["v2_rule"]["seed"] == 20261210
    assert CURRENT["v2_rule_description_sha256"] == MANIFEST["v2_rule_description_sha256"]


def test_sampler_constants_match_the_registered_rule():
    rule = json.loads((ROOT / "data/sampling/neutral_random_v2.json").read_text(encoding="utf-8"))
    import csv

    with (ROOT / "data/sampling/neutral_random_draw_v2.csv").open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert {r["seed"] for r in rows} == {str(rule["seed"])}
    assert {r["algorithm_id"] for r in rows} == {rule["algorithm_id"]}


def test_no_quote_edit_or_label_flip_on_existing_findings():
    for fn, pinned in MANIFEST["findings"].items():
        cur = CURRENT["findings"].get(fn, {})
        for fid, want in pinned.items():
            assert fid in cur, f"{fn}: finding {fid} removed"
            got = cur[fid]
            for k in ("quote_sha256", "actor_sha256", "fact_label", "direction", "driver"):
                assert got[k] == want[k], f"{fn}: {fid} {k} changed"


def test_fact_labels_stay_in_the_five_label_set():
    allowed = {"Proven", "Established", "Alleged", "Disputed", "Not established"}
    for fn, cur in CURRENT["findings"].items():
        for fid, f in cur.items():
            assert f["fact_label"] in allowed, (fn, fid)


def test_fetch_times_are_frozen():
    for fn, pinned in MANIFEST["public_posts_fetched_at"].items():
        cur = CURRENT["public_posts_fetched_at"].get(fn, {})
        for pid, ts in pinned.items():
            assert cur.get(pid) == ts, f"{fn}: post {pid} fetched_at changed"
    for key, ts in MANIFEST["v2_fetch_status_fetched_at"].items():
        assert CURRENT["v2_fetch_status_fetched_at"].get(key) == ts, f"v2 fetch-status {key} fetched_at changed"


def test_out_of_window_v2_articles_carry_a_note():
    rule = json.loads((ROOT / "data/sampling/neutral_random_v2.json").read_text(encoding="utf-8"))
    lo, hi = rule["window_start"], rule["window_end"]
    for fn in sorted((ROOT / "data").glob("*findings*.json")):
        for a in json.loads(fn.read_text(encoding="utf-8")).get("articles", []):
            if "NRV2" not in a["id"]:
                continue
            day = (a.get("published_at") or "")[:10]
            if day and not (lo <= day <= hi):
                note = a.get("out_of_window_note") or ""
                assert re.search(r"outside|out-of-window", note, re.I), (fn.name, a["id"], "needs out_of_window_note")


def _code_without_docstrings(fn) -> str:
    tree = ast.parse(inspect.getsource(fn).lstrip())
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(body, list) and body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant):
            body.pop(0)
    return ast.unparse(tree)


def test_visible_portion_reader_does_not_read_scripts_or_json_ld():
    """The paywall reader must strip <script> before reading; it never reads JSON-LD or articleBody.

    Behaviour is covered by tests/test_collectors.py::test_visible_portion_reads_only_what_a_non_subscriber_sees.
    """
    code = _code_without_docstrings(fetch_draw.visible_portion)
    assert "script" in code  # the stripping regex
    for banned in ("articleBody", "ld+json", "content_elements", "globalContent", "json.loads"):
        assert banned not in code, banned


def test_never_committed_paths_are_not_tracked():
    import subprocess

    import pytest

    try:
        files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("not a git checkout")
    bad = [
        f for f in files
        if f.startswith(("seed/", "data/fetched_articles/", "drafts-local/", "archive-walk/"))
        or ".local." in Path(f).name
    ]
    assert not bad, bad
