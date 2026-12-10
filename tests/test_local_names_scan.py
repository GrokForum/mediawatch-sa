"""View-level private-names scan (RFC-CHG-MW-030, owner privacy rule of 10 Dec 2026).

POPIA and no-doxxing apply to what this site shows in its own words. scripts/view_privacy_scan.py
scans the built site (href and src values removed) and our own text in every tracked file (data URL
cells and bare URLs removed) against the gitignored local lists, with the shared matcher
scripts/name_match.py. Publisher URLs are kept in full and are not scanned. Nothing is printed.

The lists are never committed, so CI cannot scan. The CI gate is tests/view_scan_attestation.json,
written locally by `python scripts/view_privacy_scan.py --attest` with the lists present. CI FAILS,
it does not skip, if any tracked file or path changed after the last local scan. The fingerprint is a
plain hash, so this is a freshness check, not proof that the scan was honest. The scan tests below
skip where the lists are absent; the attestation test never skips.
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402
import name_match  # noqa: E402
import view_privacy_scan as vps  # noqa: E402


def _matcher():
    terms = name_match.load_terms(ROOT)
    if not terms:
        pytest.skip("local names lists absent: tests/view_scan_attestation.json is the CI gate")
    return name_match.Matcher(terms)


def test_view_scan_attestation_is_current():
    """Fails (never skips) if any tracked file or path changed since the last local view scan."""
    assert vps.ATTESTATION.is_file(), "no tests/view_scan_attestation.json: run the local view scan"
    doc = json.loads(vps.ATTESTATION.read_text(encoding="utf-8"))
    assert doc["version"] == vps.VERSION
    assert doc["fingerprint"] == vps.fingerprint(ROOT), (
        "a tracked file or path changed since the last local view scan: run "
        "`python scripts/view_privacy_scan.py --attest` with the local lists present, then commit the result")


def test_attestation_matches_the_local_lists():
    terms = name_match.load_terms(ROOT)
    lists = [ROOT / "tests" / n for n in name_match.NAME_FILES]
    if not (all(p.is_file() for p in lists) and vps.SALT_FILE.is_file()):
        pytest.skip("both local lists and the salt are needed: the attestation freshness test is the CI gate")
    doc = json.loads(vps.ATTESTATION.read_text(encoding="utf-8"))
    assert doc["terms"] == len(terms)
    assert doc["list_hmac"] == vps.list_hmac(terms, vps.SALT_FILE.read_text(encoding="utf-8").strip())


def test_no_local_name_in_our_own_text():
    hits = vps.own_text_hits(_matcher(), ROOT)
    assert not hits, f"local private name in our own text (file, matching lines): {hits}"


def test_no_local_name_in_visible_site_text(tmp_path):
    m = _matcher()
    out = tmp_path / "_site"
    build_site.build(out)
    hits = vps.site_hits(m, out)
    assert not hits, f"local private name in visible site text (file, matching lines): {hits}"


def test_view_scan_ignores_hrefs_but_not_link_text():
    m = name_match.Matcher(["zzqtestname"])
    assert vps.ATTR_RE.sub(" ", '<a href="https://x.example/zzqtestname-story/">Outlet, 1 Dec 2026</a>').count("zzqtestname") == 0
    assert m.count_lines(vps.ATTR_RE.sub(" ", '<a href="https://x.example/a/">zzqtestname story</a>')) == 1
    assert vps.is_locator("https://x.example/zzqtestname/") and not vps.is_locator("zzqtestname said")


def test_locator_is_only_a_whole_url_or_path(tmp_path):
    """Privacy review of 48f2dc1, concern 2: a cell that starts with a URL but goes on is our own text."""
    assert vps.is_locator("https://x.example/a")
    assert vps.is_locator("  http://x.example/a  ")
    assert vps.is_locator("fetched_articles/neutral_random_v1/a.txt")
    assert not vps.is_locator("https://x.example/a zzqtestname said")
    assert not vps.is_locator("see https://x.example/a")
    assert not vps.is_locator("")

    m = name_match.Matcher(["zzqtestname"])
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "t.json").write_text(json.dumps({
        "articles": [
            {"url": "https://x.example/zzqtestname-only-in-url/"},
            {"note": "https://x.example/a zzqtestname said"},
        ]
    }), encoding="utf-8")
    (tmp_path / "data" / "t.csv").write_text(
        'url,note\nhttps://x.example/zzqtestname-only-in-url/,"https://x.example/b zzqtestname said"\n',
        encoding="utf-8")
    import subprocess
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "add", "data"], cwd=tmp_path, check=True)
    hits = vps.own_text_hits(m, tmp_path)
    assert hits == {"data/t.csv": 1, "data/t.json": 1}, hits
