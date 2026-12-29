"""CHG-MW-037: every finding's weight and signed score follow the METHODOLOGY driver table."""
import copy
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402


def methodology_weights():
    text = (ROOT / "docs" / "METHODOLOGY.md").read_text(encoding="utf-8")
    section = text.split("## 3. Drivers and weights", 1)[1].split("\n## ", 1)[0]
    weights = {}
    for line in section.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and re.fullmatch(r"\x60[a-z_]+\x60", cells[1]):
            m = re.match(r"\*\*([−-]?[0-9]+(?:\.[0-9]+)?)\*\*", cells[2])
            assert m, line
            code = cells[1].strip("\x60")
            assert code not in weights, code
            weights[code] = float(m.group(1).replace("−", "-"))
    return weights


# Exact pre-existing deviations, historically frozen (CHG-MW-008): source and id,
# then driver, direction, weight, signed score. No other finding may deviate.
HISTORICAL = {
    ('data/dailyinvestor_pilot_findings.json', 'F-DI-02'): ('framing', 'AGAINST', 1.25, -1.25),
    ('data/dailyinvestor_pilot_findings.json', 'F-DI-05'): ('omission', 'AGAINST', 1.25, -1.25),
    ('data/dailyinvestor_pilot_findings.json', 'F-DI-07'): ('one_sided_sourcing', 'AGAINST', 1.25, -1.25),
    ('data/dailyinvestor_pilot_findings.json', 'F-DI-09'): ('one_sided_sourcing', 'FOR', 1, 1),
    ('data/dailyinvestor_pilot_findings.json', 'F-DI-11'): ('loaded_label', 'AGAINST', 1.25, -1.25),
    ('data/dailyinvestor_pilot_findings.json', 'F-DI-12'): ('framing', 'FOR', 0.75, 0.75),
    ('data/dailyinvestor_pilot_findings.json', 'F-DI-13'): ('loaded_label', 'AGAINST', 1, -1),
    ('data/dailyinvestor_pilot_findings.json', 'F-DI-15'): ('one_sided_sourcing', 'AGAINST', 1.25, -1.25),
    ('data/dailyinvestor_pilot_findings.json', 'F-DI-16'): ('framing', 'FOR', 0.5, 0.5),
    ('data/dailyinvestor_pilot_findings.json', 'F-DI-17'): ('framing', 'FOR', 0.75, 0.75),
    ('data/dailyinvestor_pilot_findings.json', 'F-DI-18'): ('framing', 'FOR', 0.75, 0.75),
    ('data/dailyinvestor_pilot_findings.json', 'F-DI-19'): ('framing', 'FOR', 1.25, 1.25),
    ('data/news24_pilot_findings.json', 'F-N24-FAV-ESKOM-01'): ('one_sided_sourcing', 'FOR', 1, 1),
    ('data/news24_pilot_findings.json', 'F-N24-FAV-SCHREIBER-02'): ('framing', 'FOR', 0.5, 0.5),
    ('data/news24_pilot_findings.json', 'F-N24-FAV-TAKEALOT-02'): ('framing', 'FOR', 1.5, 1.5),
    ('data/newsday_pilot_findings.json', 'F-ND-03'): ('one_sided_sourcing', 'AGAINST', 1, -1),
    ('data/newsday_pilot_findings.json', 'F-ND-04'): ('framing', 'FOR', 1.25, 1.25),
    ('data/newsday_pilot_findings.json', 'F-ND-05'): ('framing', 'AGAINST', 1.25, -1.25),
    ('data/newsday_pilot_findings.json', 'F-ND-06'): ('framing', 'AGAINST', 1.25, -1.25),
    ('data/newsday_pilot_findings.json', 'F-ND-08'): ('omission', 'AGAINST', 1.5, -1.5),
    ('data/newsday_pilot_findings.json', 'F-ND-09'): ('framing', 'AGAINST', 1.25, -1.25),
    ('data/newsday_pilot_findings.json', 'F-ND-10'): ('loaded_label', 'AGAINST', 1.25, -1.25),
    ('data/newsday_pilot_findings.json', 'F-ND-11'): ('framing', 'AGAINST', 0.75, -0.75),
    ('data/newsday_pilot_findings.json', 'F-ND-12'): ('one_sided_sourcing', 'AGAINST', 1, -1),
    ('data/newsday_pilot_findings.json', 'F-ND-13'): ('framing', 'FOR', 0.75, 0.75),
    ('data/newsday_pilot_findings.json', 'F-ND-15'): ('framing', 'AGAINST', 0.75, -0.75),
    ('data/newsday_pilot_findings.json', 'F-ND-16'): ('framing', 'AGAINST', 1.5, -1.5),
    ('data/newsday_pilot_findings.json', 'F-ND-17'): ('loaded_label', 'AGAINST', 1.25, -1.25),
    ('data/newsday_pilot_findings.json', 'F-ND-18'): ('framing', 'AGAINST', 1.25, -1.25),
    ('data/newsday_pilot_findings.json', 'F-ND-21'): ('framing', 'FOR', 0.75, 0.75),
    ('data/newsday_pilot_findings.json', 'F-ND-22'): ('framing', 'FOR', 0.5, 0.5),
}


def weight_errors(source, f, weights):
    fid = f.get("id")
    driver = f.get("driver")
    if driver not in weights:
        return [f"{source}:{fid}: unknown driver {driver!r}"]
    if f.get("direction") not in ("FOR", "AGAINST"):
        return [f"{source}:{fid}: unknown direction {f.get('direction')!r}"]
    weight = weights[driver]
    signed = weight if f["direction"] == "FOR" else -weight
    if driver == "correction":
        signed = abs(weight)
    signed = max(-2.0, min(2.0, signed))
    if f.get("accountability_status") == "accountability_exempt":
        signed = None
    legacy = HISTORICAL.get((source, fid))
    if legacy is not None:
        want = legacy
        got = (driver, f.get("direction"), f.get("weight"), f.get("signed_score"))
        return [] if got == want and f.get("methodology_version") == "0.3-draft" else [
            f"{source}:{fid}: historical frozen values {want!r}, got {got!r}"
        ]
    if f.get("weight") != weight or f.get("signed_score") != signed:
        return [
            f"{source}:{fid}: {driver} {f['direction']} requires weight {weight} and signed score {signed}; "
            f"got {f.get('weight')!r} and {f.get('signed_score')!r}"
        ]
    return []


def all_json_findings():
    for path in sorted((ROOT / "data").rglob("*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(doc, dict) and isinstance(doc.get("findings"), list):
            for f in doc["findings"]:
                yield path.relative_to(ROOT).as_posix(), f


def test_methodology_table_covers_every_official_driver():
    assert set(methodology_weights()) == set(build_site.DRIVER_NAMES)


def test_every_finding_uses_the_methodology_driver_weight():
    weights = methodology_weights()
    errors = []
    seen = set()
    for source, f in all_json_findings():
        seen.add((source, f["id"]))
        errors += weight_errors(source, f, weights)
    assert seen
    assert not errors, "\n".join(errors)
    assert set(HISTORICAL) <= seen


def test_self_consistent_wrong_weight_is_rejected():
    weights = methodology_weights()
    f = {"id": "F-TEST", "driver": "loaded_label", "direction": "AGAINST",
         "weight": 1.0, "signed_score": -1.0, "methodology_version": "0.5-draft"}
    assert weight_errors("data/test.json", f, weights)
    good = copy.deepcopy(f)
    good.update(weight=1.5, signed_score=-1.5)
    assert not weight_errors("data/test.json", good, weights)
    old_label = dict(f, methodology_version="0.3-draft")
    assert weight_errors("data/test.json", old_label, weights)
    unknown = dict(good, driver="not_a_driver")
    assert weight_errors("data/test.json", unknown, weights)


def test_v6_findings_render_corrected_scores_and_daily_maverick_scorecard(tmp_path):
    out = tmp_path / "site"
    build_site.build(out)
    doc = json.loads((ROOT / "data" / "dailymaverick_phase2_findings.json").read_text(encoding="utf-8"))
    v6 = [f for f in doc["findings"] if f.get("coder") == "mediawatch-sa-037"]
    assert {f["actor"] for f in v6} == {"Ernst Roets", "Trump / US government", "Lex Libertas"}
    for f in v6:
        page = (out / "f" / build_site.slug(f["id"]) / "index.html").read_text(encoding="utf-8")
        assert "<dt>Signed score</dt><dd>-1.50 " in page, f["id"]
        assert html.unescape(page).find(f["quote"]) >= 0, f["id"]
        for other in v6:
            if other is not f:
                assert f["quote"] not in other["quote"] and other["quote"] not in f["quote"]
    rows = {r["actor"]: r for r in build_site.scorecards(doc["findings"])}
    assert (rows["Trump / US government"]["n"], rows["Trump / US government"]["mean"]) == (2, -1.25)
    assert (rows["Ernst Roets"]["n"], rows["Ernst Roets"]["mean"]) == (1, -1.5)
    assert (rows["Lex Libertas"]["n"], rows["Lex Libertas"]["mean"]) == (1, -1.5)
