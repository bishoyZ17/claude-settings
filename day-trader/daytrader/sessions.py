"""New York session clock: kill zones, regular hours, and futures trading hours.

All windows are New York local time, [start, end). Windows may wrap midnight.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence

import pandas as pd

NY = "America/New_York"

# ICT-style kill zones and silver-bullet hours (configurable via params).
KILL_ZONES: dict[str, tuple[str, str]] = {
    "asia": ("20:00", "00:00"),
    "london": ("02:00", "05:00"),
    "silver_bullet_london": ("03:00", "04:00"),
    "ny_am": ("08:30", "11:00"),
    "silver_bullet_am": ("10:00", "11:00"),
    "ny_lunch": ("12:00", "13:00"),
    "silver_bullet_pm": ("14:00", "15:00"),
    "ny_pm": ("13:30", "16:00"),
}


def hhmm(value: str) -> int:
    hours, minutes = value.split(":")
    return int(hours) * 60 + int(minutes)


def to_ny(ts) -> pd.Timestamp:
    ts = pd.Timestamp(ts)
    return ts.tz_localize(NY) if ts.tzinfo is None else ts.tz_convert(NY)


def minute_of_day(ts) -> int:
    t = to_ny(ts)
    return t.hour * 60 + t.minute


def in_window(ts, start: str, end: str) -> bool:
    m, s, e = minute_of_day(ts), hhmm(start), hhmm(end)
    if s < e:
        return s <= m < e
    return m >= s or m < e  # wraps midnight


def in_any_window(ts, windows: Iterable[Sequence[str]]) -> bool:
    return any(in_window(ts, w[0], w[1]) for w in windows)


def active_zones(ts, zones: dict[str, tuple[str, str]] = KILL_ZONES) -> list[str]:
    return [name for name, (s, e) in zones.items() if in_window(ts, s, e)]


def is_rth(ts) -> bool:
    t = to_ny(ts)
    return t.weekday() < 5 and hhmm("09:30") <= minute_of_day(t) < hhmm("16:00")


def futures_open(ts) -> bool:
    """CME Globex equity-index hours: Sun 18:00 to Fri 17:00 NY, daily halt 17:00-18:00."""
    t = to_ny(ts)
    wd, m = t.weekday(), minute_of_day(t)
    if wd == 5:  # Saturday
        return False
    if wd == 6:  # Sunday
        return m >= hhmm("18:00")
    if wd == 4 and m >= hhmm("17:00"):  # Friday after the close
        return False
    return not (hhmm("17:00") <= m < hhmm("18:00"))


def market_open(ts, asset_class: str) -> bool:
    return futures_open(ts) if asset_class == "future" else is_rth(ts)


def day_key(ts) -> int:
    t = to_ny(ts)
    return t.year * 10000 + t.month * 100 + t.day
