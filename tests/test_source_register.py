"""Structure and policy checks for data/source_register.json (RFC-CHG-MW-019)."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from urllib.parse import urlparse

import pytest

ROOT = Path(__file__).resolve().parents[1]
REG = json.loads((ROOT / "data" / "source_register.json").read_text(encoding="utf-8"))
SOURCES = REG["sources"]

GRANDFATHERED = {
    "city_press", "rapport", "maroela", "moneyweb", "groundup",
    "biznews", "daily_investor", "ewn", "newsday",
}
NEW_OUTLETS = {
    "sabc_news", "iol", "daily_maverick", "mail_guardian",
    "timeslive", "citizen", "sowetan",
}
REQUIRED = {
    "id", "name", "cohort", "outlet_type", "in_publications_csv", "in_collectors_json",
    "homepage", "homepage_http_status", "tls_ok", "feeds", "sitemaps", "robots",
    "access_status", "access_evidence", "ingest_method", "rollout_stage", "cadence",
    "known_limits",
}
COHORTS = {"opinion_alignment", "grandfathered", "new_outlet"}
OUTLET_TYPES = {"news", "opinion", "mixed", "unassigned"}
INGEST_METHODS = {"rss", "sitemap", "news_sitemap", "dated_sitemap", "none"}
FACT_LABELS = ["Proven", "Established", "Alleged", "Disputed", "Not established"]


def _domain(host: str) -> str:
    labels = host.split(".")
    return ".".join(labels[-3:] if host.endswith((".co.za", ".org.za")) else labels[-2:])


def _urls(src):
    yield src["homepage"]
    for f in src["feeds"] + src["sitemaps"]:
        yield f["url"]


def test_register_ids_unique_and_cohorts_complete():
    ids = [s["id"] for s in SOURCES]
    assert len(ids) == len(set(ids))
    assert {s["id"] for s in SOURCES if s["cohort"] == "grandfathered"} == GRANDFATHERED
    assert {s["id"] for s in SOURCES if s["cohort"] == "new_outlet"} == NEW_OUTLETS
    assert [s["id"] for s in SOURCES if s["cohort"] == "opinion_alignment"] == ["politicsweb"]
    assert len(SOURCES) == 17


def test_required_fields_and_enums():
    for s in SOURCES:
        assert REQUIRED <= set(s), s["id"]
        assert s["cohort"] in COHORTS
        assert s["outlet_type"] in OUTLET_TYPES
        assert s["access_status"] in REG["access_statuses"]
        assert s["ingest_method"] in INGEST_METHODS
        assert s["rollout_stage"] in {0, 1, 2, 3, 4}
        assert s["access_evidence"].strip() and s["known_limits"].strip()
    politicsweb = next(s for s in SOURCES if s["id"] == "politicsweb")
    assert politicsweb["outlet_type"] == "opinion" and politicsweb["label_display"] == "OPINION"


def test_policy_has_no_bypass_and_keeps_actor_meter_primary():
    p = REG["policy"]
    assert p["free_public_content_only"] is True
    assert p["paywall_bypass"] is False
    assert p["login"] is False
    assert p["user_agent_spoofing"] is False
    assert p["tls_verification"] is True
    assert p["scoring_model"] == "actor_for_against"
    assert p["left_right_meter"] == "deferred_off_pending_owner_go"
    assert p["fact_labels"] == FACT_LABELS
    blob = json.dumps(REG).lower()
    for needle in ("verify=false", "cert_none", "unverified", "bypass_enabled", "archive.ph", "12ft"):
        assert needle not in blob
    # No per-source switch may turn a bypass, login or lean meter on.
    for s in SOURCES:
        for k, v in s.items():
            if re.search(r"bypass|login|spoof|lean|left_right", k):
                assert v is False, (s["id"], k)


def test_urls_are_https_plain_and_use_known_hosts():
    for s in SOURCES:
        for u in _urls(s):
            parsed = urlparse(u)
            assert parsed.scheme == "https", u
            assert parsed.hostname and "@" not in parsed.netloc, u
            assert not re.search(r"(?i)(token|password|passwd|apikey|api_key|session)=", u), u
    # Feed and sitemap URLs must sit on the outlet's own registrable domain.
    for s in SOURCES:
        home = _domain(urlparse(s["homepage"]).hostname)
        for f in s["feeds"] + s["sitemaps"]:
            if f["http_status"] == "tls_error":
                continue  # recorded failure, never fetched
            assert _domain(urlparse(f["url"]).hostname) == home, (s["id"], f["url"])


def test_verified_urls_have_a_status_and_a_date():
    for s in SOURCES:
        for f in s["feeds"] + s["sitemaps"]:
            assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", f["verified_on"])
            assert f["http_status"] == 200 or f["http_status"] == "tls_error" or isinstance(f["http_status"], int)
            assert f["kind"]


def test_blocked_closed_and_unverified_sources_do_not_ingest():
    for s in SOURCES:
        if s["access_status"] in {"blocked", "closed", "not_established"}:
            assert s["ingest_method"] == "none", s["id"]
            assert s["cadence"] == "none"
        if s["ingest_method"] != "none":
            assert s["tls_ok"] is True, s["id"]
            usable = [f for f in s["feeds"] + s["sitemaps"] if f["http_status"] == 200 and f.get("items_observed") != 0]
            assert usable, s["id"]
    blocked = next(s for s in SOURCES if s["id"] == "sabc_news")
    assert blocked["access_status"] == "blocked" and not blocked["feeds"] and not blocked["sitemaps"]
    assert blocked["homepage_http_status"] == "tls_error"
    assert "Blocked (TLS)" in blocked["access_evidence"]


def test_register_matches_publications_and_collectors():
    pubs = {r["id"] for r in csv.DictReader((ROOT / "data" / "publications.csv").open(encoding="utf-8"))}
    collectors = set(json.loads((ROOT / "data" / "collectors.json").read_text(encoding="utf-8"))["outlets"])
    for s in SOURCES:
        assert s["in_publications_csv"] == (s["id"] in pubs), s["id"]
        assert s["in_collectors_json"] == (s["id"] in collectors), s["id"]


def test_per_item_skip_rules_cover_paywall_signals():
    rules = " ".join(REG["per_item_skip_rules"]).lower()
    for needle in ("isaccessibleforfree", "member-only", "teaser", "sponsored"):
        assert needle in rules


def test_register_has_no_box_paths_or_private_names():
    blob = json.dumps(REG)
    assert not re.search(r"/(workspace|home/box|tmp)/", blob)
    names_path = ROOT / "tests" / "private_names.local.txt"
    if not names_path.is_file():
        pytest.skip("tests/private_names.local.txt not present (local-only denylist)")
    low = blob.lower()
    for line in names_path.read_text(encoding="utf-8").splitlines():
        term = line.strip()
        if term and not term.startswith("#"):
            assert term.lower() not in low


def test_only_privacy_contact_address_is_used():
    emails = set(re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", json.dumps(REG)))
    assert emails <= {"privacy@grokforum.site"}
