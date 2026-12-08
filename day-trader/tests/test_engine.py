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



def test_clean_bars_repairs_isolated_bad_tick():
    import pandas as pd

    from daytrader.data import clean_bars

    idx = pd.date_range("2026-10-30 14:00", periods=12, freq="5min", tz="America/New_York")
    close = [100.0 + 0.5 * i for i in range(12)]
    df = pd.DataFrame(
        {
            "open": [c - 0.25 for c in close],
            "high": [c + 1.0 for c in close],
            "low": [c - 1.0 for c in close],
            "close": close,
            "volume": 1000.0,
        },
        index=idx,
    )
    df.iloc[8, df.columns.get_loc("open")] = 150.0  # bad print, close back in line
    df.iloc[8, df.columns.get_loc("high")] = 150.0
    df.iloc[10, df.columns.get_loc("close")] = 130.0  # a real move: close follows
    df.iloc[10, df.columns.get_loc("high")] = 131.0
    out = clean_bars(df)
    assert out.iloc[8]["open"] == df.iloc[7]["close"]
    assert out.iloc[8]["high"] < 110
    assert out.iloc[10]["close"] == 130.0 and out.iloc[10]["high"] == 131.0
    assert (out["high"] >= out[["open", "close"]].max(axis=1)).all()
    assert (out["low"] <= out[["open", "close"]].min(axis=1)).all()
