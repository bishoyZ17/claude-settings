"""Congress trades (the "Pelosi tracker") as a WATCHLIST bias, never an entry signal.

STOCK Act filings can arrive up to 45 days after the trade, so they say
nothing about today's price action. Here they only nudge the scanner's
ranking. Feed it the rows /trader-pelosi extracts, as JSON or CSV with at least
ticker, side (buy/sell) and disclosure_date (or trade_date).
"""

from __future__ import annotations

import csv
import json

import pandas as pd


def load_rows(path: str) -> list[dict]:
    if path.endswith(".json"):
        with open(path) as fh:
            data = json.load(fh)
        return data.get("rows", data) if isinstance(data, dict) else data
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def bias(
    rows: list[dict], today=None, half_life_days: float = 20.0
) -> dict[str, float]:
    """+ for net buying, - for net selling, decaying with the age of the disclosure."""
    today = pd.Timestamp(today or pd.Timestamp.now()).normalize().tz_localize(None)
    out: dict[str, float] = {}
    for r in rows:
        ticker = (r.get("ticker") or "").upper().strip()
        side = (r.get("side") or r.get("type") or "").lower()
        when = r.get("disclosure_date") or r.get("trade_date")
        if not ticker or not when or not side:
            continue
        age = max(0.0, (today - pd.Timestamp(when).tz_localize(None).normalize()).days)
        weight = 0.5 ** (age / half_life_days)
        sign = (
            1.0
            if side.startswith(("buy", "purchase", "p"))
            else -1.0
            if side.startswith(("sell", "sale", "s"))
            else 0.0
        )
        out[ticker] = out.get(ticker, 0.0) + sign * weight
    return out
