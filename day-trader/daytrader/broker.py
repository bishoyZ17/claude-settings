"""Paper broker: simulated bracket orders filled against bars.

Fill rules are deliberately CONSERVATIVE because a bar does not tell you the
order in which its high and low printed:
- market entry fills at the next bar's open plus slippage; cancelled if that
  open is worse than the plan by more than `max_chase` (no chasing)
- limit entry fills at min(limit, open) for longs (max for shorts)
- if a bar touches both stop and target, the STOP is assumed to hit first
- on the bar a limit order fills, only the stop is checked (the target is
  not credited, since we cannot know it printed after the fill)
- stops fill at the stop minus slippage, or at the open if it gapped through
- a resting limit is cancelled if the target trades before the entry fills

There is no live broker here on purpose. Real orders go through /trader-broker,
which asks for your yes on every order.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from .instruments import Instrument
from .models import LONG


@dataclass
class Order:
    symbol: str
    side: str
    qty: int
    entry_type: str  # "limit" | "market"
    entry: float
    stop: float
    target: float
    expires_bars: int
    max_chase: float
    inst: Instrument
    created: pd.Timestamp
    meta: dict[str, Any] = field(default_factory=dict)
    bars_waiting: int = 0

    @property
    def direction(self) -> int:
        return 1 if self.side == LONG else -1


@dataclass
class Position:
    symbol: str
    side: str
    qty: int
    entry_price: float
    stop: float
    initial_stop: float
    target: float
    entry_time: pd.Timestamp
    inst: Instrument
    planned_entry: float
    meta: dict[str, Any] = field(default_factory=dict)
    bars_held: int = 0
    best_price: float = 0.0
    worst_price: float = 0.0
    last_price: float = 0.0
    commissions: float = 0.0

    @property
    def direction(self) -> int:
        return 1 if self.side == LONG else -1

    @property
    def risk_per_unit(self) -> float:
        rpu = abs(self.entry_price - self.initial_stop)
        return rpu if rpu > 0 else abs(self.planned_entry - self.initial_stop)

    def unrealized(self) -> float:
        return (
            (self.last_price - self.entry_price)
            * self.direction
            * self.qty
            * self.inst.point_value
        )

    def open_risk(self) -> float:
        return (
            max(0.0, (self.entry_price - self.stop) * self.direction)
            * self.qty
            * self.inst.point_value
        )


class PaperBroker:
    def __init__(
        self,
        starting_equity: float,
        stock_slippage: float = 0.01,
        future_slippage_ticks: int = 1,
    ):
        self.cash = float(starting_equity)
        self.stock_slippage = stock_slippage
        self.future_slippage_ticks = future_slippage_ticks
        self.pending: dict[str, Order] = {}
        self.positions: dict[str, Position] = {}

    # --- account -----------------------------------------------------------
    def slip(self, inst: Instrument) -> float:
        return (
            self.stock_slippage
            if inst.asset_class == "stock"
            else inst.tick_size * self.future_slippage_ticks
        )

    @property
    def equity(self) -> float:
        return self.cash + sum(p.unrealized() for p in self.positions.values())

    def open_notional(self) -> float:
        return sum(
            p.last_price * p.qty * p.inst.point_value
            for p in self.positions.values()
            if p.inst.asset_class == "stock"
        )

    def busy(self, symbol: str) -> bool:
        return symbol in self.pending or symbol in self.positions

    # --- orders ------------------------------------------------------------
    def submit(self, order: Order) -> None:
        if self.busy(order.symbol):
            raise ValueError(f"{order.symbol} already has an order or position")
        self.pending[order.symbol] = order

    def modify_stop(self, symbol: str, new_stop: float) -> bool:
        """Only ever tightens a stop; never loosens it."""
        pos = self.positions.get(symbol)
        if pos is None:
            return False
        if (new_stop - pos.stop) * pos.direction > 0:
            pos.stop = new_stop
            return True
        return False

    def cancel(self, symbol: str, ts: pd.Timestamp, reason: str) -> list[dict]:
        order = self.pending.pop(symbol, None)
        return (
            [
                {
                    "type": "cancel",
                    "symbol": symbol,
                    "ts": ts,
                    "reason": reason,
                    "order": order,
                }
            ]
            if order
            else []
        )

    def force_close(
        self, symbol: str, ts: pd.Timestamp, price: float, reason: str
    ) -> list[dict]:
        events = self.cancel(symbol, ts, reason)
        pos = self.positions.get(symbol)
        if pos is not None:
            events.append(
                self._close(
                    pos, ts, price - pos.direction * self.slip(pos.inst), reason
                )
            )
        return events

    # --- bar processing ----------------------------------------------------
    def on_bar(self, symbol: str, ts: pd.Timestamp, bar: pd.Series) -> list[dict]:
        o, h, lo, c = (
            float(bar["open"]),
            float(bar["high"]),
            float(bar["low"]),
            float(bar["close"]),
        )
        events: list[dict] = []
        order = self.pending.get(symbol)
        filled_now = limit_fill = False
        if order is not None and symbol not in self.positions:
            d, fill = order.direction, None
            if order.entry_type == "market":
                if (o - order.entry) * d > order.max_chase:
                    return self.cancel(symbol, ts, "chased: open too far past the plan")
                fill = o + d * self.slip(order.inst)
            elif (d == 1 and lo <= order.entry) or (d == -1 and h >= order.entry):
                fill = min(o, order.entry) if d == 1 else max(o, order.entry)
            if fill is None:
                if (d == 1 and h >= order.target) or (d == -1 and lo <= order.target):
                    return self.cancel(symbol, ts, "target traded before entry filled")
                order.bars_waiting += 1
                if order.bars_waiting >= order.expires_bars:
                    events += self.cancel(symbol, ts, "expired")
                return events
            del self.pending[symbol]
            pos = Position(
                symbol,
                order.side,
                order.qty,
                fill,
                order.stop,
                order.stop,
                order.target,
                ts,
                order.inst,
                order.entry,
                dict(order.meta),
                best_price=fill,
                worst_price=fill,
                last_price=fill,
            )
            pos.commissions = order.inst.commission * order.qty
            self.cash -= pos.commissions
            self.positions[symbol] = pos
            events.append(
                {
                    "type": "fill",
                    "symbol": symbol,
                    "ts": ts,
                    "price": fill,
                    "position": pos,
                }
            )
            filled_now, limit_fill = True, order.entry_type == "limit"

        pos = self.positions.get(symbol)
        if pos is None:
            return events
        d = pos.direction
        pos.bars_held += 1
        pos.last_price = c
        fav = c if limit_fill else (h if d == 1 else lo)
        pos.best_price = (
            max(pos.best_price, fav) if d == 1 else min(pos.best_price, fav)
        )
        pos.worst_price = (
            min(pos.worst_price, lo) if d == 1 else max(pos.worst_price, h)
        )
        stop_hit = lo <= pos.stop if d == 1 else h >= pos.stop
        target_hit = (h >= pos.target if d == 1 else lo <= pos.target) and not (
            filled_now and limit_fill
        )
        if stop_hit:
            gapped = (o <= pos.stop) if d == 1 else (o >= pos.stop)
            price = (
                o if gapped and not filled_now else pos.stop - d * self.slip(pos.inst)
            )
            reason = (
                "stop"
                if (pos.stop - pos.initial_stop) * d <= 0
                else (
                    "breakeven"
                    if abs(pos.stop - pos.entry_price) <= pos.risk_per_unit * 0.25
                    else "trail"
                )
            )
            events.append(self._close(pos, ts, price, reason))
        elif target_hit:
            events.append(self._close(pos, ts, pos.target, "target"))
        return events

    def _close(
        self, pos: Position, ts: pd.Timestamp, price: float, reason: str
    ) -> dict:
        d, pv = pos.direction, pos.inst.point_value
        exit_comm = pos.inst.commission * pos.qty
        gross = (price - pos.entry_price) * d * pos.qty * pv
        self.cash += gross - exit_comm
        fees = pos.commissions + exit_comm
        net = gross - pos.commissions - exit_comm
        rpu = pos.risk_per_unit
        risk_usd = rpu * pos.qty * pv
        self.positions.pop(pos.symbol, None)
        return {
            "type": "close",
            "symbol": pos.symbol,
            "ts": ts,
            "price": price,
            "reason": reason,
            "position": pos,
            "pnl": net,
            "fees": fees,
            "risk_usd": risk_usd,
            "r": net / risk_usd if risk_usd > 0 else 0.0,
            "mfe_r": (pos.best_price - pos.entry_price) * d / rpu if rpu > 0 else 0.0,
            "mae_r": (pos.entry_price - pos.worst_price) * d / rpu if rpu > 0 else 0.0,
        }

    def snapshot(self) -> dict[str, float | None]:
        return {
            "cash": self.cash,
            "equity": self.equity,
            "positions": len(self.positions),
            "pending": len(self.pending),
        }
