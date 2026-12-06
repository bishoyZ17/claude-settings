"""Live paper trading: poll fresh bars, feed each newly CLOSED bar to the engine.

Paper only. At the end of each session it runs the trade review and
autocorrect, validating tuning changes on the last 60 days of real bars.
"""

from __future__ import annotations

import time
from typing import Any

import pandas as pd

from . import autocorrect
from .alerts import Alerts
from .analyzer import format_review, review
from .backtest import oos_backtest_fn
from .data import DataProvider
from .engine import Engine
from .sessions import NY, hhmm, minute_of_day
from .tracker import Tracker


def run_live(
    params: dict[str, Any],
    symbols: list[str],
    provider: DataProvider,
    tracker: Tracker,
    alerts: Alerts | None = None,
    poll_seconds: int = 20,
    max_loops: int | None = None,
    halt_file: str | None = None,
) -> Engine:
    active = tracker.active_params()
    if active:
        params = active["params"]
    else:
        tracker.save_params(params, "initial parameters")
        active = tracker.active_params()
    engine = Engine(
        params,
        tracker,
        alerts=alerts or Alerts(),
        param_version=active["id"],
        halt_file=halt_file,
    )
    interval = int(params["interval_min"])
    last_seen: dict[str, pd.Timestamp] = {}
    reviewed_day = None
    loops = 0
    engine.alerts.send(
        "start",
        f"Paper trading {', '.join(symbols)} on {interval}m bars. Nothing is sent to a broker.",
    )
    while max_loops is None or loops < max_loops:
        loops += 1
        for sym in symbols:
            try:
                df = provider.bars(sym, interval, days=5)
            except (OSError, ValueError, KeyError) as exc:  # network hiccup: skip this poll, keep running
                engine.alerts.send("data", f"{sym}: {exc}")
                continue
            if df.empty:
                continue
            if sym not in last_seen:
                last_seen[sym] = df.index[-1]  # never trade history on startup
                continue
            new = df.index[df.index > last_seen[sym]]
            for ts in new:
                i = df.index.get_loc(ts)
                engine.on_bar(
                    sym, df.iloc[max(0, i - params["window_bars"] + 1) : i + 1]
                )
                last_seen[sym] = ts
        now = pd.Timestamp.now(tz=NY)
        flat = hhmm(params["timing"]["flat_by"]["stock"])
        if (
            now.weekday() < 5
            and minute_of_day(now) >= flat + 10
            and reviewed_day != now.date()
        ):
            reviewed_day = now.date()
            end_of_day(engine, tracker, provider, symbols)
        time.sleep(poll_seconds)
    return engine


def end_of_day(
    engine: Engine, tracker: Tracker, provider: DataProvider, symbols: list[str]
) -> dict[str, Any]:
    params = engine.params
    rep = review(tracker.trades("closed"), params)
    for t in rep["trades"]:
        tracker.set_labels(t["id"], t["labels"])
    tracker.save_review(
        pd.Timestamp.now(tz=NY), {k: v for k, v in rep.items() if k != "trades"}
    )
    engine.alerts.send("review", format_review(rep))
    try:
        bars = {s: provider.bars(s, params["interval_min"], 60) for s in symbols}
        fn = oos_backtest_fn(bars, params["autocorrect"]["oos_fraction"])
    except (OSError, ValueError, KeyError):
        fn = None
    result = autocorrect.run(tracker, params, fn)
    engine.alerts.send("review", autocorrect.format_changes(result))
    if result.get("version"):
        engine.set_params(result["params"], result["version"])
    return result
