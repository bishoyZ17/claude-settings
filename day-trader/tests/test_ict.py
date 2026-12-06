import numpy as np
import pandas as pd
from helpers import bars

from daytrader import ict
from daytrader.data import SyntheticProvider


def test_swing_points_are_causal():
    df = SyntheticProvider(seed=3).bars("AAPL", 5, 5)
    n = 2
    sh_full, sl_full = ict.swing_points(df, n)
    for k in range(50, len(df), 37):
        sh_k, sl_k = ict.swing_points(df.iloc[: k + 1], n)
        upto = k - n + 1  # pivots at indices <= k-n are fully determined by bars <= k
        assert np.array_equal(sh_k[:upto], sh_full[:upto])
        assert np.array_equal(sl_k[:upto], sl_full[:upto])


def test_bullish_fvg_detected_with_correct_zone():
    df = bars(
        [(10, 10.5, 9.8, 10.2), (10.2, 12.0, 10.1, 11.9), (11.9, 12.4, 11.0, 12.3)]
    )
    gaps = ict.find_fvgs(df)
    assert len(gaps) == 1
    g = gaps[0]
    assert g.direction == "bull" and g.bottom == 10.5 and g.top == 11.0 and g.idx == 2
    assert g.level(0.5) == 10.75 and g.level(0.0) == 11.0


def test_fvg_state_touched_and_violated():
    base = [(10, 10.5, 9.8, 10.2), (10.2, 12.0, 10.1, 11.9), (11.9, 12.4, 11.0, 12.3)]
    g = ict.find_fvgs(bars(base))[0]
    assert ict.fvg_state(bars(base + [(12.3, 12.5, 11.5, 12.4)]), g) == "fresh"
    assert ict.fvg_state(bars(base + [(12.3, 12.5, 10.9, 12.0)]), g) == "touched"
    assert ict.fvg_state(bars(base + [(12.3, 12.4, 10.0, 10.2)]), g) == "violated"


def test_sell_side_sweep_requires_close_back_above():
    rows = [(101, 101.5, 100.5, 101)] * 6 + [
        (101, 101.2, 99.2, 100.6)
    ]  # wick below 100, close back above
    sw = ict.find_sweeps(bars(rows), {}, {"pdl": 100.0}, lookback=5)
    assert len(sw) == 1 and sw[0].side == "ssl" and sw[0].extreme == 99.2
    rows_break = [(101, 101.5, 100.5, 101)] * 6 + [
        (101, 101.2, 99.2, 99.4),
        (99.4, 99.6, 98.8, 99.0),
    ]
    assert ict.find_sweeps(bars(rows_break), {}, {"pdl": 100.0}, lookback=5) == []


def test_market_structure_bos_up():
    rows = []
    for p in [10, 11, 12, 11, 10, 9, 10, 11, 12, 13, 14]:
        rows.append((p, p + 0.4, p - 0.4, p))
    st = ict.market_structure(bars(rows), n=2)
    assert st.events and st.events[-1].direction == "up"
    assert st.trend == "bull"
    assert st.events[-1].origin_price == 8.6  # lowest low of the leg


def test_pick_target_nearest_that_pays():
    cands = {"a": 101.0, "b": 103.0, "c": 110.0}
    assert ict.pick_target("long", 100.0, 1.0, cands, 2.0) == ("b", 103.0)
    assert ict.pick_target("short", 100.0, 1.0, {"x": 99.5, "y": 97.0}, 2.0) == (
        "y",
        97.0,
    )
    assert ict.pick_target("long", 100.0, 5.0, cands, 2.0) == ("c", 110.0)
    assert ict.pick_target("long", 100.0, 10.0, cands, 2.0) is None


def test_day_levels_previous_day_and_opening_range():
    df = SyntheticProvider(seed=1).bars("AAPL", 5, 3)
    last_day = df.index[-1].normalize()
    today = df[df.index >= last_day]
    upto = df[
        df.index < last_day + pd.Timedelta(hours=10)
    ]  # after the 15-min OR is complete
    lv = ict.day_levels(upto)
    prev = df[
        (df.index < last_day)
        & (df.index >= df[df.index < last_day].index[-1].normalize())
    ]
    assert lv["pdh"] == prev["high"].max() and lv["pdl"] == prev["low"].min()
    assert lv["or_high"] == today.iloc[:3]["high"].max()


def test_detectors_handle_empty_and_tiny_input():
    empty = bars([])
    sh, sl = ict.swing_points(empty)
    assert len(sh) == 0 and len(sl) == 0
    assert ict.find_fvgs(empty) == []
    assert ict.find_sweeps(empty, {"pdh": 1.0}, {"pdl": None}) == []
    assert ict.market_structure(empty).trend == "none"
    assert ict.day_levels(empty) == {}
    assert ict.htf_bias(empty, 5) == "none"
    assert ict.pick_target("long", 100.0, 0.0, {"a": 105.0}, 2.0) is None
    one = bars([(1, 1.2, 0.9, 1.1)])
    assert ict.find_fvgs(one) == [] and ict.market_structure(one).events == []
