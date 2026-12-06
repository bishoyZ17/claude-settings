"""Chart scanner: rank a watchlist by how "in play" each symbol is.

Writes watchlist.json in the same shape as /trader-scanner (`hits[].symbol`)
so /trader-entry and /trader-news can read it too. A scan is a list of charts
that match a rule, not a list of things to buy.
"""

from __future__ import annotations

import json
import math
import os

from .data import DataProvider
from .indicators import atr


def scan(
    provider: DataProvider,
    symbols: list[str],
    congress_bias: dict[str, float] | None = None,
    min_price: float = 5.0,
) -> list[dict]:
    hits = []
    for sym in symbols:
        try:
            d = provider.daily(sym, 120)
        except (OSError, ValueError, KeyError) as exc:  # one bad ticker must not stop the scan
            hits.append({"symbol": sym, "error": str(exc)})
            continue
        if len(d) < 25:
            continue
        close = d["close"]
        last, prev = float(close.iloc[-1]), float(close.iloc[-2])
        if last < min_price:
            continue
        a = float(atr(d).iloc[-1])
        vol20 = float(d["volume"].iloc[-21:-1].mean())
        rvol = float(d["volume"].iloc[-1]) / vol20 if vol20 > 0 else math.nan
        gap = (float(d["open"].iloc[-1]) - prev) / prev * 100
        sma20, sma50 = (
            float(close.iloc[-20:].mean()),
            float(close.iloc[-50:].mean()) if len(d) >= 50 else math.nan,
        )
        tags = []
        if last >= float(d["high"].iloc[-21:-1].max()):
            tags.append("20d_breakout")
        if last > sma20 > sma50:
            tags.append("uptrend")
        if last < sma20 < sma50:
            tags.append("downtrend")
        if abs(gap) >= 2:
            tags.append("gap")
        if math.isfinite(rvol) and rvol >= 1.5:
            tags.append("high_rvol")
        score = (
            (a / last * 100)
            + (min(rvol, 5) if math.isfinite(rvol) else 0)
            + abs(gap) / 2
            + len(tags) * 0.5
        )
        bias = (congress_bias or {}).get(sym.upper(), 0.0)
        if bias:
            tags.append("congress_buying" if bias > 0 else "congress_selling")
            score += min(abs(bias), 1.0)
        hits.append(
            {
                "symbol": sym,
                "last": last,
                "atr_pct": a / last * 100,
                "rvol": rvol,
                "gap_pct": gap,
                "tags": tags,
                "score": round(score, 3),
            }
        )
    return sorted((h for h in hits if "error" not in h), key=lambda h: -h["score"]) + [
        h for h in hits if "error" in h
    ]


def write_watchlist(hits: list[dict], path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as fh:
        json.dump({"hits": hits}, fh, indent=2, default=str)
