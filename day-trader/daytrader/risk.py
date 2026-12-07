"""Risk Manager: the gate between a signal and the broker (same role as /trader-risk).

A BLOCK is final for that signal. Exits are never blocked by any limit here.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import pandas as pd

from .instruments import Instrument
from .models import SHORT, Signal
from .sessions import in_any_window, market_open


@dataclass
class AccountState:
    equity: float
    peak_equity: float
    day_pnl: float = 0.0
    open_risk: float = 0.0  # worst case if every open stop and pending order hits
    trades_today: int = 0
    symbol_trades_today: dict[str, int] = field(default_factory=dict)
    open_slots: int = 0  # open positions + pending orders
    consecutive_losses: int = 0
    last_loss_time: pd.Timestamp | None = None
    halted_reason: str | None = None
    symbol_busy: bool = False


@dataclass
class Verdict:
    ok: bool
    reasons: list[str]


class RiskManager:
    def __init__(self, params: dict):
        self.params = params

    @property
    def r(self) -> dict:
        return self.params["risk"]

    def in_entry_window(self, now: pd.Timestamp, asset_class: str) -> bool:
        windows = self.params["timing"]["entry_windows"].get(asset_class, [])
        return market_open(now, asset_class) and in_any_window(now, windows)

    def drawdown_pct(self, acct: AccountState) -> float:
        if acct.peak_equity <= 0:
            return 0.0
        return max(0.0, (acct.peak_equity - acct.equity) / acct.peak_equity * 100.0)

    def check(
        self,
        sig: Signal,
        inst: Instrument,
        acct: AccountState,
        now: pd.Timestamp,
        new_risk_usd: float,
        rvol: float = float("nan"),
        news_reason: str | None = None,
    ) -> Verdict:
        r, reasons = self.r, []
        problem = sig.validate()
        if problem:
            reasons.append(f"invalid plan: {problem}")
        if acct.halted_reason:
            reasons.append(f"halted: {acct.halted_reason}")
        if self.drawdown_pct(acct) >= r["max_drawdown_pct"]:
            reasons.append(
                f"drawdown {self.drawdown_pct(acct):.1f}% >= {r['max_drawdown_pct']}%"
            )
        if inst.symbol in {s.upper() for s in r.get("blocked_symbols", [])}:
            reasons.append("blocked symbol")
        if sig.side == SHORT and not inst.allow_short:
            reasons.append("short selling not allowed for this instrument")
        if not self.in_entry_window(now, inst.asset_class):
            reasons.append("outside entry window / market closed")
        if sig.rr + 1e-9 < r["min_rr"]:
            reasons.append(f"reward:risk {sig.rr:.2f} < {r['min_rr']}")
        if acct.trades_today >= r["max_trades_per_day"]:
            reasons.append("max trades per day reached")
        if (
            acct.symbol_trades_today.get(inst.symbol, 0)
            >= r["max_trades_per_symbol_per_day"]
        ):
            reasons.append("max trades for this symbol today")
        if acct.open_slots >= r["max_concurrent_positions"]:
            reasons.append("max concurrent positions")
        if acct.symbol_busy:
            reasons.append("already have a position or order in this symbol")
        if acct.consecutive_losses >= r["max_consecutive_losses"]:
            reasons.append(
                f"{acct.consecutive_losses} losses in a row: done for the day"
            )
        cooldown = r.get("cooldown_minutes_after_loss", 0) or 0
        if acct.last_loss_time is not None and now - acct.last_loss_time < pd.Timedelta(
            minutes=cooldown
        ):
            reasons.append(f"cooling down {cooldown} min after a loss")
        if acct.day_pnl - acct.open_risk - new_risk_usd < -r["daily_loss_limit_usd"]:
            reasons.append("trade could breach the daily loss limit")
        min_rvol = self.params.get("filters", {}).get("min_rvol", 0.0) or 0.0
        if (
            min_rvol > 0 and math.isfinite(rvol) and rvol < min_rvol
        ):
            reasons.append(f"relative volume {rvol:.2f} < {min_rvol}")
        if news_reason:
            reasons.append(news_reason)
        atr = sig.context.get("atr")
        if atr is not None and math.isfinite(atr) and atr > 0:
            stop_atr = sig.risk_per_unit / atr
            if stop_atr < r["min_stop_atr"]:
                reasons.append(f"stop {stop_atr:.2f} ATR too tight to survive noise")
            if stop_atr > r["max_stop_atr"]:
                reasons.append(f"stop {stop_atr:.2f} ATR too wide")
        return Verdict(not reasons, reasons)
