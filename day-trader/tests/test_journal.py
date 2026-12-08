import json

import pandas as pd

from daytrader import autocorrect
from daytrader.analyzer import classify_trade, review
from daytrader.config import get_path, load_params
from daytrader.data import parse_yahoo_chart
from daytrader.tracker import Tracker

P = load_params()


def trade(**kw):
    t = {
        "symbol": "ES",
        "asset_class": "future",
        "side": "long",
        "setup": "ict_ote",
        "pnl_r": -1.0,
        "pnl_usd": -100.0,
        "planned_rr": 2.5,
        "exit_reason": "stop",
        "mfe_r": 0.5,
        "entry_time": "2026-03-02T10:00:00-05:00",
        "exit_time": "2026-03-02T10:30:00-05:00",
        "post_exit_target_hit": 0,
        "context": {
            "htf_bias": "bull",
            "htf_aligned": True,
            "zones": ["ny_am"],
            "zone": "ny_am",
            "rvol": 1.2,
            "entry_minute": 600,
        },
    }
    t.update(kw)
    return t


def test_labels():
    assert classify_trade(trade(pnl_r=1.5), P) == []
    assert classify_trade(trade(), P) == ["VALID_LOSS"]
    assert "STOP_TOO_TIGHT" in classify_trade(trade(post_exit_target_hit=1), P)
    assert "NO_BREAKEVEN" in classify_trade(trade(mfe_r=1.3), P)
    assert "BAD_ENTRY" in classify_trade(trade(mfe_r=0.1), P)
    ctx = dict(trade()["context"], htf_bias="bear")
    assert classify_trade(trade(context=ctx), P)[0] == "COUNTER_TREND"
    assert classify_trade(trade(planned_rr=1.2), P)[0] == "RULE_VIOLATION"
    assert "REVENGE_TRADE" in classify_trade(
        trade(), P, prev_loss_time="2026-03-02T09:55:00-05:00"
    )


def test_tracker_roundtrip_and_versions(tmp_path):
    db = Tracker(str(tmp_path / "t.db"))
    tid = db.open_trade(
        symbol="AAPL",
        side="long",
        setup="orb",
        entry_time=pd.Timestamp("2026-03-02 10:00", tz="UTC"),
        entry_price=100.0,
        initial_stop=99.0,
        context={"rvol": float("nan"), "zones": ["ny_am"]},
    )
    db.close_trade(
        tid,
        exit_time=pd.Timestamp("2026-03-02 11:00", tz="UTC"),
        exit_price=102.0,
        pnl_r=2.0,
        pnl_usd=20.0,
        exit_reason="target",
    )
    rows = db.trades()
    assert rows[0]["pnl_r"] == 2.0 and rows[0]["context"]["rvol"] is None
    v1 = db.save_params({"a": 1}, "first")
    v2 = db.save_params({"a": 2}, "second", parent=v1)
    assert db.active_params()["id"] == v2
    assert db.rollback() == v1 and db.active_params()["params"] == {"a": 1}
    out = tmp_path / "t.csv"
    assert db.export_csv(str(out)) == 1


def many(n, **kw):
    return [
        trade(
            entry_time=f"2026-03-{2 + i // 6:02d}T{10 + i % 6:02d}:00:00-05:00",
            exit_time=f"2026-03-{2 + i // 6:02d}T{10 + i % 6:02d}:20:00-05:00",
            **kw,
        )
        for i in range(n)
    ]


def test_autocorrect_needs_evidence():
    assert autocorrect.propose(many(5), P) == []  # five losses prove nothing


def test_autocorrect_disables_losing_setup_and_never_raises_risk():
    trades = many(34, pnl_r=-1.0) + many(6, pnl_r=1.0)
    changes = autocorrect.propose(trades, P)
    paths = {c.path: c for c in changes}
    assert (
        "strategies.ict_ote.enabled" in paths
        and paths["strategies.ict_ote.enabled"].kind == "protective"
    )
    for c in changes:
        if c.path == "risk.risk_per_trade_pct":
            assert c.new < c.old


def test_autocorrect_stop_buffer_is_tuning_and_needs_validation():
    trades = many(20, post_exit_target_hit=1, pnl_r=-1.0) + many(
        20, pnl_r=1.5, exit_reason="target"
    )
    changes = autocorrect.propose(trades, P)
    c = next(c for c in changes if c.path.endswith("stop_buffer_atr"))
    assert c.kind == "tuning" and c.new > c.old
    db = Tracker()
    for t in trades:
        db.open_trade(**{k: v for k, v in t.items() if k != "labels"}, status="closed")
    db.save_params(P, "init")
    res = autocorrect.run(db, P, backtest_fn=None)  # no data to validate -> not applied
    st = {c["path"]: c["status"] for c in res["changes"]}
    assert st["strategies.ict_ote.stop_buffer_atr"] == "inconclusive"
    better = autocorrect.run(
        db,
        P,
        backtest_fn=lambda p: {
            "trades": 40,
            "avg_r": 0.3
            if get_path(p, "strategies.ict_ote.stop_buffer_atr") > 0.1
            else 0.1,
            "max_drawdown_r": 4,
        },
    )
    assert {c["path"]: c["status"] for c in better["changes"]}[
        "strategies.ict_ote.stop_buffer_atr"
    ] == "applied"
    assert get_path(better["params"], "strategies.ict_ote.stop_buffer_atr") > 0.1
    assert db.active_params()["id"] == better["version"]


def test_review_report_shapes():
    rep = review(many(12) + many(8, pnl_r=2.0, exit_reason="target"), P)
    assert rep["overall"]["trades"] == 20 and rep["losers"] == 12
    assert "ict_ote" in rep["by_setup"]


def test_parse_yahoo_chart():
    payload = {
        "chart": {
            "result": [
                {
                    "timestamp": [1772461800, 1772462100, 1772462400],
                    "indicators": {
                        "quote": [
                            {
                                "open": [1, 2, None],
                                "high": [1.5, 2.5, None],
                                "low": [0.5, 1.5, None],
                                "close": [1.2, 2.2, None],
                                "volume": [10, None, None],
                            }
                        ]
                    },
                }
            ],
            "error": None,
        }
    }
    df = parse_yahoo_chart(json.loads(json.dumps(payload)))
    assert len(df) == 2 and df["volume"].iloc[1] == 0.0
    assert str(df.index.tz) == "America/New_York"


def test_tracker_creates_missing_db_directory(tmp_path):
    from daytrader.tracker import Tracker

    db = tmp_path / "nested" / "state" / "bt.db"
    Tracker(str(db))
    assert db.exists()
