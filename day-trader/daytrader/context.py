"""Everything a strategy needs to judge the bar that just closed, computed once."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from . import ict
from .indicators import atr as atr_series
from .indicators import relative_volume
from .instruments import Instrument
from .sessions import active_zones


@dataclass
class Context:
    symbol: str
    bars: pd.DataFrame  # closed bars only; the last row is the bar that just closed
    interval_min: int
    inst: Instrument
    params: dict[str, Any]
    state: dict[str, Any]  # per-symbol memory that persists across bars
    now: pd.Timestamp  # close time of the last bar
    atr: float
    rvol: float
    htf_bias: str
    levels: dict[str, float]
    zones: list[str] = field(default_factory=list)


def build_context(
    symbol: str,
    df: pd.DataFrame,
    inst: Instrument,
    params: dict[str, Any],
    state: dict[str, Any],
) -> Context:
    interval = int(params.get("interval_min", 5))
    now = df.index[-1] + pd.Timedelta(minutes=interval)
    a = atr_series(df).iloc[-1]
    or_minutes = int(params["strategies"].get("orb", {}).get("or_minutes", 15))
    return Context(
        symbol=symbol,
        bars=df,
        interval_min=interval,
        inst=inst,
        params=params,
        state=state,
        now=now,
        atr=float(a) if pd.notna(a) else float("nan"),
        rvol=relative_volume(df),
        htf_bias=ict.htf_bias(df, interval),
        levels=ict.day_levels(df, or_minutes),
        zones=active_zones(df.index[-1]),
    )
