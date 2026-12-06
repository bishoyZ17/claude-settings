import pandas as pd

NY = "America/New_York"


def bars(rows, start="2026-03-02 09:30", minutes=5):
    """rows: list of (open, high, low, close[, volume]) -> NY-indexed DataFrame."""
    idx = pd.date_range(
        pd.Timestamp(start, tz=NY), periods=len(rows), freq=f"{minutes}min"
    )
    data = [r if len(r) == 5 else (*r, 1000.0) for r in rows]
    return pd.DataFrame(
        data, columns=["open", "high", "low", "close", "volume"], index=idx
    )
