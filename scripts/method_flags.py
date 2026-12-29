"""CHG-MW-039 switches. False keeps the behaviour on main; a missing file or missing flag
is also false (fail-safe). Non-boolean values are rejected."""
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


def load_flags(data_dir) -> dict:
    flags = {name: False for name in FLAGS}
    path = Path(data_dir) / "method_flags.json"
    if not path.is_file():
        return flags
    doc = json.loads(path.read_text(encoding="utf-8"))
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
    return flags


def outlet_active(outlet_id: str, flags: dict, config: dict | None = None) -> bool:
    """Whether an outlet may be collected, drawn or fetched under the current flags."""
    if outlet_id in ORIGINAL_COLLECTOR_OUTLETS:
        return True
    if outlet_id in FREE_PORTION_COLLECTOR_OUTLETS:
        return flags["free_portion_sampling_active"]
    if outlet_id in EXPANSION_COLLECTOR_OUTLETS:
        return flags["collector_expansion_active"]
    # Any other outlet configured as free-portion-only also needs free-portion sampling.
    outlet = ((config or {}).get("outlets") or {}).get(outlet_id) or {}
    if outlet.get("visible_scope") == "free_portion":
        return flags["free_portion_sampling_active"]
    return True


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
            if not outlet_active(oid, flags, config):
                continue
            kept.append(watch)
        out["tls_watch"] = kept
    return out
