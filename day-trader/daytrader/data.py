"""Market data providers.

- YahooProvider     free, unofficial, delayed Yahoo chart JSON (what the /trader-* skills use).
                    5m bars go back ~60 days, 1m bars ~7 days. Futures: ES=F, NQ=F, ...
- CsvProvider       a folder of <SYMBOL>.csv (timestamp,open,high,low,close,volume), e.g.
                    exported from TradingView, your broker, or a data vendor.
- SyntheticProvider seeded random-walk bars for tests and demos. It has NO edge
                    on purpose; a strategy that profits on it is leaking the future.

All return a DataFrame indexed by tz-aware bar START times, columns
open/high/low/close/volume, oldest first.
"""

from __future__ import annotations

import json
import os
import urllib.request
import zlib

import numpy as np
import pandas as pd

from .instruments import get_instrument
from .sessions import NY

COLUMNS = ["open", "high", "low", "close", "volume"]


def clean_bars(df: pd.DataFrame, k: float = 15.0) -> pd.DataFrame:
    """Repair isolated bad ticks that free feeds (Yahoo) sometimes print.

    A bar whose open sits more than ``k`` typical bar ranges from the previous
    close, while its close is back in line, gets that open replaced by the
    previous close. A high or low more than ``k`` typical ranges beyond the
    bar's body is cut back to the body: the true wick is unknown, and a phantom
    one would fill limit orders and run stops that never traded. Real moves,
    where the close follows the open, are left alone.
    """
    if len(df) < 3:
        return df
    df = df.copy()
    rng = (df["high"] - df["low"]).abs()
    typical = rng.rolling(50, min_periods=5).median().shift()
    typical = typical.fillna(rng.median()).clip(lower=1e-9)
    limit = k * typical
    prev_close = df["close"].shift()
    bad_open = ((df["open"] - prev_close).abs() > limit) & (
        (df["close"] - prev_close).abs() <= limit
    )
    df.loc[bad_open, "open"] = prev_close[bad_open]
    body_hi = df[["open", "close"]].max(axis=1)
    body_lo = df[["open", "close"]].min(axis=1)
    hi_bad = df["high"] > body_hi + limit
    lo_bad = df["low"] < body_lo - limit
    df.loc[hi_bad, "high"] = body_hi[hi_bad]
    df.loc[lo_bad, "low"] = body_lo[lo_bad]
    df["high"] = df[["high", "open", "close"]].max(axis=1)
    df["low"] = df[["low", "open", "close"]].min(axis=1)
    return df


class DataProvider:
    def bars(
        self, symbol: str, interval_min: int = 5, days: int = 30
    ) -> pd.DataFrame:  # pragma: no cover
        raise NotImplementedError

    def daily(self, symbol: str, days: int = 120) -> pd.DataFrame:  # pragma: no cover
        raise NotImplementedError


def parse_yahoo_chart(payload: dict) -> pd.DataFrame:
    result = (payload.get("chart") or {}).get("result") or []
    if not result:
        err = (payload.get("chart") or {}).get("error")
        raise ValueError(f"Yahoo returned no data: {err}")
    r = result[0]
    ts = r.get("timestamp") or []
    q = r["indicators"]["quote"][0]
    df = pd.DataFrame(
        {c: q.get(c) for c in COLUMNS},
        index=pd.to_datetime(ts, unit="s", utc=True).tz_convert(NY),
    )
    df = df.dropna(subset=["open", "high", "low", "close"]).astype(float)
    df["volume"] = df["volume"].fillna(0.0)
    return df[~df.index.duplicated(keep="last")].sort_index()


class YahooProvider(DataProvider):
    URL = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range={range}&interval={interval}&includePrePost={pre}"

    def __init__(self, timeout: int = 15):
        self.timeout = timeout

    def _get(self, symbol: str, rng: str, interval: str, pre: bool) -> pd.DataFrame:
        url = self.URL.format(
            symbol=symbol, range=rng, interval=interval, pre=str(pre).lower()
        )
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return parse_yahoo_chart(json.loads(resp.read().decode()))

    def bars(
        self,
        symbol: str,
        interval_min: int = 5,
        days: int = 30,
        drop_incomplete: bool = True,
    ) -> pd.DataFrame:
        inst = get_instrument(symbol)
        max_days = 7 if interval_min == 1 else 60
        df = self._get(
            inst.data_symbol,
            f"{min(days, max_days)}d",
            f"{interval_min}m",
            inst.asset_class == "future",
        )
        if drop_incomplete and len(df):
            now = pd.Timestamp.now(tz=NY)
            if df.index[-1] + pd.Timedelta(minutes=interval_min) > now:
                df = df.iloc[:-1]  # the bar is still forming
        return clean_bars(df)

    def daily(self, symbol: str, days: int = 120) -> pd.DataFrame:
        inst = get_instrument(symbol)
        rng = "6mo" if days <= 130 else "1y"
        return self._get(inst.data_symbol, rng, "1d", False)


class CsvProvider(DataProvider):
    def __init__(self, folder: str):
        self.folder = folder

    def _load(self, symbol: str) -> pd.DataFrame:
        path = os.path.join(self.folder, f"{symbol.upper()}.csv")
        df = pd.read_csv(path)
        tcol = next(
            c
            for c in df.columns
            if c.lower() in ("timestamp", "time", "datetime", "date")
        )
        raw = df[tcol]
        if pd.api.types.is_numeric_dtype(raw):  # TradingView: unix seconds
            unit = "ms" if raw.abs().max() > 1e11 else "s"
            idx = pd.to_datetime(raw, unit=unit, utc=True)
        else:
            idx = pd.to_datetime(raw, utc=True)
        df = (
            df.rename(columns=str.lower)
            .set_index(idx)
            .drop(columns=[tcol.lower()], errors="ignore")
        )
        df.index = df.index.tz_convert(NY)
        if "volume" not in df:
            df["volume"] = 0.0
        return df[COLUMNS].astype(float).sort_index()

    def bars(self, symbol: str, interval_min: int = 5, days: int = 30) -> pd.DataFrame:
        df = self._load(symbol)
        if days and len(df):
            df = df[df.index >= df.index[-1].normalize() - pd.Timedelta(days=days)]
        return clean_bars(df)

    def daily(self, symbol: str, days: int = 120) -> pd.DataFrame:
        df = self._load(symbol)
        daily = (
            df.resample("1D")
            .agg(
                {
                    "open": "first",
                    "high": "max",
                    "low": "min",
                    "close": "last",
                    "volume": "sum",
                }
            )
            .dropna()
        )
        return daily.iloc[-days:]


class SyntheticProvider(DataProvider):
    """Random-walk OHLCV with a U-shaped intraday volatility profile. No edge by design."""

    def __init__(
        self,
        seed: int = 7,
        start: str = "2026-01-05",
        base_prices: dict[str, float] | None = None,
    ):
        self.seed = seed
        self.start = pd.Timestamp(start, tz=NY)
        self.base = base_prices or {}
        self._cache: dict = {}

    def bars(self, symbol: str, interval_min: int = 5, days: int = 30) -> pd.DataFrame:
        key = (symbol, interval_min, days)
        if key in self._cache:
            return self._cache[key]
        inst = get_instrument(symbol)
        rng = np.random.default_rng(zlib.crc32(f"{self.seed}:{symbol}".encode()))
        price = self.base.get(symbol, 5000.0 if inst.asset_class == "future" else 150.0)
        rows, idx = [], []
        day = self.start
        made = 0
        while made < days:
            if day.weekday() < 5:
                if inst.asset_class == "future":
                    sess_start, n = (
                        day - pd.Timedelta(hours=6),
                        23 * 60 // interval_min,
                    )  # 18:00 prior day
                else:
                    sess_start, n = (
                        day + pd.Timedelta(hours=9, minutes=30),
                        390 // interval_min,
                    )
                day_vol = 0.012 * np.exp(rng.normal(0, 0.35))
                drift = rng.normal(0, 0.002)
                for i in range(n):
                    t = sess_start + pd.Timedelta(minutes=i * interval_min)
                    mod = t.hour * 60 + t.minute
                    shape = (
                        1.6
                        if 570 <= mod < 630
                        else (1.3 if mod >= 900 else (0.5 if mod < 480 else 1.0))
                    )
                    sigma = day_vol / np.sqrt(390 / interval_min) * shape
                    ret = drift / n + sigma * rng.standard_t(4) / np.sqrt(2)
                    o = price
                    c = o * (1 + ret)
                    wick = abs(rng.normal(0, sigma * 0.6)) * o
                    h = max(o, c) + wick * rng.random()
                    lo = min(o, c) - wick * rng.random()
                    vol = float(rng.gamma(2.0, 5000.0) * shape)
                    rows.append((o, h, lo, c, vol))
                    idx.append(t)
                    price = c
                made += 1
            day += pd.Timedelta(days=1)
        df = pd.DataFrame(rows, columns=COLUMNS, index=pd.DatetimeIndex(idx))
        tick = inst.tick_size
        for col in ("open", "high", "low", "close"):
            df[col] = (df[col] / tick).round() * tick
        df["high"] = df[["open", "high", "close"]].max(axis=1)
        df["low"] = df[["open", "low", "close"]].min(axis=1)
        self._cache[key] = df
        return df

    def daily(self, symbol: str, days: int = 120) -> pd.DataFrame:
        df = self.bars(symbol, 5, days)
        return (
            df.resample("1D")
            .agg(
                {
                    "open": "first",
                    "high": "max",
                    "low": "min",
                    "close": "last",
                    "volume": "sum",
                }
            )
            .dropna()
        )


def make_provider(
    name: str, data_dir: str | None = None, seed: int = 7
) -> DataProvider:
    if name == "yahoo":
        return YahooProvider()
    if name in ("csv", "tradingview"):
        if not data_dir:
            raise ValueError(f"--data DIR is required for the {name} provider")
        return CsvProvider(data_dir)
    if name == "ninjatrader":
        if not data_dir:
            raise ValueError("--data DIR (NinjaTrader export folder) is required")
        from .feeds import NinjaTraderProvider

        return NinjaTraderProvider(data_dir)
    if name == "webull":
        from .feeds import WebullProvider

        return WebullProvider()
    if name == "databento":
        from .feeds import DatabentoProvider

        return DatabentoProvider()
    if name == "massive":
        from .feeds import MassiveProvider

        return MassiveProvider()
    if name == "synthetic":
        return SyntheticProvider(seed=seed)
    raise ValueError(f"unknown provider {name!r}")
