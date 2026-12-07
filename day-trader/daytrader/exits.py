"""Exit management while a trade is open: breakeven, ATR trail, time stop.

Decisions use the bar that just CLOSED and take effect from the next bar, so
the stop never moves with knowledge of the bar it is applied to.
"""

from __future__ import annotations

import math

from .broker import Position


def next_stop(pos: Position, atr: float, exits: dict) -> float | None:
    d, rpu = pos.direction, pos.risk_per_unit
    if rpu <= 0:
        return None
    best_r = (pos.best_price - pos.entry_price) * d / rpu
    candidates = []
    be_at = exits.get("be_at_r")
    if be_at is not None and best_r >= be_at:
        candidates.append(pos.entry_price + d * exits.get("be_offset_r", 0.0) * rpu)
    trail_after = exits.get("trail_after_r")
    if trail_after is not None and best_r >= trail_after and math.isfinite(atr) and atr > 0:
        candidates.append(pos.best_price - d * exits.get("trail_atr_mult", 1.5) * atr)
    if not candidates:
        return None
    best = max(candidates) if d == 1 else min(candidates)
    if (best - pos.stop) * d <= 0:
        return None
    # never put the stop on the wrong side of the last price
    if (pos.last_price - best) * d <= 0:
        return None
    return pos.inst.round_price(best)


def time_stop_due(pos: Position, exits: dict) -> bool:
    limit = exits.get("max_bars_in_trade")
    return bool(limit) and pos.bars_held >= int(limit)
