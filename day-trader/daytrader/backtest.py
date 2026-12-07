"""Time machine: replay bars through the exact engine used for paper trading.

All symbols are merged into one clock so the account, daily loss limit and
position limits are shared, the same as live.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pandas as pd

from .analyzer import metrics
from .data import DataProvider
from .engine import Engine
from .sessions import day_key
from .tracker import Tracker


def load_bars(
    provider: DataProvider, symbols: list[str], interval_min: int, days: int
) -> dict[str, pd.DataFrame]:
    out = {}
    for s in symbols:
        df = provider.bars(s, interval_min, days)
        if len(df):
            out[s] = df
    return out


def run_backtest(
    bars: dict[str, pd.DataFrame],
    params: dict[str, Any],
    tracker: Tracker | None = None,
    start: pd.Timestamp | None = None,
    on_day_end: Callable[[Engine, int], None] | None = None,
    engine: Engine | None = None,
) -> dict[str, Any]:
    """Replay `bars`. Bars before `start` are warm-up only (no trading)."""
    tracker = tracker or Tracker(":memory:")
    engine = engine or Engine(params, tracker)
    window = int(params.get("window_bars", 600))
    positions = {s: {t: i for i, t in enumerate(df.index)} for s, df in bars.items()}
    clock = (
        sorted(set().union(*[set(df.index) for df in bars.values()])) if bars else []
    )
    last_prices: dict[str, float] = {}
    current_day = None
    for ts in clock:
        if start is not None and ts < start:
            continue
        dk = day_key(ts)
        if current_day is not None and dk != current_day:
            tracker.record_equity(ts, engine.broker.equity)
            if on_day_end:
                on_day_end(engine, current_day)
        current_day = dk
        for symbol, df in bars.items():
            i = positions[symbol].get(ts)
            if i is None:
                continue
            engine.on_bar(symbol, df.iloc[max(0, i - window + 1) : i + 1])
            last_prices[symbol] = float(df["close"].iloc[i])
    if clock:
        engine.close_all(clock[-1], last_prices)
        tracker.record_equity(clock[-1], engine.broker.equity)
        if on_day_end and current_day is not None:
            on_day_end(engine, current_day)
    trades = tracker.trades("closed")
    m = metrics(trades, params.get("autocorrect", {}).get("ci_level", 0.9))
    m["ending_equity"] = engine.broker.equity
    m["starting_equity"] = params["account"]["starting_equity"]
    return {"metrics": m, "trades": trades, "tracker": tracker, "engine": engine}


def oos_backtest_fn(
    bars: dict[str, pd.DataFrame], oos_fraction: float = 0.3
) -> Callable[[dict], dict]:
    """A function params -> metrics that only trades the last `oos_fraction` of the days."""
    days = sorted({d for df in bars.values() for d in df.index.normalize()})
    if not days:
        return lambda p: {"trades": 0}
    start = days[int(len(days) * (1 - oos_fraction))]

    def fn(params: dict) -> dict:
        return run_backtest(bars, params, Tracker(":memory:"), start=start)["metrics"]

    return fn
