"""Integration tests: the engine must not see the future."""

import pandas as pd

from daytrader.backtest import load_bars, run_backtest
from daytrader.config import load_params
from daytrader.data import SyntheticProvider
from daytrader.tracker import Tracker


def _key(t):
    return (
        t["symbol"],
        t["setup"],
        t["side"],
        t["entry_time"],
        round(t["entry_price"], 4),
        t["exit_time"],
        round(t["exit_price"], 4),
    )


def test_no_lookahead_truncated_history_gives_identical_trades():
    params = load_params()
    full = load_bars(SyntheticProvider(seed=11), ["AAPL", "MSFT"], 5, 16)
    cut = full["AAPL"].index[0].normalize() + pd.Timedelta(days=12)
    short = {s: df[df.index < cut] for s, df in full.items()}
    a = run_backtest(full, params, Tracker())["trades"]
    b = run_backtest(short, params, Tracker())["trades"]
    done_before_cut = [
        _key(t) for t in a if pd.Timestamp(t["exit_time"]) < cut - pd.Timedelta(hours=1)
    ]
    done_b = [
        _key(t) for t in b if pd.Timestamp(t["exit_time"]) < cut - pd.Timedelta(hours=1)
    ]
    assert done_before_cut == done_b
    assert len(done_b) > 0


def test_daily_limits_hold_in_backtest():
    params = load_params()
    res = run_backtest(
        load_bars(SyntheticProvider(seed=5), ["AAPL", "MSFT", "NVDA"], 5, 12),
        params,
        Tracker(),
    )
    by_day = {}
    for t in res["trades"]:
        d = pd.Timestamp(t["entry_time"]).tz_convert("America/New_York").date()
        by_day.setdefault(d, []).append(t)
    for trades in by_day.values():
        assert len(trades) <= params["risk"]["max_trades_per_day"]
        assert sum(t["pnl_usd"] for t in trades) >= -(
            params["risk"]["daily_loss_limit_usd"] + 50
        )
    for t in res["trades"]:
        assert t["risk_usd"] <= params["risk"]["max_loss_per_trade_usd"] + 1e-6
        assert pd.Timestamp(t["exit_time"]).tz_convert("America/New_York").hour < 16


def test_empty_data_backtest_is_a_no_op():
    res = run_backtest({}, load_params(), Tracker())
    assert res["metrics"]["trades"] == 0
    assert res["metrics"]["ending_equity"] == load_params()["account"]["starting_equity"]
