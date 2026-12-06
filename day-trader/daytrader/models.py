"""Core data structures shared by every module."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

import pandas as pd

LONG = "long"
SHORT = "short"


@dataclass
class Signal:
    """A complete trade idea: where to get in, where it has failed, where to take profit."""

    symbol: str
    side: str
    setup: str
    time: pd.Timestamp  # close time of the bar that produced the signal
    entry: float
    stop: float
    target: float
    order_type: str = (
        "limit"  # "limit" rests at `entry`; "market" fills at the next bar's open
    )
    expires_bars: int = 6
    score: float = 0.0
    context: dict[str, Any] = field(default_factory=dict)

    @property
    def direction(self) -> int:
        return 1 if self.side == LONG else -1

    @property
    def risk_per_unit(self) -> float:
        return abs(self.entry - self.stop)

    @property
    def reward_per_unit(self) -> float:
        return abs(self.target - self.entry)

    @property
    def rr(self) -> float:
        r = self.risk_per_unit
        return self.reward_per_unit / r if r > 0 else 0.0

    def validate(self) -> str | None:
        if self.side not in (LONG, SHORT):
            return f"bad side {self.side!r}"
        try:
            vals = [float(v) for v in (self.entry, self.stop, self.target)]
        except (TypeError, ValueError):
            return "non-numeric price"
        if not all(math.isfinite(v) for v in vals):
            return "non-finite price"
        entry, stop, target = vals
        if self.side == LONG and not (stop < entry < target):
            return "long needs stop < entry < target"
        if self.side == SHORT and not (target < entry < stop):
            return "short needs target < entry < stop"
        if self.order_type not in ("limit", "market"):
            return f"bad order type {self.order_type!r}"
        return None


def jsonable(value: Any) -> Any:
    """Convert numpy / pandas scalars and NaN into plain JSON values."""
    if isinstance(value, dict):
        return {str(k): jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(v) for v in value]
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    if hasattr(value, "item") and not isinstance(value, (str, bytes)):
        try:
            value = value.item()
        except (ValueError, AttributeError):
            pass
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)
