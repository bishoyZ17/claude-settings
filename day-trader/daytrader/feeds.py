"""Extra market-data sources: Webull OpenAPI, NinjaTrader 8 exports, and a
cross-source comparison.

Webull: the official OpenAPI (developer.webull.com). Credentials come from the
environment, never from files in this repo:

    WEBULL_APP_KEY, WEBULL_APP_SECRET   required (API application keys)
    WEBULL_ACCESS_TOKEN                 only if 2FA is on for the account
    WEBULL_HOST                         default api.webull.com
                                        (api.sandbox.webull.com for the sandbox)
    WEBULL_CONTRACTS                    optional overrides, e.g. "MNQ=MNQZ6,MES=MESZ6"

Minute bars go back up to 180 days, at most 1200 bars per request. Futures
need a dated contract (MNQZ6); the front quarterly contract is worked out for
the equity-index futures, other futures need WEBULL_CONTRACTS.

NinjaTrader 8: Tools > Historical Data > Export, "Minute" bars. Lines are
``yyyyMMdd HHmmss;open;high;low;close;volume``, stamped in UTC at the END of
each bar. Files are matched by symbol: ``MNQ 12-26.Last.txt`` or ``MNQ.txt``.

TradingView chart exports are plain CSV and load with the csv provider.
"""

from __future__ import annotations

import base64
import glob
import hashlib
import hmac
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import date, timedelta

import pandas as pd

from .instruments import get_instrument
from .sessions import NY

COLUMNS = ["open", "high", "low", "close", "volume"]
QUARTER_CODES = {3: "H", 6: "M", 9: "U", 12: "Z"}
QUARTERLY_ROOTS = {"ES", "MES", "NQ", "MNQ", "YM", "MYM", "RTY", "M2K"}


# --------------------------------------------------------------------- Webull


def webull_signature(
    path: str,
    query: dict[str, str],
    body: str,
    headers: dict[str, str],
    app_secret: str,
) -> str:
    """Request signature as specified at developer.webull.com (HMAC-SHA256).

    ``headers`` are the signing headers: x-app-key, x-signature-algorithm,
    x-signature-version, x-signature-nonce, x-timestamp and host.
    """
    params = {**query, **headers}
    str1 = "&".join(f"{k}={params[k]}" for k in sorted(params))
    str3 = f"{path}&{str1}"
    if body:
        str3 += "&" + hashlib.sha256(body.encode()).hexdigest().upper()
    encoded = urllib.parse.quote(str3, safe="")
    digest = hmac.new(
        f"{app_secret}&".encode(), encoded.encode(), hashlib.sha256
    ).digest()
    return base64.b64encode(digest).decode()


def third_friday(year: int, month: int) -> date:
    first = date(year, month, 1)
    return first + timedelta(days=(4 - first.weekday()) % 7 + 14)


def front_month(root: str, today: date) -> str:
    """Front quarterly contract code, rolling 8 days before the third Friday."""
    year, month = today.year, today.month
    while True:
        if month in QUARTER_CODES and today < third_friday(year, month) - timedelta(
            days=8
        ):
            return f"{root}{QUARTER_CODES[month]}{year % 10}"
        month += 1
        if month > 12:
            month, year = 1, year + 1


def parse_webull_bars(payload) -> dict[str, pd.DataFrame]:
    """Map Webull's bars response to one DataFrame per symbol."""
    items = payload.get("data", payload) if isinstance(payload, dict) else payload
    out: dict[str, pd.DataFrame] = {}
    for item in items or []:
        rows = item.get("result") or []
        if not rows:
            continue
        df = pd.DataFrame(rows)
        df.index = pd.to_datetime(df.pop("time"), utc=True).dt.tz_convert(NY)
        df = df[COLUMNS].astype(float)
        out[item.get("symbol", "")] = df[~df.index.duplicated()].sort_index()
    return out


class WebullProvider:
    MAX_BARS = 1200

    def __init__(self, env: dict[str, str] | None = None, timeout: int = 20):
        env = os.environ if env is None else env
        self.app_key = env.get("WEBULL_APP_KEY", "")
        self.app_secret = env.get("WEBULL_APP_SECRET", "")
        if not self.app_key or not self.app_secret:
            raise ValueError(
                "Webull needs WEBULL_APP_KEY and WEBULL_APP_SECRET in the environment "
                "(create them at developer.webull.com)"
            )
        self.token = env.get("WEBULL_ACCESS_TOKEN", "")
        self.host = env.get("WEBULL_HOST", "api.webull.com")
        self.timeout = timeout
        self.contracts = dict(
            pair.split("=", 1)
            for pair in env.get("WEBULL_CONTRACTS", "").split(",")
            if "=" in pair
        )

    def _request(self, method: str, path: str, query: dict, body: dict | None):
        query = {k: str(v) for k, v in query.items()}
        body_str = json.dumps(body, separators=(",", ":")) if body else ""
        signing = {
            "x-app-key": self.app_key,
            "x-signature-algorithm": "HMAC-SHA256",
            "x-signature-version": "1.0",
            "x-signature-nonce": uuid.uuid4().hex,
            "x-timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "host": self.host,
        }
        sig = webull_signature(path, query, body_str, signing, self.app_secret)
        headers = {k: v for k, v in signing.items() if k != "host"}
        headers.update({"x-signature": sig, "x-version": "v3"})
        if self.token:
            headers["x-access-token"] = self.token
        if body_str:
            headers["Content-Type"] = "application/json"
        url = f"https://{self.host}{path}"
        if query:
            url += "?" + urllib.parse.urlencode(query)
        req = urllib.request.Request(
            url, data=body_str.encode() or None, headers=headers, method=method
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as exc:  # Webull explains the refusal in the body
            detail = exc.read().decode(errors="replace")[:300]
            raise RuntimeError(
                f"Webull {path} returned HTTP {exc.code}: {detail}"
            ) from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(
                f"cannot reach Webull at {self.host}: {exc.reason}"
            ) from exc
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"Webull {path} returned a non-JSON reply") from exc

    def contract(self, symbol: str, today: date | None = None) -> str:
        inst = get_instrument(symbol)
        if inst.asset_class != "future":
            return inst.symbol
        if inst.symbol in self.contracts:
            return self.contracts[inst.symbol]
        if inst.symbol not in QUARTERLY_ROOTS:
            raise ValueError(
                f"set WEBULL_CONTRACTS={inst.symbol}=<contract> for {inst.symbol}"
            )
        return front_month(inst.symbol, today or pd.Timestamp.now(tz=NY).date())

    def _page(self, symbol: str, future: bool, timespan: str, end_ms: int | None):
        if future:
            query = {
                "symbols": symbol,
                "category": "US_FUTURES",
                "timespan": timespan,
                "count": self.MAX_BARS,
            }
            if end_ms:
                query["end_time"] = end_ms
            payload = self._request(
                "GET", "/market-data/futures/bars/list", query, None
            )
        else:
            body = {
                "symbols": [symbol],
                "category": "US_STOCK",
                "timespan": timespan,
                "count": self.MAX_BARS,
                "trading_sessions": "PRE,RTH,ATH",
            }
            if end_ms:
                body["end_time"] = end_ms
            payload = self._request("POST", "/market-data/stocks/bars/list", {}, body)
        return parse_webull_bars(payload).get(symbol, pd.DataFrame(columns=COLUMNS))

    def bars(self, symbol: str, interval_min: int = 5, days: int = 30) -> pd.DataFrame:
        inst = get_instrument(symbol)
        contract = self.contract(symbol)
        future = inst.asset_class == "future"
        start = pd.Timestamp.now(tz=NY) - pd.Timedelta(days=min(days, 180))
        frames, end_ms = [], None
        for _ in range(200):  # hard stop on paging
            page = self._page(contract, future, f"M{interval_min}", end_ms)
            if page.empty:
                break
            frames.append(page)
            first = page.index[0]
            if first <= start or len(page) < self.MAX_BARS:
                break
            end_ms = int(first.timestamp() * 1000) - 1
            time.sleep(1.1)  # stay under 60 requests a minute
        if not frames:
            return pd.DataFrame(columns=COLUMNS)
        df = pd.concat(frames).sort_index()
        df = df[~df.index.duplicated()]
        return df[df.index >= start]

    def daily(self, symbol: str, days: int = 120) -> pd.DataFrame:
        inst = get_instrument(symbol)
        page = self._page(
            self.contract(symbol), inst.asset_class == "future", "D", None
        )
        return page.tail(days)


# ---------------------------------------------------------------- NinjaTrader


def parse_ninjatrader(text: str) -> pd.DataFrame:
    """NinjaTrader 8 minute export (UTC, end-of-bar) -> NY start-of-bar frame."""
    rows = [line.split(";") for line in text.splitlines() if line.strip()]
    if not rows:
        return pd.DataFrame(columns=COLUMNS)
    df = pd.DataFrame(rows, columns=["ts", *COLUMNS])
    ends = pd.to_datetime(df.pop("ts"), format="%Y%m%d %H%M%S", utc=True)
    df = df.astype(float)
    step = ends.diff().dropna()
    step = step[step > pd.Timedelta(0)].min() if len(step) else pd.Timedelta(minutes=1)
    df.index = (ends - step).dt.tz_convert(NY)
    return df[~df.index.duplicated()].sort_index()


class NinjaTraderProvider:
    def __init__(self, folder: str):
        self.folder = folder

    def _path(self, symbol: str) -> str:
        sym = symbol.upper()
        for pattern in (f"{sym}.txt", f"{sym} *.Last.txt", f"{sym} *.txt"):
            hits = sorted(glob.glob(os.path.join(self.folder, pattern)))
            if hits:
                return hits[-1]
        raise FileNotFoundError(f"no NinjaTrader export for {sym} in {self.folder}")

    def bars(self, symbol: str, interval_min: int = 5, days: int = 30) -> pd.DataFrame:
        from .data import clean_bars

        path = self._path(symbol)
        try:
            with open(path) as fh:
                df = parse_ninjatrader(fh.read())
        except (OSError, ValueError) as exc:
            raise ValueError(f"cannot read NinjaTrader export {path}: {exc}") from exc
        step = df.index.to_series().diff().dropna().min() if len(df) > 1 else None
        if step is not None and step < pd.Timedelta(minutes=interval_min):
            df = (
                df.resample(f"{interval_min}min", label="left", closed="left")
                .agg(
                    {
                        "open": "first",
                        "high": "max",
                        "low": "min",
                        "close": "last",
                        "volume": "sum",
                    }
                )
                .dropna(subset=["open"])
            )
        if days and len(df):
            df = df[df.index >= df.index[-1].normalize() - pd.Timedelta(days=days)]
        return clean_bars(df)

    def daily(self, symbol: str, days: int = 120) -> pd.DataFrame:
        df = self.bars(symbol, 1, 0)
        out = df.resample("1D").agg(
            {
                "open": "first",
                "high": "max",
                "low": "min",
                "close": "last",
                "volume": "sum",
            }
        )
        return out.dropna(subset=["open"]).tail(days)


# ------------------------------------------------------------------ Databento


DATABENTO_HOST = "https://hist.databento.com/v0"


def parse_databento_csv(text: str) -> pd.DataFrame:
    """Databento ohlcv CSV -> NY frame. Handles pretty and raw prices/times."""
    import io

    if not text.strip():  # no trading in the window
        return pd.DataFrame(columns=COLUMNS)
    df = pd.read_csv(io.StringIO(text))
    if df.empty:
        return pd.DataFrame(columns=COLUMNS)
    ts = df.pop("ts_event")
    if pd.api.types.is_numeric_dtype(ts):
        idx = pd.to_datetime(ts, unit="ns", utc=True)
    else:
        idx = pd.to_datetime(ts, utc=True)
    df.index = idx.dt.tz_convert(NY)
    df = df[COLUMNS].astype(float)
    if df["close"].abs().median() > 1e8:  # raw fixed-point prices, 1e-9 units
        df[["open", "high", "low", "close"]] /= 1e9
    return df[~df.index.duplicated()].sort_index()


class DatabentoProvider:
    """CME futures from Databento (GLBX.MDP3), 1-minute bars back to 2010.

    Needs DATABENTO_API_KEY. Every download is priced first with Databento's
    metadata.get_cost, and refused above DATABENTO_MAX_COST_USD (default 5).
    Continuous contracts: ES.v.0 (rolls on volume). DATABENTO_ROLL=c uses the
    calendar roll instead.
    """

    DATASET = "GLBX.MDP3"

    def __init__(self, env: dict[str, str] | None = None, timeout: int = 120):
        env = os.environ if env is None else env
        self.key = env.get("DATABENTO_API_KEY", "")
        if not self.key:
            raise ValueError(
                "Databento needs DATABENTO_API_KEY in the environment "
                "(create one at databento.com, under API keys)"
            )
        self.max_cost = float(env.get("DATABENTO_MAX_COST_USD", "5"))
        self.roll = env.get("DATABENTO_ROLL", "v")
        self.timeout = timeout
        self.end: pd.Timestamp | None = None  # set for a fixed historical window

    def _post(self, endpoint: str, form: dict) -> bytes:
        body = urllib.parse.urlencode(form).encode()
        token = base64.b64encode(f"{self.key}:".encode()).decode()
        req = urllib.request.Request(
            f"{DATABENTO_HOST}/{endpoint}",
            data=body,
            headers={
                "Authorization": f"Basic {token}",
                "Content-Type": "application/x-www-form-urlencoded",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode(errors="replace")[:300]
            raise RuntimeError(
                f"Databento {endpoint} returned HTTP {exc.code}: {detail}"
            ) from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"cannot reach Databento: {exc.reason}") from exc

    def _query(self, symbol: str, schema: str, days: int) -> dict:
        inst = get_instrument(symbol)
        if inst.asset_class != "future":
            raise ValueError(f"Databento GLBX.MDP3 has CME futures only, not {symbol}")
        end = (self.end or pd.Timestamp.now(tz="UTC")).tz_convert("UTC").floor("min")
        # The newest minutes are not yet in the historical store; stay a day back.
        if self.end is None:
            end -= pd.Timedelta(days=1)
        start = end - pd.Timedelta(days=days)
        return {
            "dataset": self.DATASET,
            "symbols": f"{inst.symbol}.{self.roll}.0",
            "stype_in": "continuous",
            "schema": schema,
            "start": start.isoformat(),
            "end": end.isoformat(),
        }

    def cost(self, symbol: str, days: int, schema: str = "ohlcv-1m") -> float:
        q = self._query(symbol, schema, days)
        q["stype_out"] = "instrument_id"
        try:
            return float(json.loads(self._post("metadata.get_cost", q)))
        except (ValueError, TypeError) as exc:
            raise RuntimeError(
                "Databento get_cost returned an unexpected reply"
            ) from exc

    def _fetch(self, symbol: str, schema: str, days: int) -> pd.DataFrame:
        price = self.cost(symbol, days, schema)
        if price > self.max_cost:
            raise RuntimeError(
                f"Databento quotes ${price:.2f} for {days} days of {symbol} {schema}, "
                f"above DATABENTO_MAX_COST_USD={self.max_cost:g}; raise it to proceed"
            )
        q = self._query(symbol, schema, days)
        q.update(
            {
                "stype_out": "instrument_id",
                "encoding": "csv",
                "compression": "none",
                "pretty_px": "true",
                "pretty_ts": "true",
                "map_symbols": "true",
            }
        )
        return parse_databento_csv(self._post("timeseries.get_range", q).decode())

    def bars(self, symbol: str, interval_min: int = 5, days: int = 30) -> pd.DataFrame:
        from .data import clean_bars

        df = self._fetch(symbol, "ohlcv-1m", days)
        if interval_min > 1 and len(df):
            df = (
                df.resample(f"{interval_min}min", label="left", closed="left")
                .agg(
                    {
                        "open": "first",
                        "high": "max",
                        "low": "min",
                        "close": "last",
                        "volume": "sum",
                    }
                )
                .dropna(subset=["open"])
            )
        return clean_bars(df)

    def daily(self, symbol: str, days: int = 120) -> pd.DataFrame:
        return self._fetch(symbol, "ohlcv-1d", days)


# -------------------------------------------------------- Massive (ex Polygon)


def parse_massive_aggs(payload: dict) -> pd.DataFrame:
    rows = payload.get("results") or []
    if not rows:
        return pd.DataFrame(columns=COLUMNS)
    df = pd.DataFrame(rows).rename(
        columns={"o": "open", "h": "high", "l": "low", "c": "close", "v": "volume"}
    )
    df.index = pd.to_datetime(df.pop("t"), unit="ms", utc=True).dt.tz_convert(NY)
    return df[COLUMNS].astype(float).sort_index()


class MassiveProvider:
    """US stocks from Massive (formerly Polygon.io) aggregates.

    Needs MASSIVE_API_KEY (POLYGON_API_KEY also works). MASSIVE_HOST defaults to
    api.massive.com. The free tier allows 5 requests a minute; a 429 reply is
    waited out and retried.
    """

    def __init__(self, env: dict[str, str] | None = None, timeout: int = 30):
        env = os.environ if env is None else env
        self.key = env.get("MASSIVE_API_KEY") or env.get("POLYGON_API_KEY", "")
        if not self.key:
            raise ValueError(
                "Massive needs MASSIVE_API_KEY in the environment (massive.com dashboard)"
            )
        self.host = env.get("MASSIVE_HOST", "api.massive.com")
        self.timeout = timeout
        self.end: pd.Timestamp | None = None

    def _get(self, url: str) -> dict:
        # The key goes in a header, never the URL, so it stays out of logs.
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {self.key}"})
        for attempt in range(5):
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    return json.loads(resp.read().decode())
            except urllib.error.HTTPError as exc:
                if exc.code == 429 and attempt < 4:
                    time.sleep(13)  # free tier: 5 requests per minute
                    continue
                detail = exc.read().decode(errors="replace")[:300]
                raise RuntimeError(
                    f"Massive returned HTTP {exc.code}: {detail}"
                ) from exc
            except urllib.error.URLError as exc:
                raise RuntimeError(
                    f"cannot reach Massive at {self.host}: {exc.reason}"
                ) from exc
            except json.JSONDecodeError as exc:
                raise RuntimeError("Massive returned a non-JSON reply") from exc
        raise RuntimeError("Massive kept rate-limiting the request")

    def _aggs(self, symbol: str, mult: int, span: str, days: int) -> pd.DataFrame:
        inst = get_instrument(symbol)
        if inst.asset_class == "future":
            raise ValueError(
                "use --provider databento for futures; Massive here is stocks"
            )
        end = (self.end or pd.Timestamp.now(tz=NY)).tz_convert(NY)
        start = end - pd.Timedelta(days=days)
        url = (
            f"https://{self.host}/v2/aggs/ticker/{urllib.parse.quote(inst.symbol)}"
            f"/range/{mult}/{span}/{start:%Y-%m-%d}/{end:%Y-%m-%d}"
            "?adjusted=true&sort=asc&limit=50000"
        )
        frames = []
        for _ in range(100):  # hard stop on paging
            payload = self._get(url)
            frames.append(parse_massive_aggs(payload))
            url = payload.get("next_url")
            if not url:
                break
        df = pd.concat(frames) if frames else pd.DataFrame(columns=COLUMNS)
        return df[~df.index.duplicated()].sort_index()

    def bars(self, symbol: str, interval_min: int = 5, days: int = 30) -> pd.DataFrame:
        from .data import clean_bars

        return clean_bars(self._aggs(symbol, interval_min, "minute", days))

    def daily(self, symbol: str, days: int = 120) -> pd.DataFrame:
        return self._aggs(symbol, 1, "day", int(days * 1.5))


# ----------------------------------------------------------------- comparison


def compare_bars(a: pd.DataFrame, b: pd.DataFrame, tick: float) -> dict:
    """Line two sources up bar by bar and say where they disagree."""
    joined = a[["open", "high", "low", "close"]].join(
        b[["open", "high", "low", "close"]], how="inner", lsuffix="_a", rsuffix="_b"
    )
    if joined.empty:
        return {"overlap": 0, "only_a": len(a), "only_b": len(b)}
    diff = (joined["close_a"] - joined["close_b"]).abs()
    worst = pd.concat(
        [
            (joined[f"{c}_a"] - joined[f"{c}_b"]).abs()
            for c in ("open", "high", "low", "close")
        ],
        axis=1,
    ).max(axis=1)
    big = worst[worst > 20 * tick].sort_values(ascending=False)
    return {
        "overlap": len(joined),
        "only_a": len(a.index.difference(joined.index)),
        "only_b": len(b.index.difference(joined.index)),
        "median_close_diff": float(diff.median()),
        "bars_off_by_20_ticks": len(big),
        "worst": [(str(ts), float(v)) for ts, v in big.head(5).items()],
    }
