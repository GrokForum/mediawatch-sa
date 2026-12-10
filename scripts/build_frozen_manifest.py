#!/usr/bin/env python3
"""Write tests/frozen_manifest.json, the committed baseline for the cheap CI tamper checks (CHG-MW-030b).

The manifest pins:
  * the neutral_random_v2 registered rule (seed, window, k, algorithm_id, description hash);
  * for every finding in data/*findings*.json: sha256 of the quote and of the actor, plus
    fact_label, direction and driver (quote edits and label flips fail CI);
  * fetched_at on every public post, and fetched_at_sast on every v2 fetch-status row.

It holds no URLs, titles or quote text. Rerun it only as part of a change whose RFC explains
why a pinned value moved; the diff of this file is then the review surface.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "tests" / "frozen_manifest.json"
RULE_KEYS = ("algorithm_id", "seed", "window_start", "window_end", "k_per_outlet_week", "timezone")


def sha(s: str) -> str:
    return hashlib.sha256((s or "").encode("utf-8")).hexdigest()


def build() -> dict:
    rule = json.loads((ROOT / "data/sampling/neutral_random_v2.json").read_text(encoding="utf-8"))
    out: dict = {
        "v2_rule": {k: rule[k] for k in RULE_KEYS},
        "v2_rule_description_sha256": sha(rule["description"]),
        "findings": {},
        "public_posts_fetched_at": {},
        "v2_fetch_status_fetched_at": {},
    }
    for fn in sorted((ROOT / "data").glob("*findings*.json")):
        doc = json.loads(fn.read_text(encoding="utf-8"))
        rel = fn.relative_to(ROOT).as_posix()
        fs = {
            f["id"]: {
                "quote_sha256": sha(f.get("quote", "")),
                "actor_sha256": sha(f.get("actor", "")),
                "fact_label": f.get("fact_label"),
                "direction": f.get("direction"),
                "driver": f.get("driver"),
            }
            for f in doc.get("findings", [])
        }
        if fs:
            out["findings"][rel] = fs
        posts = {p["id"]: p.get("fetched_at") for p in doc.get("public_posts", []) if p.get("fetched_at")}
        if posts:
            out["public_posts_fetched_at"][rel] = posts
    with (ROOT / "data/sampling/neutral_random_v2_fetch_status.csv").open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            key = f'{r["outlet_id"]}|{r["iso_week"]}|{r["draw_index"]}|{r["replacement_depth"]}'
            out["v2_fetch_status_fetched_at"][key] = r["fetched_at_sast"]
    return out


def main(argv: list[str]) -> int:
    text = json.dumps(build(), indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    if "--check" in argv:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("OK" if ok else "DIFFERS")
        return 0 if ok else 1
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
