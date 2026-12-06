"""Inner Circle Trader (ICT) concepts, implemented from their public definitions.

Everything here is causal: a swing point at bar i is only "known" once bar
i + n has closed, so these functions never peek at future bars.

- swing_points      fractal swing highs/lows
- market_structure  break of structure (BOS) / change of character (CHoCH)
- find_fvgs         fair value gaps (3-candle imbalances)
- find_sweeps       liquidity sweeps (stop runs) of named levels
- day_levels        PDH/PDL, overnight, Asia, London, opening range
- equal_levels      equal highs / equal lows (resting liquidity)
- htf_bias          higher-timeframe trend from resampled bars
- pick_target       nearest opposing liquidity that pays at least min R
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .indicators import ny_day_and_minute


def swing_points(df: pd.DataFrame, n: int = 2) -> tuple[np.ndarray, np.ndarray]:
    high = df["high"].to_numpy(dtype=float)
    low = df["low"].to_numpy(dtype=float)
    size = len(high)
    sh = np.zeros(size, dtype=bool)
    sl = np.zeros(size, dtype=bool)
    for i in range(n, size - n):
        if high[i] > high[i - n : i].max() and high[i] >= high[i + 1 : i + n + 1].max():
            sh[i] = True
        if low[i] < low[i - n : i].min() and low[i] <= low[i + 1 : i + n + 1].min():
            sl[i] = True
    return sh, sl


@dataclass
class StructureEvent:
    idx: int
    kind: str  # "BOS" | "CHoCH"
    direction: str  # "up" | "down"
    level: float
    origin_idx: int
    origin_price: float


@dataclass
class Structure:
    trend: str  # "bull" | "bear" | "none"
    events: list[StructureEvent]


def market_structure(df: pd.DataFrame, n: int = 2) -> Structure:
    """Walk the bars; a CLOSE through the last confirmed swing is a break."""
    sh, sl = swing_points(df, n)
    high = df["high"].to_numpy(dtype=float)
    low = df["low"].to_numpy(dtype=float)
    close = df["close"].to_numpy(dtype=float)
    trend = "none"
    cur_sh: tuple[int, float] | None = None
    cur_sl: tuple[int, float] | None = None
    events: list[StructureEvent] = []
    for i in range(len(close)):
        j = i - n  # pivot at j is confirmed once bar i has closed
        if j >= 0:
            if sh[j]:
                cur_sh = (j, high[j])
            if sl[j]:
                cur_sl = (j, low[j])
        if cur_sh is not None and close[i] > cur_sh[1]:
            start = cur_sl[0] if cur_sl else 0
            o_idx = start + int(np.argmin(low[start : i + 1]))
            kind = "CHoCH" if trend == "bear" else "BOS"
            events.append(
                StructureEvent(i, kind, "up", cur_sh[1], o_idx, float(low[o_idx]))
            )
            trend, cur_sh = "bull", None
        elif cur_sl is not None and close[i] < cur_sl[1]:
            start = cur_sh[0] if cur_sh else 0
            o_idx = start + int(np.argmax(high[start : i + 1]))
            kind = "CHoCH" if trend == "bull" else "BOS"
            events.append(
                StructureEvent(i, kind, "down", cur_sl[1], o_idx, float(high[o_idx]))
            )
            trend, cur_sl = "bear", None
    return Structure(trend, events)


@dataclass
class FVG:
    idx: int  # index of the third candle (gap known when it closes)
    direction: str  # "bull" | "bear"
    bottom: float
    top: float

    @property
    def size(self) -> float:
        return self.top - self.bottom

    def level(self, frac_from_near_edge: float) -> float:
        """Entry level: 0 = near edge (first touch), 0.5 = consequent encroachment."""
        if self.direction == "bull":
            return self.top - frac_from_near_edge * self.size
        return self.bottom + frac_from_near_edge * self.size


def find_fvgs(df: pd.DataFrame, min_size: float = 0.0, start: int = 2) -> list[FVG]:
    high = df["high"].to_numpy(dtype=float)
    low = df["low"].to_numpy(dtype=float)
    out = []
    for i in range(max(2, start), len(high)):
        if low[i] > high[i - 2] and low[i] - high[i - 2] >= min_size:
            out.append(FVG(i, "bull", float(high[i - 2]), float(low[i])))
        elif high[i] < low[i - 2] and low[i - 2] - high[i] >= min_size:
            out.append(FVG(i, "bear", float(high[i]), float(low[i - 2])))
    return out


def fvg_state(df: pd.DataFrame, fvg: FVG) -> str:
    """fresh (untouched since it formed), touched, or violated (closed through it)."""
    high = df["high"].to_numpy(dtype=float)
    low = df["low"].to_numpy(dtype=float)
    close = df["close"].to_numpy(dtype=float)
    state = "fresh"
    for k in range(fvg.idx + 1, len(close)):
        if fvg.direction == "bull":
            if close[k] < fvg.bottom:
                return "violated"
            if low[k] <= fvg.top:
                state = "touched"
        else:
            if close[k] > fvg.top:
                return "violated"
            if high[k] >= fvg.bottom:
                state = "touched"
    return state


@dataclass
class Sweep:
    side: str  # "ssl" = sell-side liquidity (lows) taken -> bullish; "bsl" -> bearish
    name: str
    level: float
    sweep_idx: int  # first bar that traded through the level
    confirm_idx: int  # bar that closed back on the other side
    extreme: float  # wick extreme of the raid (where the stop goes)


def find_sweeps(
    df: pd.DataFrame,
    highs: dict[str, float],
    lows: dict[str, float],
    lookback: int = 12,
    confirm_bars: int = 2,
) -> list[Sweep]:
    high = df["high"].to_numpy(dtype=float)
    low = df["low"].to_numpy(dtype=float)
    close = df["close"].to_numpy(dtype=float)
    size = len(close)
    start = max(1, size - lookback)
    out: list[Sweep] = []
    for name, lvl in highs.items():
        if lvl is None or not np.isfinite(lvl):
            continue
        for i in range(start, size):
            if high[i] > lvl and close[max(0, i - 3) : i].max() <= lvl:
                for k in range(i, min(i + confirm_bars, size)):
                    if close[k] < lvl:
                        out.append(
                            Sweep(
                                "bsl",
                                name,
                                float(lvl),
                                i,
                                k,
                                float(high[i : k + 1].max()),
                            )
                        )
                        break
                break
    for name, lvl in lows.items():
        if lvl is None or not np.isfinite(lvl):
            continue
        for i in range(start, size):
            if low[i] < lvl and close[max(0, i - 3) : i].min() >= lvl:
                for k in range(i, min(i + confirm_bars, size)):
                    if close[k] > lvl:
                        out.append(
                            Sweep(
                                "ssl",
                                name,
                                float(lvl),
                                i,
                                k,
                                float(low[i : k + 1].min()),
                            )
                        )
                        break
                break
    return sorted(out, key=lambda s: s.confirm_idx)


def equal_levels(
    df: pd.DataFrame, tol: float, n: int = 2, max_age: int = 120
) -> tuple[list[float], list[float]]:
    """Clusters of 2+ confirmed swing highs (lows) within `tol` of each other."""
    sh, sl = swing_points(df, n)
    size = len(df)
    lo_idx = max(0, size - max_age)
    highs = df["high"].to_numpy(dtype=float)[lo_idx:][sh[lo_idx:]]
    lows = df["low"].to_numpy(dtype=float)[lo_idx:][sl[lo_idx:]]

    def clusters(values: np.ndarray, pick) -> list[float]:
        vals = sorted(values)
        found, i = [], 0
        while i < len(vals):
            j = i
            while j + 1 < len(vals) and vals[j + 1] - vals[i] <= tol:
                j += 1
            if j > i:
                found.append(pick(vals[i : j + 1]))
            i = j + 1
        return found

    return clusters(highs, max), clusters(lows, min)


def recent_swings(
    df: pd.DataFrame, n: int = 3, count: int = 3
) -> tuple[list[float], list[float]]:
    sh, sl = swing_points(df, n)
    high = df["high"].to_numpy(dtype=float)
    low = df["low"].to_numpy(dtype=float)
    return [float(v) for v in high[sh][-count:]], [float(v) for v in low[sl][-count:]]


def day_levels(df: pd.DataFrame, or_minutes: int = 15) -> dict[str, float]:
    """Key liquidity levels as of the last bar in `df` (only uses completed sessions)."""
    if df.empty:
        return {}
    day, minute = ny_day_and_minute(df.index)
    high = df["high"].to_numpy(dtype=float)
    low = df["low"].to_numpy(dtype=float)
    close = df["close"].to_numpy(dtype=float)
    today, now = day[-1], minute[-1]
    levels: dict[str, float] = {}
    prior = np.unique(day[day < today])
    rth = (minute >= 570) & (minute < 960)
    if len(prior):
        prev = prior[-1]
        m = (day == prev) & rth
        if not m.any():
            m = day == prev
        levels["pdh"], levels["pdl"] = float(high[m].max()), float(low[m].min())
        levels["pdc"] = float(close[m][-1])
        on = ((day == prev) & (minute >= 1080)) | ((day == today) & (minute < 570))
        if on.sum() >= 6:
            levels["on_high"], levels["on_low"] = (
                float(high[on].max()),
                float(low[on].min()),
            )
        asia = (day == prev) & (minute >= 1200)
        if asia.sum() >= 6:
            levels["asia_high"], levels["asia_low"] = (
                float(high[asia].max()),
                float(low[asia].min()),
            )
    london = (day == today) & (minute >= 120) & (minute < 300)
    if now >= 300 and london.sum() >= 6:
        levels["london_high"], levels["london_low"] = (
            float(high[london].max()),
            float(low[london].min()),
        )
    orm = (day == today) & (minute >= 570) & (minute < 570 + or_minutes)
    if now >= 570 + or_minutes and orm.any():
        levels["or_high"], levels["or_low"] = (
            float(high[orm].max()),
            float(low[orm].min()),
        )
    today_rth = (day == today) & rth
    if today_rth.any():
        levels["day_open"] = float(df["open"].to_numpy(dtype=float)[today_rth][0])
        levels["day_high"], levels["day_low"] = (
            float(high[today_rth].max()),
            float(low[today_rth].min()),
        )
    return levels


def htf_bias(
    df: pd.DataFrame,
    interval_min: int,
    rule: str = "60min",
    n: int = 2,
    min_bars: int = 8,
) -> str:
    """Trend of completed higher-timeframe bars (bull / bear / none)."""
    if df.empty:
        return "none"
    agg = (
        df.resample(rule, offset="30min", label="left", closed="left")
        .agg({"open": "first", "high": "max", "low": "min", "close": "last"})
        .dropna()
    )
    last_close = df.index[-1] + pd.Timedelta(minutes=interval_min)
    if len(agg) and agg.index[-1] + pd.Timedelta(rule) > last_close:
        agg = agg.iloc[:-1]
    if len(agg) < min_bars:
        return "none"
    return market_structure(agg, n=n).trend


def pick_target(
    side: str, entry: float, risk: float, candidates: dict[str, float], min_rr: float
) -> tuple[str, float] | None:
    """Nearest opposing liquidity that still pays at least `min_rr`."""
    if risk <= 0:
        return None
    if side == "long":
        options = sorted(
            (p, k) for k, p in candidates.items() if p is not None and p > entry
        )
        for price, name in options:
            if (price - entry) / risk >= min_rr:
                return name, float(price)
    else:
        options = sorted(
            ((p, k) for k, p in candidates.items() if p is not None and p < entry),
            reverse=True,
        )
        for price, name in options:
            if (entry - price) / risk >= min_rr:
                return name, float(price)
    return None
