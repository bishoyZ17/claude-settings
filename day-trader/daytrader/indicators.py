"""Indicators. Every function only looks backwards: the value at bar i uses bars <= i."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .sessions import NY


def ema(series: pd.Series, n: int) -> pd.Series:
    return series.ewm(span=n, adjust=False).mean()


def atr(df: pd.DataFrame, n: int = 14) -> pd.Series:
    high, low, close = df["high"], df["low"], df["close"]
    prev_close = close.shift(1)
    tr = pd.concat(
        [high - low, (high - prev_close).abs(), (low - prev_close).abs()], axis=1
    ).max(axis=1)
    return tr.ewm(alpha=1.0 / n, adjust=False, min_periods=min(n, len(tr))).mean()


def ny_day_and_minute(index: pd.DatetimeIndex):
    ny = index.tz_convert(NY)
    day = np.asarray(ny.year * 10000 + ny.month * 100 + ny.day)
    minute = np.asarray(ny.hour * 60 + ny.minute)
    return day, minute


def session_vwap(df: pd.DataFrame, anchor_minute: int = 570) -> pd.Series:
    """VWAP of the current NY day from the 09:30 open; NaN for earlier bars."""
    out = pd.Series(np.nan, index=df.index)
    if df.empty:
        return out
    day, minute = ny_day_and_minute(df.index)
    mask = (day == day[-1]) & (minute >= anchor_minute)
    if not mask.any():
        return out
    sub = df[mask]
    typical = (sub["high"] + sub["low"] + sub["close"]) / 3.0
    vol = sub["volume"].astype(float)
    cum_vol = vol.cumsum()
    vwap = (typical * vol).cumsum() / cum_vol.replace(0, np.nan)
    vwap = vwap.fillna(typical.expanding().mean())  # no volume data -> average price
    out.loc[sub.index] = vwap.to_numpy()
    return out


def relative_volume(
    df: pd.DataFrame, lookback_days: int = 10, min_days: int = 3
) -> float:
    """Today's volume so far vs. the average volume at the same time of day on prior days."""
    if df.empty:
        return float("nan")
    day, minute = ny_day_and_minute(df.index)
    vol = df["volume"].to_numpy(dtype=float)
    today, now_min = day[-1], minute[-1]
    today_vol = vol[day == today].sum()
    prior_days = np.unique(day[day < today])[-lookback_days:]
    prior = []
    for d in prior_days:
        m = (day == d) & (minute <= now_min)
        if m.any():
            prior.append(vol[m].sum())
    if len(prior) < min_days:
        return float("nan")
    avg = float(np.mean(prior))
    return float(today_vol / avg) if avg > 0 else float("nan")
