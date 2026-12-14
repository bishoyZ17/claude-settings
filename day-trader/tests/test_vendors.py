import io
import urllib.error

import pytest

from daytrader.feeds import DatabentoProvider, MassiveProvider, parse_databento_csv

# Fake credentials: these tests never reach the network.
FAKE_DATABENTO_KEY = "db-test"
FAKE_MASSIVE_KEY = "mk"
COST_CAP_USD = "1"
DB_ENV = {"DATABENTO_API_KEY": FAKE_DATABENTO_KEY, "DATABENTO_MAX_COST_USD": COST_CAP_USD}
HEADER = "ts_event,rtype,publisher_id,instrument_id,open,high,low,close,volume"


def test_parse_databento_csv_pretty_and_raw():
    pretty = (
        f"{HEADER},symbol\n"
        "2026-10-30T19:00:00.000000000Z,33,1,42,6900.25,6901.0,6899.5,6900.75,120,ESZ6\n"
    )
    df = parse_databento_csv(pretty)
    assert str(df.index[0]) == "2026-10-30 15:00:00-04:00"
    assert df.iloc[0]["close"] == 6900.75
    raw = (
        f"{HEADER}\n"
        "1793386800000000000,33,1,42,6900250000000,6901000000000,"
        "6899500000000,6900750000000,120\n"
    )
    df = parse_databento_csv(raw)
    assert str(df.index[0]) == "2026-10-30 15:00:00-04:00"
    assert df.iloc[0]["close"] == 6900.75


def test_databento_refuses_downloads_above_the_cost_cap(monkeypatch):
    db = DatabentoProvider(env=DB_ENV)
    calls = []

    def fake_post(endpoint, form):
        calls.append((endpoint, form))
        return b"3.75"

    monkeypatch.setattr(db, "_post", fake_post)
    with pytest.raises(RuntimeError, match=r"\$3\.75.*DATABENTO_MAX_COST_USD"):
        db.bars("MES", days=90)
    assert [e for e, _ in calls] == ["metadata.get_cost"]  # nothing was downloaded
    form = calls[0][1]
    assert form["dataset"] == "GLBX.MDP3"
    assert form["symbols"] == "MES.v.0"
    assert form["stype_in"] == "continuous"
    assert form["schema"] == "ohlcv-1m"


def test_databento_downloads_csv_and_builds_5m_bars(monkeypatch):
    db = DatabentoProvider(env={**DB_ENV, "DATABENTO_MAX_COST_USD": "5"})
    rows = "".join(
        f"2026-10-30T19:0{i}:00Z,33,1,42,{100 + i},{101 + i},{99 + i},{100.5 + i},10\n"
        for i in range(10)
    )
    sent = {}

    def fake_post(endpoint, form):
        sent[endpoint] = form
        if endpoint == "metadata.get_cost":
            return b"0.12"
        return f"{HEADER}\n{rows}".encode()

    monkeypatch.setattr(db, "_post", fake_post)
    bars = db.bars("MNQ", interval_min=5, days=1)
    assert len(bars) == 2
    assert bars.iloc[0]["open"] == 100 and bars.iloc[0]["close"] == 104.5
    assert bars.iloc[0]["volume"] == 50
    assert sent["timeseries.get_range"]["encoding"] == "csv"
    assert sent["timeseries.get_range"]["pretty_px"] == "true"


def test_databento_rejects_stocks_and_missing_key():
    with pytest.raises(ValueError, match="DATABENTO_API_KEY"):
        DatabentoProvider(env={})
    with pytest.raises(ValueError, match="futures only"):
        DatabentoProvider(env=DB_ENV)._query("AAPL", "ohlcv-1m", 5)


def test_databento_http_error_names_the_endpoint(monkeypatch):
    def refuse(req, timeout):
        raise urllib.error.HTTPError(
            req.full_url, 401, "Unauthorized", {}, io.BytesIO(b'{"detail":"bad key"}')
        )

    monkeypatch.setattr("daytrader.feeds.urllib.request.urlopen", refuse)
    with pytest.raises(
        RuntimeError, match="metadata.get_cost returned HTTP 401.*bad key"
    ):
        DatabentoProvider(env=DB_ENV).cost("MES", 5)


def test_massive_parses_and_follows_next_url(monkeypatch):
    m = MassiveProvider(env={"MASSIVE_API_KEY": "mk"})
    first = {
        "results": [{"t": 1793386800000, "o": 1, "h": 2, "l": 0.5, "c": 1.5, "v": 10}],
        "next_url": "https://api.massive.com/v2/aggs/next?cursor=abc",
    }
    nxt = {
        "results": [{"t": 1793387100000, "o": 1.5, "h": 2, "l": 1, "c": 1.8, "v": 7}]
    }
    seen = []

    def fake_get(url):
        seen.append(url)
        return nxt if "cursor=" in url else first

    monkeypatch.setattr(m, "_get", fake_get)
    df = m.bars("AAPL", interval_min=5, days=2)
    assert len(df) == 2
    assert str(df.index[0]) == "2026-10-30 15:00:00-04:00"
    assert "/v2/aggs/ticker/AAPL/range/5/minute/" in seen[0]
    assert len(seen) == 2


def test_massive_retries_after_rate_limit(monkeypatch):
    m = MassiveProvider(env={"POLYGON_API_KEY": "pk"})
    replies = [
        urllib.error.HTTPError("u", 429, "Too Many", {}, io.BytesIO(b"slow down")),
        io.BytesIO(b'{"results": []}'),
    ]

    class Reply:
        def __init__(self, body):
            self.body = body

        def __enter__(self):
            return self.body

        def __exit__(self, *exc):
            return False

    def fake_urlopen(req, timeout):
        assert req.get_header("Authorization") == "Bearer pk"
        assert "pk" not in req.full_url  # the key never goes in the URL
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return Reply(reply)

    monkeypatch.setattr("daytrader.feeds.urllib.request.urlopen", fake_urlopen)
    monkeypatch.setattr("daytrader.feeds.time.sleep", lambda s: None)
    assert m._get("https://api.massive.com/v2/aggs/x") == {"results": []}
    assert not replies


def test_massive_points_futures_to_databento():
    with pytest.raises(ValueError, match="databento"):
        MassiveProvider(env={"MASSIVE_API_KEY": "mk"})._aggs("MES", 5, "minute", 2)


def test_databento_empty_reply_means_no_bars():
    assert parse_databento_csv("").empty
    assert parse_databento_csv(HEADER + "\n").empty


def test_databento_allows_a_quote_exactly_at_the_cap(monkeypatch):
    db = DatabentoProvider(env=DB_ENV)
    sent = []

    def fake_post(endpoint, form):
        sent.append(endpoint)
        return COST_CAP_USD.encode() if endpoint == "metadata.get_cost" else b""

    monkeypatch.setattr(db, "_post", fake_post)
    assert db.bars("MES", days=1).empty
    assert sent == ["metadata.get_cost", "timeseries.get_range"]


def test_massive_empty_results_mean_no_bars(monkeypatch):
    m = MassiveProvider(env={"MASSIVE_API_KEY": FAKE_MASSIVE_KEY})
    monkeypatch.setattr(m, "_get", lambda url: {"resultsCount": 0})
    assert m.bars("AAPL", days=1).empty
