"""Budget Manager: whole shares / contracts that fit every limit (same rule as /trader-budget).

A stop too far away for the max loss is a refusal, never a smaller-than-1 order.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .instruments import Instrument
from .models import Signal


@dataclass
class Sizing:
    qty: int
    risk_usd: float  # loss at the stop including slippage and commissions
    notional: float
    limiter: str


def max_loss_per_trade(params: dict, equity: float) -> float:
    r = params["risk"]
    return min(equity * r["risk_per_trade_pct"] / 100.0, r["max_loss_per_trade_usd"])


def size_position(
    sig: Signal,
    inst: Instrument,
    params: dict,
    equity: float,
    buying_power: float,
    slip_per_unit: float,
) -> Sizing | str:
    r = params["risk"]
    max_loss = max_loss_per_trade(params, equity)
    per_unit = (
        sig.risk_per_unit + slip_per_unit
    ) * inst.point_value + 2 * inst.commission
    if per_unit <= 0:
        return "zero risk per unit"
    qty, limiter = math.floor(max_loss / per_unit), "max loss per trade"
    if inst.asset_class == "stock":
        pos_cap = math.floor(equity * r["max_position_pct"] / 100.0 / sig.entry)
        bp_cap = math.floor(max(0.0, buying_power) / sig.entry)
        for cap, name in ((pos_cap, "position cap"), (bp_cap, "buying power")):
            if cap < qty:
                qty, limiter = cap, name
    else:
        if r["max_contracts"] < qty:
            qty, limiter = int(r["max_contracts"]), "max contracts"
        margin = r.get("futures_margin_per_contract", {}).get(inst.symbol)
        if margin:
            cap = math.floor(max(0.0, buying_power) / margin)
            if cap < qty:
                qty, limiter = cap, "margin"
    if qty < 1:
        return (
            f"refused: 1 unit loses ${per_unit:,.2f} at the stop, more than the ${max_loss:,.2f} "
            f"max loss ({limiter})"
        )
    return Sizing(int(qty), qty * per_unit, qty * sig.entry * inst.point_value, limiter)
