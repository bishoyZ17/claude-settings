import pandas as pd

from daytrader.data import CsvProvider
from daytrader.feeds import (
    NinjaTraderProvider,
    WebullProvider,
    compare_bars,
    front_month,
    parse_ninjatrader,
    parse_webull_bars,
    webull_signature,
)

ENV = {"WEBULL_APP_KEY": "k", "WEBULL_APP_SECRET": "s"}


def test_webull_signature_matches_documented_example():
    # Worked example from developer.webull.com/apis/docs/authentication/signature.
    # The key and secret are Webull's published sample values, not credentials.
    headers = {
        "x-app-key": "776da210ab4a452795d74e726ebd74b6",
        "x-timestamp": "2022-01-04T03:55:31Z",
        "x-signature-version": "1.0",
        "x-signature-algorithm": "HMAC-SHA256",
        "x-signature-nonce": "48ef5afed43d4d91ae514aaeafbc29ba",
        "host": "api.webull.com",
    }
    query = {"a1": "webull", "a2": "123", "a3": "xxx", "q1": "yyy"}
    body = '{"k1":123,"k2":"this is the api request body","k3":true,"k4":{"foo":[1,2]}}'
    sig = webull_signature(
        "/trade/place_order", query, body, headers, "0f50a2e853334a9aae1a783bee120c1f"
    )
    assert sig == "WmKFpDtQMSUhCYjmgA66EX5dQo+pS4qOwu3Kl0tb6KU="


def test_front_month_rolls_eight_days_before_expiry():
    from datetime import date

    assert front_month("MNQ", date(2026, 12, 8)) == "MNQZ6"  # Z6 expires Dec 18
    assert front_month("MNQ", date(2026, 12, 10)) == "MNQH7"
    assert front_month("MES", date(2026, 1, 5)) == "MESH6"


def test_parse_webull_bars():
    payload = [
        {
            "symbol": "MNQZ6",
            "result": [
                {
                    "time": "2026-10-30T19:05:00.000+0000",
                    "open": "2",
                    "high": "3",
                    "low": "1",
                    "close": "2.5",
                    "volume": "10",
                },
                {
                    "time": "2026-10-30T19:00:00.000+0000",
                    "open": "1",
                    "high": "2",
                    "low": "1",
                    "close": "2",
                    "volume": "5",
                },
            ],
        }
    ]
    df = parse_webull_bars(payload)["MNQZ6"]
    assert list(df["close"]) == [2.0, 2.5]
    assert str(df.index[0]) == "2026-10-30 15:00:00-04:00"


def test_webull_pages_back_until_the_window_is_covered(monkeypatch):
    wb = WebullProvider(env=ENV)
    wb.MAX_BARS = 3
    now = pd.Timestamp.now(tz="America/New_York").floor("5min")
    calls = []

    def fake_page(symbol, future, timespan, end_ms):
        calls.append((symbol, future, timespan, end_ms))
        end = now if end_ms is None else pd.Timestamp(end_ms, unit="ms", tz="UTC")
        idx = pd.date_range(end=end.floor("5min"), periods=3, freq="5min")
        if end_ms is not None:
            idx = idx - pd.Timedelta(minutes=5)
        return pd.DataFrame(
            1.0,
            index=idx.tz_convert("America/New_York"),
            columns=["open", "high", "low", "close", "volume"],
        )

    monkeypatch.setattr(wb, "_page", fake_page)
    monkeypatch.setattr("daytrader.feeds.time.sleep", lambda s: None)
    df = wb.bars("MNQ", interval_min=5, days=1)
    assert calls[0][1] is True and calls[0][2] == "M5"
    assert calls[0][0].startswith("MNQ") and len(calls[0][0]) == 5
    assert len(calls) > 1
    assert df.index.is_monotonic_increasing and not df.index.duplicated().any()


def test_webull_needs_credentials():
    import pytest

    with pytest.raises(ValueError, match="WEBULL_APP_KEY"):
        WebullProvider(env={})


def test_ninjatrader_export_is_utc_end_of_bar(tmp_path):
    text = (
        "20261030 190500;28300;28310;28290;28305;100\n"
        "20261030 191000;28305;28320;28300;28315;120"
    )
    df = parse_ninjatrader(text)
    assert (
        str(df.index[0]) == "2026-10-30 15:00:00-04:00"
    )  # 19:05 UTC end -> 15:00 NY start
    (tmp_path / "MNQ 12-26.Last.txt").write_text(text)
    bars = NinjaTraderProvider(str(tmp_path)).bars("MNQ", interval_min=5, days=0)
    assert len(bars) == 2 and bars.iloc[1]["close"] == 28315


def test_csv_reads_tradingview_unix_seconds(tmp_path):
    (tmp_path / "MNQ.csv").write_text(
        "time,open,high,low,close,Volume\n1793386800,1,2,0.5,1.5,10\n"
    )
    df = CsvProvider(str(tmp_path)).bars("MNQ", days=0)
    assert str(df.index[0]) == "2026-10-30 15:00:00-04:00"


def test_compare_flags_a_bad_tick():
    idx = pd.date_range(
        "2026-10-30 14:50", periods=3, freq="5min", tz="America/New_York"
    )
    good = pd.DataFrame(
        {
            "open": [10.0, 10, 10],
            "high": 11.0,
            "low": 9.0,
            "close": 10.0,
            "volume": 1.0,
        },
        index=idx,
    )
    bad = good.copy()
    bad.iloc[1, 0] = 300.0
    r = compare_bars(good, bad, tick=0.25)
    assert r["overlap"] == 3 and r["bars_off_by_20_ticks"] == 1


def test_webull_http_error_names_the_endpoint(monkeypatch):
    import io
    import urllib.error

    import pytest

    def refuse(req, timeout):
        raise urllib.error.HTTPError(
            req.full_url,
            403,
            "Forbidden",
            {},
            io.BytesIO(b'{"error_code":"UNAUTHORIZED"}'),
        )

    monkeypatch.setattr("daytrader.feeds.urllib.request.urlopen", refuse)
    with pytest.raises(RuntimeError, match="HTTP 403.*UNAUTHORIZED"):
        WebullProvider(env=ENV)._request(
            "GET", "/market-data/futures/bars/list", {}, None
        )


def test_ninjatrader_bad_file_names_the_file(tmp_path):
    import pytest

    (tmp_path / "MNQ.txt").write_text("not;a;valid;export\n")
    with pytest.raises(ValueError, match="MNQ.txt"):
        NinjaTraderProvider(str(tmp_path)).bars("MNQ")
