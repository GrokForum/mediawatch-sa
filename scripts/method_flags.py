"""CHG-MW-039 switches, all approved and enabled by the owner in CHG-MW-040 (29 Dec 2026).
False restores the earlier behaviour for that item; a missing file or missing flag is also
false (fail-safe). Non-boolean values and duplicate keys are rejected."""
from __future__ import annotations

import json
from pathlib import Path

FLAGS = (
    "coverage_gate_retired",
    "status_split",
    "new_register_entries_active",
    "collector_expansion_active",
    "free_portion_sampling_active",
)
ORIGINAL_COLLECTOR_OUTLETS = ("news24", "daily_investor", "newsday", "daily_maverick", "groundup", "citizen")
EXPANSION_COLLECTOR_OUTLETS = ("iol", "mail_guardian", "ewn", "maroela", "sowetan", "biznews", "moneyweb", "politicsweb")
FREE_PORTION_COLLECTOR_OUTLETS = ("timeslive", "sunday_times", "business_day", "netwerk24", "rapport")
NEW_REGISTER_ENTRIES = ("the_south_african", "briefly_news", "daily_dispatch", "politicsweb")


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key in data/method_flags.json: {key}")
        result[key] = value
    return result


def load_flags(data_dir) -> dict:
    flags = {name: False for name in FLAGS}
    path = Path(data_dir) / "method_flags.json"
    if not path.is_file():
        return flags
    doc = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_keys)
    if not isinstance(doc, dict):
        raise ValueError("data/method_flags.json must be a JSON object")
    for name, value in doc.items():
        if name == "note":
            continue
        if name not in flags:
            raise ValueError(f"unknown flag in data/method_flags.json: {name}")
        if not isinstance(value, bool):
            raise ValueError(f"data/method_flags.json: {name} must be true or false")
        flags[name] = value
    validate_combination(flags)
    return flags


def validate_combination(flags: dict) -> None:
    """Collector expansion includes Politicsweb, which must also be visible in the register."""
    if flags.get("collector_expansion_active") and not flags.get("new_register_entries_active"):
        raise ValueError(
            "data/method_flags.json: collector_expansion_active=true requires new_register_entries_active=true"
        )


def outlet_active(outlet_id: str, flags: dict, config: dict | None = None) -> bool:
    """Whether an outlet may be collected, drawn or fetched under the current flags."""
    outlet = ((config or {}).get("outlets") or {}).get(outlet_id) or {}
    # An outlet disabled in the collector configuration stays disabled whatever the flags say.
    # This includes outlets whose publisher terms forbid automated collection (CHG-MW-040).
    if outlet.get("collector_enabled", True) is not True:
        return False
    terms = outlet.get("terms_checked")
    if isinstance(terms, dict):
        decision = terms.get("owner_decision")
        if decision == "keep automated collection paused":
            return False
        # CHG-MW-042: the owner accepted the terms risk for News24 only (29 Dec 2026).
        accepted = (
            outlet_id == "news24"
            and decision == "resume collection as before and accept the risk"
        )
        if terms.get("automated_collection") == "forbidden" and not accepted:
            return False
    if outlet_id in ORIGINAL_COLLECTOR_OUTLETS:
        return True
    if outlet_id in FREE_PORTION_COLLECTOR_OUTLETS:
        return flags["free_portion_sampling_active"]
    if outlet_id in EXPANSION_COLLECTOR_OUTLETS:
        return flags["collector_expansion_active"]
    # Any other outlet configured as free-portion-only also needs free-portion sampling.
    if outlet.get("visible_scope") == "free_portion":
        return flags["free_portion_sampling_active"]
    # Fail closed: an outlet that is in none of the known lists is inactive (CHG-MW-040).
    return False


def active_collector_config(config: dict, flags: dict) -> dict:
    """Copy of the collector configuration with inactive outlets removed. The file itself is unchanged."""
    out = dict(config)
    out["outlets"] = {
        oid: cfg for oid, cfg in (config.get("outlets") or {}).items()
        if outlet_active(oid, flags, config)
    }
    if config.get("tls_watch"):
        kept = []
        for watch in config["tls_watch"]:
            oid = watch.get("outlet_id") or ""
            if oid == "sabc_news" and not flags["collector_expansion_active"]:
                continue
            # SAPS is a monitoring-only TLS check, not a collector outlet.
            if oid not in ("saps", "sabc_news") and not outlet_active(oid, flags, config):
                continue
            kept.append(watch)
        out["tls_watch"] = kept
    return out
