"""News guard: no new entries around scheduled high-impact events.

Feed it a JSON calendar (list of {"time": "2026-12-11 08:30", "title": "CPI",
"impact": "high", "symbols": ["ES", "NQ"]}); times are New York. Without
"symbols" an event blocks everything. Claude can refresh this file from the
TradingView MCP economic calendar or /trader-news (earnings 8-Ks).
"""

from __future__ import annotations

import json
import os
from typing import Any

import pandas as pd

from .sessions import to_ny


class NewsGuard:
    def __init__(
        self,
        events: list[dict[str, Any]],
        minutes_before: int = 15,
        minutes_after: int = 15,
        impacts: list[str] | None = None,
    ):
        self.before = pd.Timedelta(minutes=minutes_before)
        self.after = pd.Timedelta(minutes=minutes_after)
        impacts = {i.lower() for i in (impacts or ["high"])}
        self.events = []
        for e in events:
            if str(e.get("impact", "high")).lower() not in impacts:
                continue
            self.events.append(
                {
                    "time": to_ny(e["time"]),
                    "title": e.get("title", "event"),
                    "symbols": {s.upper() for s in e.get("symbols", [])},
                }
            )

    @classmethod
    def from_params(cls, params: dict[str, Any]) -> NewsGuard:
        cfg = params.get("news", {})
        path = cfg.get("calendar_file")
        events = []
        if path and os.path.exists(path):
            with open(path) as fh:
                events = json.load(fh)
        return cls(
            events,
            cfg.get("minutes_before", 15),
            cfg.get("minutes_after", 15),
            cfg.get("impacts"),
        )

    def blocked(self, ts, symbol: str) -> str | None:
        t = to_ny(ts)
        sym = symbol.upper().replace("=F", "")
        for e in self.events:
            if e["symbols"] and sym not in e["symbols"]:
                continue
            if e["time"] - self.before <= t <= e["time"] + self.after:
                return f"news blackout: {e['title']} at {e['time']:%H:%M}"
        return None
