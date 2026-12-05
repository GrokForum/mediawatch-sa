"""Site-wide data-refresh health line (CHG-MW-022)."""
from __future__ import annotations

from datetime import date, datetime
from html import escape as e
from zoneinfo import ZoneInfo

SAST = ZoneInfo("Africa/Johannesburg")
CADENCE = "unset"
EXPECTED_TEXT = "Pilot data; no published refresh cadence yet."
STALE_NOTE = "This is past the expected refresh."
SCRIPT_SRC = "assets/health-line.js"  # rewritten per page depth in build_site


class HealthLineError(ValueError):
    pass


def from_data_date(data_date: str) -> datetime:
    if not isinstance(data_date, str) or not data_date.strip():
        raise HealthLineError("missing data date")
    try:
        day = date.fromisoformat(data_date.strip()[:10])
    except ValueError as exc:
        raise HealthLineError(f"data date is not YYYY-MM-DD: {data_date!r}") from exc
    return datetime(day.year, day.month, day.day, 0, 0, tzinfo=SAST)


def iso_sast(when: datetime) -> str:
    return when.astimezone(SAST).isoformat(timespec="seconds")


def format_sast(when: datetime) -> str:
    local = when.astimezone(SAST)
    return f"{local.day} {local.strftime('%B %Y')}, {local.strftime('%H:%M')} SAST"


def markup(when: datetime, *, script_src: str, cadence: str = CADENCE,
           expected: str = EXPECTED_TEXT) -> str:
    iso = iso_sast(when)
    display = format_sast(when)
    return (
        f'<p class="health-line" id="data-health" role="status" data-refreshed="{e(iso)}"'
        f' data-cadence="{e(cadence)}" data-grace-hours="0">'
        f'<span class="health-line-label">Data last refreshed</span> '
        f'<time datetime="{e(iso)}">{e(display)}</time>.'
        f" {e(expected)}"
        f' <span class="health-line-stale-note">{e(STALE_NOTE)}</span></p>'
    )


def script_tag(src: str) -> str:
    return f'<script src="{e(src)}" defer></script>'
