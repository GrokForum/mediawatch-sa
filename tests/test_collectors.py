"""Collectors, TLS error logging, and the locked neutral_random_v1 rule."""

from __future__ import annotations

import csv
import io
import json
import ssl
import urllib.error
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "scripts"))
import collect
import sample_neutral_random as sampler
import fetch_draw

# Committed fake-name fixture for synthetic draw tests. The real denylist
# (tests/private_names.local.txt) is gitignored and is required only for a live draw.
SYNTHETIC_NAMES = ROOT / "tests" / "fixtures" / "synthetic_private_names.txt"

SRC = (ROOT / "scripts" / "collect.py").read_text(encoding="utf-8")


def test_collector_source_never_disables_verification():
    lowered = SRC.lower()
    for needle in ("verify=false", "verify = false", "cert_none", "unverified_context", "check_hostname = false"):
        assert needle not in lowered
    assert " -k" not in SRC and not any(tok == "-k" for tok in SRC.split())
    # The default context helper must use create_default_context and nothing weaker.
    assert "ssl.create_default_context()" in SRC


def test_default_ssl_context_is_strict():
    ctx = collect.default_ssl_context()
    assert ctx.verify_mode == ssl.CERT_REQUIRED
    assert ctx.check_hostname is True


def _config():
    return {
        "outlets": {
            "newsday": {
                "name": "Newsday",
                "rss": ["https://newsday.co.za/feed/"],
                "sitemaps": [],
            }
        }
    }


def test_tls_error_is_logged_and_run_continues(tmp_path):
    err_path = tmp_path / "collector_errors.csv"
    run_id = "test-run-1"
    log = collect.ErrorLog(err_path, run_id)

    def opener(req, timeout, context):
        assert context.verify_mode == ssl.CERT_REQUIRED
        raise urllib.error.URLError(
            ssl.SSLCertVerificationError("unable to get local issuer certificate")
        )

    collector = collect.Collector(_config(), log, delay_s=0, context=collect.default_ssl_context(), opener=opener)
    body = collector.fetch_bytes("https://www.saps.gov.za/services/crimestats.php", outlet_id="saps")
    assert body is None  # logged, did not raise
    # A later URL still runs.
    def opener_ok(req, timeout, context):
        return b'<?xml version="1.0"?><rss version="2.0"><channel></channel></rss>'

    collector._opener = opener_ok
    body = collector.fetch_bytes("https://newsday.co.za/feed/", outlet_id="newsday")
    assert body is not None

    text = err_path.read_text(encoding="utf-8")
    assert b"\r\n" in err_path.read_bytes()
    rows = list(csv.DictReader(io.StringIO(text)))
    assert len(rows) == 1
    row = rows[0]
    assert row["host"] == "www.saps.gov.za"
    assert row["error_type"] == "tls"
    assert "certificate" in row["error"].lower() or "ssl" in row["error"].lower()
    assert row["outlet_id"] == "saps"
    assert row["run_id"] == run_id
    # time in SAST with a numeric offset (UTC+2, no daylight-saving now)
    assert row["logged_at_sast"].startswith("20")
    assert row["logged_at_sast"].endswith("+0200") or row["logged_at_sast"].endswith("+02:00")


def test_parse_rss_items():
    body = b"""<?xml version="1.0"?>
    <rss version="2.0"><channel>
      <item>
        <title>Example</title>
        <link>https://newsday.co.za/south-africa/1/example/</link>
        <pubDate>Thu, 20 Nov 2026 08:00:00 +0200</pubDate>
      </item>
    </channel></rss>"""
    items = collect.parse_rss_or_atom(body, "https://newsday.co.za/feed/", "newsday")
    assert len(items) == 1
    assert items[0].url.endswith("/example/")
    assert items[0].published_at.startswith("2026-11-20")


def test_parse_sitemap_and_news24_lastmod():
    body = (
        b"""<?xml version="1.0" encoding="utf-8"?>"""
        b"""<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">"""
        b"""<url><loc>https://www.news24.com/politics/example-20261120-0607</loc>"""
        b"""<lastmod>11-20-2026</lastmod></url></urlset>"""
    )
    items = collect.parse_sitemap(body, "https://www.news24.com/sitemap", "news24")
    assert len(items) == 1
    assert "2026-11-20" in items[0].published_at
    assert collect.date_from_url(items[0].url) == date(2026, 11, 20)


def test_collectors_json_lists_verified_endpoints():
    cfg = json.loads((ROOT / "data" / "collectors.json").read_text(encoding="utf-8"))
    outlets = cfg["outlets"]
    assert set(outlets) == {
        "news24", "daily_investor", "newsday", "daily_maverick", "groundup", "citizen",
        "iol", "mail_guardian", "ewn", "maroela", "sowetan", "biznews", "moneyweb", "politicsweb",
        "timeslive", "sunday_times", "business_day", "netwerk24", "rapport",
    }
    assert outlets["daily_maverick"]["rss"] == ["https://www.dailymaverick.co.za/dmrss/"]
    assert outlets["groundup"]["rss"] == ["https://www.groundup.org.za/sitenews/rss/"]
    assert outlets["citizen"]["rss"] == ["https://www.citizen.co.za/feed/"]
    assert outlets["daily_investor"]["rss"] == ["https://dailyinvestor.com/feed/"]
    assert outlets["newsday"]["rss"] == ["https://newsday.co.za/feed/"]
    assert "dated_sitemap_pattern" in outlets["news24"]
    for pid in ("timeslive", "sunday_times", "business_day", "netwerk24", "rapport"):
        assert outlets[pid]["visible_scope"] == "free_portion", pid
    for pid in ("maroela", "netwerk24", "rapport"):
        assert outlets[pid]["language"] == "AF", pid


def test_neutral_random_v1_is_reproducible():
    rule = json.loads((ROOT / "data" / "sampling" / "neutral_random_v1.json").read_text(encoding="utf-8"))
    assert rule["seed"] == 20261120
    assert rule["k_per_outlet_week"] == 2
    assert rule["window_start"] == "2026-05-01"
    assert rule["window_end"] == "2026-11-20"
    # Three items in one week, two should be drawn; same result twice.
    candidates = [
        {
            "outlet_id": "newsday",
            "url": f"https://newsday.co.za/south-africa/{n}/story-{n}/",
            "title": f"t{n}",
            "published_at": f"2026-06-0{n}T09:00:00+0200",
            "date_source": "rss_pubDate",
            "source_url": "https://newsday.co.za/feed/",
            "source_kind": "rss",
        }
        for n in (1, 2, 3)
    ]
    # 1 June 2026 is a Monday, same ISO week as 2 and 3 June.
    a, _ = sampler.draw(candidates, rule, set(), names_path=SYNTHETIC_NAMES)
    b, _ = sampler.draw(candidates, rule, set(), names_path=SYNTHETIC_NAMES)
    assert a == b
    assert len(a) == 2
    assert {row["url"] for row in a} <= {c["url"] for c in candidates}
    assert all(row["iso_week"] == "2026-W23" for row in a)
    assert all(row["seed"] == 20261120 for row in a)


def test_neutral_random_excludes_known_paywall():
    rule = json.loads((ROOT / "data" / "sampling" / "neutral_random_v1.json").read_text(encoding="utf-8"))
    candidates = [
        {
            "outlet_id": "news24",
            "url": "https://www.news24.com/opinions/columnists/paywalled-20260505-0001",
            "title": "p",
            "published_at": "2026-05-05T09:00:00+0200",
            "date_source": "url",
            "source_url": "",
            "source_kind": "sitemap",
        },
        {
            "outlet_id": "news24",
            "url": "https://www.news24.com/politics/free-20260505-0002",
            "title": "f",
            "published_at": "2026-05-05T10:00:00+0200",
            "date_source": "url",
            "source_url": "",
            "source_kind": "sitemap",
        },
    ]
    paywalled = {"https://www.news24.com/opinions/columnists/paywalled-20260505-0001"}
    drawn, excluded = sampler.draw(candidates, rule, paywalled, names_path=SYNTHETIC_NAMES)
    assert len(excluded) == 1
    assert [r["url"] for r in drawn] == ["https://www.news24.com/politics/free-20260505-0002"]


def test_path_filters():
    cfg = json.loads((ROOT / "data" / "collectors.json").read_text(encoding="utf-8"))["outlets"]["news24"]
    assert collect.path_allowed("https://www.news24.com/politics/example-20261120-0001", cfg)
    assert not collect.path_allowed("https://www.news24.com/sport/rugby/example-20261120-0001", cfg)
    assert not collect.path_allowed("https://www.news24.com/southafrica/weather/storms-20261120-0001", cfg)


def test_date_from_url_hyphenated_and_compact():
    assert collect.date_from_url(
        "https://www.dailymaverick.co.za/article/2026-11-20-two-arrested-in-gqeberha-protest"
    ) == date(2026, 11, 20)
    assert collect.date_from_url(
        "https://www.news24.com/politics/example-20261120-0607"
    ) == date(2026, 11, 20)
    # Numeric post ids must not be read as dates.
    assert collect.date_from_url("https://dailyinvestor.com/business/165633/the-tv-presenter/") is None


def test_normalise_date_prefers_permalink_over_stale_lastmod():
    when, source = collect.normalise_date(
        "2022-01-01T00:00:00+02:00",
        "https://www.dailymaverick.co.za/article/2026-07-15-example-story",
    )
    assert when.startswith("2026-07-15")
    assert source == "url"


def test_committed_draw_matches_rule():
    rule = json.loads((ROOT / "data" / "sampling" / "neutral_random_v1.json").read_text(encoding="utf-8"))
    path = ROOT / "data" / "sampling" / "neutral_random_draw_v1.csv"
    assert path.is_file()
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    assert rows, "committed draw list is empty"
    assert all(r["algorithm_id"] == rule["algorithm_id"] for r in rows)
    assert all(int(r["seed"]) == rule["seed"] for r in rows)
    outlets = {r["outlet_id"] for r in rows}
    assert outlets == {"news24", "daily_investor", "newsday", "daily_maverick", "groundup", "citizen"}


def test_private_name_terms_are_dropped_from_the_draw(tmp_path):
    rule = json.loads((ROOT / "data" / "sampling" / "neutral_random_v1.json").read_text(encoding="utf-8"))
    candidates = [
        {
            "outlet_id": "newsday",
            "url": "https://newsday.co.za/south-africa/1/ordinary-story/",
            "title": "ordinary",
            "published_at": "2026-06-02T09:00:00+0200",
            "date_source": "rss_pubDate",
            "source_url": "",
            "source_kind": "rss",
        },
        {
            "outlet_id": "newsday",
            "url": "https://newsday.co.za/south-africa/2/zzzprivateqqq-in-slug/",
            "title": "should be dropped",
            "published_at": "2026-06-03T09:00:00+0200",
            "date_source": "rss_pubDate",
            "source_url": "",
            "source_kind": "rss",
        },
    ]
    names = tmp_path / "names.txt"
    names.write_text("ZZZPRIVATEQQQ\n", encoding="utf-8")
    drawn, _ = sampler.draw(candidates, rule, set(), names_path=names)
    assert [r["url"] for r in drawn] == ["https://newsday.co.za/south-africa/1/ordinary-story/"]


PRIVATE_TABLE_REASON = ("private sampling table not present: candidate and replacement-attempt tables are local-only "
                        "(RFC-CHG-MW-030, owner decision of 10 Dec 2026); their sha256 pins stay in the public rule files")


def require_local_table(path):
    """Skip cleanly where a local-only sampling table is absent (CI and fresh clones)."""
    if not Path(path).is_file():
        pytest.skip(PRIVATE_TABLE_REASON + f": {Path(path).name}")
    return Path(path)


def test_committed_sample_has_no_local_denylist_terms():
    path = ROOT / "tests" / "private_names.local.txt"
    if not path.is_file():
        pytest.skip("local denylist not present")
    terms = sampler.load_private_name_terms(path)
    assert terms
    for rel in (
        "data/sampling/neutral_random_candidates_v1.csv",
        "data/sampling/neutral_random_draw_v1.csv",
    ):
        if not (ROOT / rel).is_file():
            continue  # local-only candidates table absent (RFC-CHG-MW-030)
        text = (ROOT / rel).read_text(encoding="utf-8").lower()
        for term in terms:
            assert term.lower() not in text, rel


def test_locked_candidates_and_draw_hashes_match_the_lock():
    import hashlib
    rule = json.loads((ROOT / "data" / "sampling" / "neutral_random_v1.json").read_text(encoding="utf-8"))
    cand = ROOT / "data" / "sampling" / "neutral_random_candidates_v1.csv"
    draw = ROOT / "data" / "sampling" / "neutral_random_draw_v1.csv"
    assert hashlib.sha256(draw.read_bytes()).hexdigest() == rule["draw_sha256"]
    require_local_table(cand)
    assert hashlib.sha256(cand.read_bytes()).hexdigest() == rule["candidates_sha256"]
    counts = {}
    for r in csv.DictReader(cand.open(encoding="utf-8")):
        counts[r["outlet_id"]] = counts.get(r["outlet_id"], 0) + 1
    assert counts == rule["candidate_counts"]
    collect.assert_candidate_coverage(counts, rule["candidate_counts"])


def test_candidate_coverage_fails_if_one_outlet_drops_a_third():
    rule = json.loads((ROOT / "data" / "sampling" / "neutral_random_v1.json").read_text(encoding="utf-8"))
    locked = dict(rule["candidate_counts"])
    reduced = dict(locked)
    oid = "news24"
    reduced[oid] = (locked[oid] * 2 // 3) - 1
    with pytest.raises(AssertionError, match="dropped too far"):
        collect.assert_candidate_coverage(reduced, locked)


def test_main_refuses_to_overwrite_locked_candidates(tmp_path):
    # Point config at nothing we will actually fetch: refuse happens before or after
    # collect; we pass --out to the locked path and no overwrite flag.
    import hashlib
    locked = require_local_table(ROOT / "data" / "sampling" / "neutral_random_candidates_v1.csv")
    before = locked.read_bytes()
    digest = hashlib.sha256(before).hexdigest()
    rc = collect.main([
        "--config", str(ROOT / "data" / "collectors.json"),
        "--errors", str(tmp_path / "errors.csv"),
        "--out", str(locked),
        "--from", "2026-05-01",
        "--to", "2026-05-01",
        "--outlets", "newsday",
        "--delay", "0",
        "--run-id", "test-no-overwrite",
    ])
    assert rc == 1
    assert locked.read_bytes() == before
    assert hashlib.sha256(locked.read_bytes()).hexdigest() == digest


def test_main_exits_nonzero_when_an_error_was_logged(tmp_path):
    err = tmp_path / "errors.csv"
    out = tmp_path / "candidates.csv"
    cfg = tmp_path / "collectors.json"
    cfg.write_text(json.dumps({
        "outlets": {
            "newsday": {"name": "Newsday", "rss": ["https://newsday.co.za/feed/"], "sitemaps": []}
        }
    }), encoding="utf-8")

    orig_init = collect.Collector.__init__

    def init_with_failing_opener(self, *args, **kwargs):
        orig_init(self, *args, **kwargs)

        def opener(req, timeout, context):
            raise urllib.error.URLError(
                ssl.SSLCertVerificationError("unable to get local issuer certificate")
            )

        self._opener = opener

    collect.Collector.__init__ = init_with_failing_opener
    try:
        rc = collect.main([
            "--config", str(cfg),
            "--errors", str(err),
            "--out", str(out),
            "--from", "2026-05-01",
            "--to", "2026-11-20",
            "--outlets", "newsday",
            "--delay", "0",
            "--run-id", "test-fail-closed",
        ])
    finally:
        collect.Collector.__init__ = orig_init
    assert rc == 1
    rows = list(csv.DictReader(err.open(encoding="utf-8")))
    assert len(rows) >= 1
    assert out.is_file()  # still wrote; exit is non-zero


def test_read_capped_rejects_oversized_body():
    import io
    small = io.BytesIO(b"abc")
    assert collect.read_capped(small, limit=10) == b"abc"
    big = io.BytesIO(b"x" * 50)
    with pytest.raises(collect.ResponseTooLarge):
        collect.read_capped(big, limit=10)


def test_load_private_name_terms_fails_if_file_missing(tmp_path):
    missing = tmp_path / "does-not-exist.txt"
    with pytest.raises(FileNotFoundError, match="required"):
        sampler.load_private_name_terms(missing)


def test_read_capped_default_limit_is_five_million():
    """Catch a read_capped revert (uncapped read) or a raised MAX_RESPONSE_BYTES."""
    import inspect
    default = inspect.signature(collect.read_capped).parameters["limit"].default
    assert default == 5_000_000
    assert collect.MAX_RESPONSE_BYTES == 5_000_000
    assert default == collect.MAX_RESPONSE_BYTES
    # Calling without an explicit limit must use that 5 MB cap.
    ok = io.BytesIO(b"x" * 5_000_000)
    assert len(collect.read_capped(ok)) == 5_000_000
    too_big = io.BytesIO(b"x" * (5_000_000 + 1))
    with pytest.raises(collect.ResponseTooLarge, match="5000000"):
        collect.read_capped(too_big)


def test_draw_fails_closed_when_names_file_missing(tmp_path):
    rule = json.loads((ROOT / "data" / "sampling" / "neutral_random_v1.json").read_text(encoding="utf-8"))
    candidates = [
        {
            "outlet_id": "newsday",
            "url": "https://newsday.co.za/south-africa/1/ordinary-story/",
            "title": "ordinary",
            "published_at": "2026-06-02T09:00:00+0200",
            "date_source": "rss_pubDate",
            "source_url": "",
            "source_kind": "rss",
        }
    ]
    missing = tmp_path / "does-not-exist.txt"
    with pytest.raises(FileNotFoundError, match="required"):
        sampler.draw(candidates, rule, set(), names_path=missing)


def test_paywalled_draw_is_replaced_by_unused0_of_its_own_stratum():
    """A later-found paywall is replaced by unused[0] of that outlet-week, in sort order."""
    rule = json.loads((ROOT / "data" / "sampling" / "neutral_random_v1.json").read_text(encoding="utf-8"))
    # 2026-05-04 is Monday of 2026-W19; 2026-05-11 is 2026-W20.
    week19 = [
        {
            "outlet_id": "newsday",
            "url": f"https://newsday.co.za/south-africa/{n}/story-{n}/",
            "title": f"t{n}",
            "published_at": f"2026-05-0{n}T09:00:00+0200",
            "date_source": "rss_pubDate",
            "source_url": "",
            "source_kind": "rss",
        }
        for n in (4, 5, 6, 7)
    ]
    week20 = {
        "outlet_id": "newsday",
        "url": "https://newsday.co.za/south-africa/11/story-11/",
        "title": "other-week",
        "published_at": "2026-05-11T09:00:00+0200",
        "date_source": "rss_pubDate",
        "source_url": "",
        "source_kind": "rss",
    }
    candidates = week19 + [week20]
    # Pretend the draw took the 2nd and 4th of W19 (05 and 07 May).
    drawn_urls = {
        "https://newsday.co.za/south-africa/5/story-5/",
        "https://newsday.co.za/south-africa/7/story-7/",
    }
    unused = sampler.remainders_by_stratum(
        candidates, rule, set(), drawn_urls, names_path=SYNTHETIC_NAMES
    )
    pool = unused[("newsday", "2026-W19")]
    assert [r["url"] for r in pool] == [
        "https://newsday.co.za/south-africa/4/story-4/",
        "https://newsday.co.za/south-africa/6/story-6/",
    ]
    # The drawn 5 May URL is later found paywalled: replace with unused[0] of W19.
    nxt, rest = sampler.take_replacement(pool)
    assert nxt["url"] == "https://newsday.co.za/south-africa/4/story-4/"
    assert [r["url"] for r in rest] == ["https://newsday.co.za/south-africa/6/story-6/"]
    # Another week's remainder is not the replacement.
    other = unused[("newsday", "2026-W20")]
    assert [r["url"] for r in other] == ["https://newsday.co.za/south-africa/11/story-11/"]
    assert nxt["url"] not in {r["url"] for r in other}


def test_take_replacement_returns_none_when_stratum_exhausted():
    nxt, rest = sampler.take_replacement([])
    assert nxt is None
    assert rest == []


def test_sampler_main_does_not_write_when_candidates_hash_mismatches(tmp_path):
    rule = json.loads((ROOT / "data" / "sampling" / "neutral_random_v1.json").read_text(encoding="utf-8"))
    rule["candidates_sha256"] = "0" * 64
    rule_path = tmp_path / "rule.json"
    rule_path.write_text(json.dumps(rule), encoding="utf-8")
    out = tmp_path / "draw.csv"
    cand = require_local_table(ROOT / "data" / "sampling" / "neutral_random_candidates_v1.csv")
    rc = sampler.main([
        "--rule", str(rule_path),
        "--candidates", str(cand),
        "--out", str(out),
        "--names", str(SYNTHETIC_NAMES),
    ])
    assert rc == 1
    assert not out.exists()


def test_sampler_refuses_locked_draw_write_on_draw_hash_mismatch(tmp_path, monkeypatch):
    require_local_table(ROOT / "data" / "sampling" / "neutral_random_candidates_v1.csv")
    rule = json.loads((ROOT / "data" / "sampling" / "neutral_random_v1.json").read_text(encoding="utf-8"))
    # Candidates hash is valid; pretend the would-be draw does not match the pin.
    locked = tmp_path / "neutral_random_draw_v1.csv"
    locked.write_text("sentinel-before\n", encoding="utf-8")
    monkeypatch.setattr(sampler, "LOCKED_DRAW", locked)
    # Draw an empty payload that cannot match the locked draw hash.
    monkeypatch.setattr(sampler, "draw", lambda *a, **k: ([], []))
    rc = sampler.main([
        "--rule", str(ROOT / "data" / "sampling" / "neutral_random_v1.json"),
        "--candidates", str(ROOT / "data" / "sampling" / "neutral_random_candidates_v1.csv"),
        "--out", str(locked),
        "--names", str(SYNTHETIC_NAMES),
    ])
    assert rc == 1
    assert locked.read_text(encoding="utf-8") == "sentinel-before\n"


def test_collect_main_does_not_write_when_coverage_fails(tmp_path, monkeypatch):
    locked = tmp_path / "neutral_random_candidates_v1.csv"
    locked.write_text("sentinel-before\n", encoding="utf-8")
    monkeypatch.setattr(collect, "LOCKED_CANDIDATES", locked)

    cfg = tmp_path / "collectors.json"
    cfg.write_text(json.dumps({
        "outlets": {
            "newsday": {"name": "Newsday", "rss": ["https://newsday.co.za/feed/"], "sitemaps": []}
        }
    }), encoding="utf-8")

    orig_collect = collect.Collector.collect_outlet

    def few(self, outlet_id, window_start, window_end):
        return []

    monkeypatch.setattr(collect.Collector, "collect_outlet", few)
    rc = collect.main([
        "--config", str(cfg),
        "--errors", str(tmp_path / "errors.csv"),
        "--out", str(locked),
        "--from", "2026-05-01",
        "--to", "2026-05-01",
        "--outlets", "newsday",
        "--delay", "0",
        "--run-id", "test-coverage-no-write",
        "--overwrite-locked-candidates",
    ])
    assert rc == 1
    assert locked.read_text(encoding="utf-8") == "sentinel-before\n"


def test_isAccessibleForFree_false_is_paywalled():
    html = """<html><script type="application/ld+json">
    {"@type":"NewsArticle","isAccessibleForFree":false,"articleBody":"x"}
    </script></html>"""
    access, reason = fetch_draw.is_free_access(html, "x" * 2000, "https://www.news24.com/politics/example-20260501-0001")
    assert access == "paywalled"
    assert "isAccessibleForFree=false" in reason


def test_isAccessibleForFree_true_is_not_paywalled_by_that_flag():
    html = """<html><script type="application/ld+json">
    {"@type":"NewsArticle","isAccessibleForFree":true,"articleBody":"%s"}
    </script><div class="article-locked"></div></html>""" % ("body " * 400)
    access, reason = fetch_draw.is_free_access(html, "body " * 400, "https://www.news24.com/politics/example-20260501-0001")
    assert access == "full_text_curl"
    assert "isAccessibleForFree=false" not in reason


def test_article_locked_css_alone_is_not_a_paywall():
    html = "<html><div class=\"article-locked\">%s</div></html>" % ("free text " * 400)
    body = "free text " * 400
    access, reason = fetch_draw.is_free_access(html, body, "https://www.news24.com/politics/example-20260501-0001")
    assert access == "full_text_curl"


def test_replacement_attempts_file_replays_pop0_chain():
    path = require_local_table(ROOT / "data" / "sampling" / "neutral_random_v1_replacement_attempts.csv")
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    assert rows
    assert sum(1 for r in rows if r["outcome"] == "rejected") == 119
    # A known replaced slot: first attempt is the original drawn URL; last is the fetched URL.
    status = { (r["outlet_id"], r["iso_week"], r["draw_index"]): r
               for r in csv.DictReader((ROOT / "data" / "sampling" / "neutral_random_v1_fetch_status.csv").open(encoding="utf-8")) }
    by_slot = {}
    for r in rows:
        by_slot.setdefault((r["outlet_id"], r["iso_week"], r["draw_index"]), []).append(r)
    replaced = 0
    for key, attempts in by_slot.items():
        attempts.sort(key=lambda r: int(r["attempt_index"]))
        st = status[key]
        depth = int(st.get("replacement_depth") or 0)
        if depth == 0:
            assert len(attempts) == 1 and attempts[0]["outcome"] == "accepted"
            continue
        replaced += 1
        assert attempts[0]["url"] == (st.get("original_url") or st["url"])
        assert attempts[0]["outcome"] == "rejected"
        assert attempts[-1]["url"] == st["url"]
        assert attempts[-1]["outcome"] == "accepted"
        assert len(attempts) == depth + 1
    assert replaced == 36


def test_check_staged_denylist_fails_closed_when_missing(tmp_path, monkeypatch):
    import check_staged_denylist as chk
    monkeypatch.setattr(chk, "NAMES", tmp_path / "absent.txt")
    assert chk.main() == 1

def test_fetch_draw_out_default_is_phase2_status():
    assert fetch_draw.DEFAULT_OUT.name == "neutral_random_v1_fetch_status_phase2.csv"
    assert fetch_draw.DEFAULT_OUT == fetch_draw.DATA / "sampling" / "neutral_random_v1_fetch_status_phase2.csv"


def test_fetch_draw_outlets_is_required(tmp_path):
    """A bare run must not pick an outlet list by default."""
    with pytest.raises(SystemExit):
        fetch_draw.main(["--out", str(tmp_path / "unused-fetch-status.csv"), "--delay", "0"])


def test_fetch_draw_main_returns_1_when_errors_logged(tmp_path, monkeypatch):
    """scripts/fetch_draw.py exits 1 when collector errors were logged (fail-closed).

    remainders_by_stratum would otherwise load the gitignored local denylist;
    this test points that call at the committed synthetic fixture so a clean
    clone (no tests/private_names.local.txt) still reaches the return-1 assertion.
    """
    orig = collect.ErrorLog.__init__

    def init_with_logged_error(self, path, run_id):
        orig(self, path, run_id)
        self.count = 1

    monkeypatch.setattr(collect.ErrorLog, "__init__", init_with_logged_error)
    real_terms = sampler.load_private_name_terms
    monkeypatch.setattr(
        fetch_draw.sampler,
        "load_private_name_terms",
        lambda path=None: real_terms(SYNTHETIC_NAMES),
    )
    require_local_table(ROOT / "data" / "sampling" / "neutral_random_candidates_v1.csv")
    out = tmp_path / "neutral_random_v1_fetch_status_phase2.csv"
    err = tmp_path / "collector_errors.csv"
    rc = fetch_draw.main([
        "--outlets", "no_such_outlet",
        "--out", str(out),
        "--errors", str(err),
        "--delay", "0",
        "--run-id", "test-fetch-draw-fail-closed",
    ])
    assert rc == 1
    assert out.is_file()  # still wrote; exit is non-zero



def test_arc_paywall_access_locked_is_paywalled():
    """CHG-MW-030: News24 Arc pages flag premium pieces with paywall_access=locked in page data."""
    body = "teaser and page chrome " * 120
    html = '<html><script>var d={"paywall_access":"locked","paywall_template":"news24-locked"};</script>%s</html>' % body
    access, reason = fetch_draw.is_free_access(html, body, "https://www.news24.com/business/companies/example-20261126-0709/")
    assert access == "paywalled"
    assert "paywall_access=locked" in reason


def test_arc_paywall_access_full_is_not_paywalled_by_that_flag():
    body = "free text " * 400
    html = '<html><script>var d={"paywall_access":"full"};</script>%s</html>' % body
    access, _ = fetch_draw.is_free_access(html, body, "https://www.news24.com/world/africa/example-20261120-0698/")
    assert access == "full_text_curl"


def test_home_page_is_not_an_article():
    body = "headline " * 400
    access, reason = fetch_draw.is_free_access("<html>%s</html>" % body, body, "https://www.citizen.co.za/")
    assert access == "not_article"


# ---- CHG-MW-030 r2: owner rule of 10 Dec 2026 (code what a non-subscriber sees) ----
LOCKED_ARC_HTML = """<html><head><title>X | Headline – news24</title>
<meta name="description" content="Herman Mashaba chose revenge politics over putting the wishes of voters first, writes a columnist."/>
<meta property="og:image:alt" content="A leader is sworn in at the first council meeting."/>
<script>Fusion.globalContent={"paywall_access":"locked","content_elements":[{"type":"text","content":"HIDDEN BODY MUST NEVER BE READ"}]};</script>
<script type="application/ld+json">{"@type":"NewsArticle","isAccessibleForFree":false,"articleBody":"HIDDEN LD BODY MUST NEVER BE READ"}</script>
</head><body><h1 class="b-headline">A | Visible headline</h1>
<figure><figcaption>A visible caption about the council meeting.</figcaption></figure>
<article class="b-article-body"></article><div class="b-paywall-block">Subscribe</div></body></html>"""


def test_visible_portion_reads_only_what_a_non_subscriber_sees():
    p = fetch_draw.visible_portion(LOCKED_ARC_HTML)
    assert p["headline"] == "A | Visible headline"
    assert p["standfirst"].startswith("Herman Mashaba chose revenge politics")
    assert "A visible caption about the council meeting." in p["captions"]
    assert p["free_paragraphs"] == []
    blob = repr(p)
    assert "HIDDEN" not in blob
    assert fetch_draw.portion_is_readable(p)


def test_visible_portion_picks_up_free_teaser_paragraphs():
    html = LOCKED_ARC_HTML.replace('<article class="b-article-body"></article>',
                                   '<article class="b-article-body"><p>First free teaser paragraph that is long enough to count.</p></article>')
    assert fetch_draw.visible_portion(html)["free_paragraphs"] == ["First free teaser paragraph that is long enough to count."]


def test_locked_page_with_nothing_visible_is_not_readable():
    html = '<html><script>x={"paywall_access":"locked"};</script><h1>T</h1><article class="b-article-body"></article></html>'
    assert not fetch_draw.portion_is_readable(fetch_draw.visible_portion(html))


def test_locked_page_is_still_classified_as_locked_and_home_page_still_rejected():
    access, _ = fetch_draw.is_free_access(LOCKED_ARC_HTML, "", "https://www.news24.com/opinions/x-20261123-1128/")
    assert access == "paywalled"
    access, _ = fetch_draw.is_free_access("<html></html>", "x" * 900, "https://www.citizen.co.za/")
    assert access == "not_article"


def test_fetch_draw_paywall_mode_defaults_to_free_portion():
    import inspect
    src = inspect.getsource(fetch_draw.main)
    assert '"--paywall-mode"' in src and 'default="free_portion"' in src


def test_private_candidate_tables_are_not_tracked_and_pins_are_recorded():
    """RFC-CHG-MW-030 (owner, 10 Dec 2026, option A): no candidate or replacement-attempt table is tracked."""
    import subprocess
    try:
        files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("not a git checkout")
    assert not [f for f in files if f.startswith("data/sampling/") and ("candidates" in f or "replacement_attempts" in f)]
    v1 = json.loads((ROOT / "data" / "sampling" / "neutral_random_v1.json").read_text(encoding="utf-8"))
    assert v1["candidates_sha256"].startswith("132469fa")
    assert len(v1["candidates_full_urls_local_sha256"]) == 64


def test_local_full_url_v1_candidates_copy_matches_its_pin():
    import hashlib
    path = require_local_table(ROOT / "data" / "sampling" / "neutral_random_candidates_v1.full_urls.local.csv")
    v1 = json.loads((ROOT / "data" / "sampling" / "neutral_random_v1.json").read_text(encoding="utf-8"))
    assert hashlib.sha256(path.read_bytes()).hexdigest() == v1["candidates_full_urls_local_sha256"]


def test_local_v2_candidates_match_the_v2_pin():
    import hashlib
    path = require_local_table(ROOT / "data" / "sampling" / "neutral_random_candidates_v2.csv")
    v2 = json.loads((ROOT / "data" / "sampling" / "neutral_random_v2.json").read_text(encoding="utf-8"))
    assert hashlib.sha256(path.read_bytes()).hexdigest() == v2["candidates_sha256"]


# ---- CHG-MW-039: outlets configured visible_scope=free_portion never store the full body ----
FREE_PORTION_FIXTURE = ROOT / "tests" / "fixtures" / "free_portion_outlet_full_articlebody.html"
FREE_PORTION_OUTLETS = ("timeslive", "sunday_times", "business_day", "netwerk24", "rapport")

LOCKED_PORTION_FIXTURE = """<!doctype html><html><head><title>Locked story</title>
<meta property="og:title" content="Locked story"/>
<meta property="og:description" content="A short public summary of the locked story that every reader can see."/>
<script type="application/ld+json">{"@type":"NewsArticle","isAccessibleForFree":false,"articleBody":"FULLBODYMARKER hidden subscriber text."}</script>
</head><body><h1>Locked story</h1>
<figure><figcaption>Caption of the locked story.</figcaption></figure>
<article class="b-article-body"><p>TEASERMARKER the opening paragraph shown before the paywall notice.</p></article>
<div class="paywall">Subscribe to continue reading</div>
</body></html>"""


def _run_fetch_draw(tmp_path, monkeypatch, pages):
    """Run fetch_draw.main() on a temporary draw. pages maps outlet id -> HTML served for it.
    Only the network request is replaced; classification and file writing are the real ones."""
    data = tmp_path / "data"
    data.mkdir(exist_ok=True)
    # These helper runs exercise the free-portion safety guard with the new outlets active.
    # In this temporary copy only, enable the outlets that the committed configuration disables
    # because of publisher terms, so the same storage guard is tested for every configured outlet.
    test_config = json.loads((ROOT / "data" / "collectors.json").read_text(encoding="utf-8"))
    for oid, outlet in test_config["outlets"].items():
        if outlet.get("collector_enabled") is False:
            outlet.pop("collector_enabled")
            outlet["terms_checked"] = dict(outlet.get("terms_checked") or {}, automated_collection="not_addressed")
            if outlet["terms_checked"].get("owner_decision") == "keep automated collection paused":
                outlet["terms_checked"].pop("owner_decision")
    (data / "collectors.json").write_text(json.dumps(test_config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (data / "method_flags.json").write_bytes((ROOT / "data" / "method_flags.json").read_bytes())
    monkeypatch.setattr(fetch_draw, "DATA", data)
    rule = tmp_path / "rule.json"
    rule.write_text(json.dumps({
        "algorithm_id": "neutral_random_v7",
        "seed": 1,
        "window_start": "2026-12-01",
        "window_end": "2026-12-29",
    }), encoding="utf-8")
    fields = ["algorithm_id", "outlet_id", "iso_week", "draw_index", "url", "published_at"]
    draw = tmp_path / "draw.csv"
    by_url = {}
    with draw.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for n, (oid, html) in enumerate(pages.items(), 1):
            url = f"https://example.org/news/{oid}-story-2026-12-20/"
            by_url[url] = html
            w.writerow({"algorithm_id": "neutral_random_v7", "outlet_id": oid,
                        "iso_week": "2026-W51", "draw_index": n, "url": url,
                        "published_at": "2026-12-20T08:00:00+0200"})
    candidates = tmp_path / "candidates.csv"
    with candidates.open("w", newline="", encoding="utf-8") as fh:
        csv.DictWriter(fh, fieldnames=fields).writeheader()

    calls = []

    def fake_fetch(self, url, outlet_id=""):
        calls.append((url, outlet_id))
        return by_url[url].encode("utf-8")

    monkeypatch.setattr(collect.Collector, "fetch_bytes", fake_fetch)
    out = tmp_path / "neutral_random_v7_fetch_status.csv"
    rc = fetch_draw.main([
        "--rule", str(rule), "--candidates", str(candidates), "--draw", str(draw),
        "--out", str(out), "--outlets", ",".join(pages),
        "--errors", str(tmp_path / "errors.csv"), "--delay", "0", "--run-id", "test-free-portion",
    ])
    assert rc == 0
    assert len(calls) == len(pages)
    with out.open(newline="", encoding="utf-8") as fh:
        rows = {r["outlet_id"]: r for r in csv.DictReader(fh)}
    return data, rows


def _stored(data, row):
    folder = data / "fetched_articles" / "neutral_random_v7" / row["outlet_id"]
    text = (data / row["text_relpath"]).read_text(encoding="utf-8")
    return text, sorted(p.suffix for p in folder.iterdir()), folder


def test_fetch_draw_applies_outlet_visible_scope_end_to_end(tmp_path, monkeypatch):
    html = FREE_PORTION_FIXTURE.read_text(encoding="utf-8")
    data, rows = _run_fetch_draw(tmp_path, monkeypatch, {"timeslive": html, "iol": html})
    text, suffixes, folder = _stored(data, rows["timeslive"])
    assert rows["timeslive"]["status"] == "free_portion"
    assert rows["timeslive"]["visible_scope"] == "free_portion"
    assert "FULLBODYMARKER" not in text
    assert suffixes == [".txt"]
    for p in folder.iterdir():
        assert "FULLBODYMARKER" not in p.read_text(encoding="utf-8")

    full, full_suffixes, _ = _stored(data, rows["iol"])
    assert rows["iol"]["status"] == "fetched"
    assert rows["iol"]["visible_scope"] == "full_text"
    assert full_suffixes == [".html", ".txt"]
    assert "FULLBODYMARKER" in full


def test_free_portion_outlet_never_stores_full_body_or_jsonld_articlebody(tmp_path, monkeypatch):
    scopes = fetch_draw.outlet_visible_scopes()
    for oid in FREE_PORTION_OUTLETS:
        assert scopes[oid] == "free_portion", oid
    html = FREE_PORTION_FIXTURE.read_text(encoding="utf-8")
    # The page reader does see these body paragraphs, so their absence below is due to enforcement.
    assert any("FULLBODYMARKER" in p for p in fetch_draw.visible_portion(html)["free_paragraphs"])
    # The fixture has no paywall marker, so detection alone would call it full text.
    access, _ = fetch_draw.is_free_access(
        html, "x" * 1000, "https://www.timeslive.co.za/news/example-2026-12-20/")
    assert access == "full_text_curl"
    data, rows = _run_fetch_draw(tmp_path, monkeypatch, {oid: html for oid in FREE_PORTION_OUTLETS})
    expected = "\n".join([
        "Budget speech reaction",
        "Analysts gave mixed reactions to the budget speech, with two parties welcoming the spending plan.",
        "Caption of the budget session in Parliament.",
    ])
    for oid in FREE_PORTION_OUTLETS:
        row = rows[oid]
        assert row["status"] == "free_portion", oid
        assert row["access"] == "free_portion", oid
        assert row["visible_scope"] == "free_portion", oid
        text, suffixes, _ = _stored(data, row)
        assert text.split("\n\n", 1)[1] == expected + "\n", oid
        assert "FULLBODYMARKER" not in text, oid
        assert row["body_chars"] == str(len(expected)), oid
        assert suffixes == [".txt"], oid


def test_full_text_outlet_keeps_existing_classification(tmp_path, monkeypatch):
    html = FREE_PORTION_FIXTURE.read_text(encoding="utf-8")
    data, rows = _run_fetch_draw(tmp_path, monkeypatch, {"iol": html})
    assert rows["iol"]["status"] == "fetched"
    assert rows["iol"]["visible_scope"] == "full_text"
    text, _, _ = _stored(data, rows["iol"])
    assert "FULLBODYMARKER" in text


def test_marked_locked_and_unmarked_pages_store_the_allowed_portions(tmp_path, monkeypatch):
    unlocked = FREE_PORTION_FIXTURE.read_text(encoding="utf-8")
    locked_dir = tmp_path / "locked"
    unmarked_dir = tmp_path / "unmarked"
    locked_dir.mkdir()
    unmarked_dir.mkdir()

    data, rows = _run_fetch_draw(locked_dir, monkeypatch, {
        oid: LOCKED_PORTION_FIXTURE for oid in FREE_PORTION_OUTLETS})
    locked_expected = "\n".join([
        "Locked story",
        "A short public summary of the locked story that every reader can see.",
        "Caption of the locked story.",
        "TEASERMARKER the opening paragraph shown before the paywall notice.",
    ])
    for oid in FREE_PORTION_OUTLETS:
        row = rows[oid]
        assert row["status"] == "free_portion", oid
        assert row["visible_scope"] == "free_portion", oid
        text, suffixes, _ = _stored(data, row)
        assert text.split("\n\n", 1)[1] == locked_expected + "\n", oid
        assert "FULLBODYMARKER" not in text
        assert suffixes == [".txt"]

    data, rows = _run_fetch_draw(unmarked_dir, monkeypatch, {
        oid: unlocked for oid in FREE_PORTION_OUTLETS})
    unmarked_expected = "\n".join([
        "Budget speech reaction",
        "Analysts gave mixed reactions to the budget speech, with two parties welcoming the spending plan.",
        "Caption of the budget session in Parliament.",
    ])
    for oid in FREE_PORTION_OUTLETS:
        row = rows[oid]
        assert row["status"] == "free_portion", oid
        assert row["visible_scope"] == "free_portion", oid
        text, suffixes, _ = _stored(data, row)
        assert text.split("\n\n", 1)[1] == unmarked_expected + "\n", oid
        assert suffixes == [".txt"]


def test_free_portion_rows_never_write_served_html(tmp_path, monkeypatch):
    unlocked = FREE_PORTION_FIXTURE.read_text(encoding="utf-8")
    first = tmp_path / "first"
    second = tmp_path / "second"
    first.mkdir()
    second.mkdir()
    for folder, pages in (
        (first, {"timeslive": unlocked, "news24": LOCKED_PORTION_FIXTURE, "iol": unlocked}),
        (second, {"netwerk24": LOCKED_PORTION_FIXTURE}),
    ):
        data, rows = _run_fetch_draw(folder, monkeypatch, pages)
        for oid, row in rows.items():
            text, suffixes, out_dir = _stored(data, row)
            if oid == "iol":
                assert suffixes == [".html", ".txt"]
            else:
                assert row["visible_scope"] == "free_portion", oid
                assert suffixes == [".txt"], oid
                for p in out_dir.iterdir():
                    stored = p.read_text(encoding="utf-8")
                    assert "<html" not in stored and "<!doctype" not in stored.lower()
                    assert "articleBody" not in stored
