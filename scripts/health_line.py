"""Site-wide data-refresh health line (CHG-MW-022)."""
from __future__ import annotations

from datetime import date, datetime
from html import escape as e
from zoneinfo import ZoneInfo

SAST = ZoneInfo("Africa/Johannesburg")
CADENCE = "weekly"
EXPECTED_TEXT = "Bias data is updated weekly, normally on Monday mornings (SAST)."
TRUST_CADENCE = "six-monthly"
TRUST_EXPECTED_TEXT = "TrustWatch ratings are re-checked every 6 months."
STALE_NOTE = "This is past the expected refresh."
SCRIPT_SRC = "assets/health-line.js"  # rewritten per page depth in build_site
LABEL = "Data date:"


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


def date_only_iso(when: datetime) -> str:
    """Machine date for a date-only source: YYYY-MM-DD, no invented clock time."""
    return when.astimezone(SAST).date().isoformat()


def format_sast(when: datetime) -> str:
    local = when.astimezone(SAST)
    return f"{local.day} {local.strftime('%B %Y')}, {local.strftime('%H:%M')} SAST"


def format_data_date(when: datetime) -> str:
    """Visible date for a date-only source: '20 November 2026', no clock time."""
    local = when.astimezone(SAST)
    return f"{local.day} {local.strftime('%B %Y')}"


def markup(when: datetime, *, script_src: str, cadence: str = CADENCE,
           expected: str = EXPECTED_TEXT) -> str:
    iso = iso_sast(when)
    machine = date_only_iso(when)
    display = format_data_date(when)
    return (
        f'<p class="health-line" id="data-health" role="status" data-refreshed="{e(iso)}"'
        f' data-cadence="{e(cadence)}" data-grace-hours="0">'
        f'<span class="health-line-label">{e(LABEL)}</span> '
        f'<time datetime="{e(machine)}">{e(display)}</time>.'
        f" {e(expected)}"
        f' <span class="health-line-stale-note">{e(STALE_NOTE)}</span></p>'
    )


def script_tag(src: str) -> str:
    return f'<script src="{e(src)}" defer></script>'
