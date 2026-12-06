import pandas as pd
import pytest
from helpers import bars

from daytrader.broker import Order, PaperBroker
from daytrader.budget import Sizing, size_position
from daytrader.config import load_params
from daytrader.instruments import get_instrument
from daytrader.models import Signal
from daytrader.risk import AccountState, RiskManager

AAPL = get_instrument("AAPL")
ES = get_instrument("ES")


def order(**kw):
    base = {
        "symbol": "AAPL",
        "side": "long",
        "qty": 10,
        "entry_type": "limit",
        "entry": 100.0,
        "stop": 99.0,
        "target": 102.0,
        "expires_bars": 3,
        "max_chase": 0.3,
        "inst": AAPL,
        "created": pd.Timestamp("2026-03-02 10:00", tz="America/New_York"),
    }
    base.update(kw)
    return Order(**base)


def run(broker, rows):
    df = bars(rows, start="2026-03-02 10:00")
    events = []
    for ts, row in df.iterrows():
        events += broker.on_bar("AAPL", ts, row)
    return events


def test_limit_fill_then_stop_same_bar_is_a_loss():
    b = PaperBroker(10000, stock_slippage=0.0)
    b.submit(order())
    ev = run(
        b, [(100.5, 102.5, 98.5, 101.0)]
    )  # touches entry, stop AND target in one bar
    close = next(e for e in ev if e["type"] == "close")
    assert close["reason"] == "stop" and close["pnl"] == pytest.approx(-10.0)


def test_both_hit_assumes_stop_first():
    b = PaperBroker(10000, stock_slippage=0.0)
    b.submit(order())
    ev = run(b, [(100.5, 100.8, 99.9, 100.4), (100.4, 102.5, 98.9, 100.0)])
    assert next(e for e in ev if e["type"] == "close")["reason"] == "stop"


def test_target_after_fill_and_r_multiple():
    b = PaperBroker(10000, stock_slippage=0.0)
    b.submit(order())
    ev = run(b, [(100.5, 100.8, 99.9, 100.4), (100.4, 102.1, 100.2, 102.0)])
    close = next(e for e in ev if e["type"] == "close")
    assert close["reason"] == "target" and close["r"] == pytest.approx(2.0)
    assert b.cash == pytest.approx(10020.0)


def test_gap_through_stop_fills_at_open():
    b = PaperBroker(10000, stock_slippage=0.0)
    b.submit(order())
    ev = run(b, [(100.5, 100.8, 99.9, 100.4), (98.0, 98.5, 97.5, 98.2)])
    close = next(e for e in ev if e["type"] == "close")
    assert close["price"] == 98.0 and close["r"] == pytest.approx(-2.0)


def test_limit_cancelled_if_target_trades_first_and_expiry():
    b = PaperBroker(10000)
    b.submit(order())
    ev = run(b, [(100.5, 102.2, 100.1, 102.0)])
    assert ev[0]["type"] == "cancel" and "target" in ev[0]["reason"]
    b.submit(order())
    ev = run(b, [(100.5, 101.0, 100.2, 100.6)] * 3)
    assert ev[-1]["type"] == "cancel" and ev[-1]["reason"] == "expired"


def test_market_order_not_chased():
    b = PaperBroker(10000)
    b.submit(order(entry_type="market", max_chase=0.3))
    ev = run(b, [(100.5, 100.9, 100.4, 100.8)])
    assert ev[0]["type"] == "cancel" and "chased" in ev[0]["reason"]


def test_stop_only_tightens():
    b = PaperBroker(10000)
    b.submit(order())
    run(b, [(100.5, 100.8, 99.9, 100.4)])
    assert not b.modify_stop("AAPL", 98.0)
    assert b.modify_stop("AAPL", 99.5) and b.positions["AAPL"].stop == 99.5


def sig(entry=100.0, stop=99.0, target=102.0, side="long", symbol="AAPL"):
    s = Signal(
        symbol,
        side,
        "test",
        pd.Timestamp("2026-03-02 10:30", tz="America/New_York"),
        entry,
        stop,
        target,
    )
    s.context = {"atr": 1.0}
    return s


def test_sizing_stock_and_future_and_refusal():
    p = load_params()
    s = size_position(sig(), AAPL, p, 25000, 25000, 0.01)
    assert (
        isinstance(s, Sizing) and s.qty == 62
    )  # 125 / (1.01) = 123 -> capped by 25% position = 62
    assert s.limiter == "position cap"
    f = size_position(sig(5000, 4996, 5010, symbol="ES"), ES, p, 25000, 25000, 0.25)
    assert isinstance(f, str) and "refused" in f  # 1 ES contract risks > $125
    m = size_position(
        sig(5000, 4996, 5010, symbol="MES"),
        get_instrument("MES"),
        p,
        25000,
        25000,
        0.25,
    )
    assert isinstance(m, Sizing) and m.qty == 3 and m.limiter == "max contracts"


def test_risk_gate_blocks_and_passes():
    p = load_params()
    rm = RiskManager(p)
    now = pd.Timestamp("2026-03-02 10:30", tz="America/New_York")
    ok_acct = AccountState(equity=25000, peak_equity=25000)
    assert rm.check(sig(), AAPL, ok_acct, now, 100).ok
    v = rm.check(sig(target=101.0), AAPL, ok_acct, now, 100)
    assert not v.ok and any("reward:risk" in r for r in v.reasons)
    v = rm.check(
        sig(),
        AAPL,
        AccountState(equity=25000, peak_equity=25000, day_pnl=-300),
        now,
        100,
    )
    assert not v.ok and any("daily loss" in r for r in v.reasons)
    v = rm.check(sig(), AAPL, AccountState(equity=22000, peak_equity=25000), now, 50)
    assert not v.ok and any("drawdown" in r for r in v.reasons)
    v = rm.check(sig(98, 99, 96, side="short"), AAPL, ok_acct, now, 50)
    assert not v.ok and any("short" in r for r in v.reasons)
    late = pd.Timestamp("2026-03-02 15:45", tz="America/New_York")
    assert not rm.check(sig(), AAPL, ok_acct, late, 50).ok
    v = rm.check(
        sig(),
        AAPL,
        AccountState(equity=25000, peak_equity=25000, consecutive_losses=3),
        now,
        50,
    )
    assert not v.ok


def test_invalid_plans_are_blocked():
    p = load_params()
    acct = AccountState(equity=25000, peak_equity=25000)
    now = pd.Timestamp("2026-03-02 10:30", tz="America/New_York")
    for bad in (sig(stop=100.0), sig(target=float("nan")), sig(stop=101.0)):
        assert not RiskManager(p).check(bad, AAPL, acct, now, 10).ok
    assert isinstance(size_position(sig(stop=100.0), AAPL, p, 25000, 25000, 0.0), str)


def test_broker_ignores_symbols_with_no_orders():
    b = PaperBroker(10000)
    assert run(b, [(100, 101, 99, 100)]) == []
    assert b.equity == 10000
