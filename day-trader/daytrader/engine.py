"""The engine: one call per closed bar, the same code for backtests and live paper trading.

Per bar, per symbol:
  1. flat-by / stale-overnight exits, then the broker fills, stops and targets
  2. every close goes to the tracker (with MFE/MAE) and starts a post-exit watch
  3. breakeven / trail / time stop for open trades (effective next bar)
  4. if flat: strategies -> news guard -> risk gate -> sizing -> paper order
"""

from __future__ import annotations

import os
from typing import Any

import pandas as pd

from .alerts import Alerts
from .broker import Order, PaperBroker
from .budget import Sizing, size_position
from .context import build_context
from .exits import next_stop, time_stop_due
from .instruments import Instrument, get_instrument
from .models import Signal
from .news import NewsGuard
from .risk import AccountState, RiskManager
from .sessions import active_zones, day_key, hhmm, minute_of_day
from .strategies import build_strategies
from .tracker import Tracker


class Engine:
    def __init__(
        self,
        params: dict[str, Any],
        tracker: Tracker,
        broker: PaperBroker | None = None,
        alerts: Alerts | None = None,
        news: NewsGuard | None = None,
        param_version: int = 0,
        halt_file: str | None = None,
    ):
        self.tracker = tracker
        costs = params["costs"]
        self.broker = broker or PaperBroker(
            params["account"]["starting_equity"],
            costs["stock_slippage"],
            costs["future_slippage_ticks"],
        )
        self.alerts = alerts or Alerts(console=False)
        self.news = news or NewsGuard.from_params(params)
        self.halt_file = halt_file
        self.state: dict[str, dict[str, Any]] = {}
        self.watchers: list[dict[str, Any]] = []
        self.peak_equity = self.broker.equity
        self.halted_reason: str | None = None
        self.day: int | None = None
        self._reset_day()
        self.set_params(params, param_version)

    # --- configuration ------------------------------------------------------
    def set_params(self, params: dict[str, Any], version: int = 0) -> None:
        self.params = params
        self.param_version = version
        self.risk = RiskManager(params)
        self.strategies = build_strategies(params)
        self.interval = pd.Timedelta(minutes=int(params["interval_min"]))

    def instrument(self, symbol: str) -> Instrument:
        r, c = self.params["risk"], self.params["costs"]
        return get_instrument(
            symbol, c["stock_commission_per_share"], r["allow_short_stocks"]
        )

    def _reset_day(self) -> None:
        self.day_pnl = 0.0
        self.trades_today = 0
        self.symbol_trades: dict[str, int] = {}
        self.consecutive_losses = 0
        self.last_loss_time: pd.Timestamp | None = None

    def halt(self, reason: str) -> None:
        if not self.halted_reason:
            self.halted_reason = reason
            self.alerts.send("halt", f"Trading halted: {reason}")
            if self.halt_file:
                try:
                    os.makedirs(os.path.dirname(self.halt_file) or ".", exist_ok=True)
                    with open(self.halt_file, "w") as fh:
                        fh.write(reason + "\n")
                except OSError as exc:  # the in-memory halt still holds
                    self.alerts.send("halt", f"could not write kill-switch file: {exc}")

    def _halted(self) -> str | None:
        if self.halted_reason:
            return self.halted_reason
        if self.halt_file and os.path.exists(self.halt_file):
            with open(self.halt_file) as fh:
                return fh.read().strip() or "kill switch file present"
        return None

    # --- main entry point ----------------------------------------------------
    def on_bar(self, symbol: str, df: pd.DataFrame) -> None:
        bar_ts = df.index[-1]
        bar = df.iloc[-1]
        close_time = bar_ts + self.interval
        inst = self.instrument(symbol)
        dk = day_key(bar_ts)
        if dk != self.day:
            self._flush_watchers()
            self.day = dk
            self._reset_day()

        events = []
        flat_min = hhmm(self.params["timing"]["flat_by"].get(inst.asset_class, "15:55"))
        pos = self.broker.positions.get(symbol)
        stale = pos is not None and day_key(pos.entry_time) != dk
        if self.broker.busy(symbol) and (
            stale or flat_min <= minute_of_day(bar_ts) < flat_min + 60
        ):
            events += self.broker.force_close(
                symbol,
                bar_ts,
                float(bar["open"]),
                "stale_overnight" if stale else "flat_by",
            )
        elif pos is not None and time_stop_due(pos, self.params["exits"]):
            events += self.broker.force_close(
                symbol, bar_ts, float(bar["open"]), "time_stop"
            )
        events += self.broker.on_bar(symbol, bar_ts, bar)
        for ev in events:
            self._handle_event(ev, inst)

        self._update_watchers(symbol, bar)
        eq = self.broker.equity
        self.peak_equity = max(self.peak_equity, eq)
        dd = (
            (self.peak_equity - eq) / self.peak_equity * 100
            if self.peak_equity > 0
            else 0
        )
        if dd >= self.params["risk"]["max_drawdown_pct"]:
            self.halt(f"drawdown {dd:.1f}% from peak")

        pos = self.broker.positions.get(symbol)
        if pos is not None:
            atr = self._atr(df)
            new_stop = next_stop(pos, atr, self.params["exits"])
            if new_stop is not None and self.broker.modify_stop(symbol, new_stop):
                self.tracker.log_signal(
                    close_time,
                    symbol,
                    pos.meta.get("setup", "?"),
                    pos.side,
                    "stop_moved",
                    f"stop -> {new_stop}",
                )
        elif symbol not in self.broker.pending:
            self._consider_entries(symbol, df, inst, close_time)

    # --- events --------------------------------------------------------------
    def _handle_event(self, ev: dict[str, Any], inst: Instrument) -> None:
        kind, symbol = ev["type"], ev["symbol"]
        if kind == "cancel":
            order = ev.get("order")
            setup = order.meta.get("setup", "?") if order else "?"
            self.tracker.log_signal(
                ev["ts"],
                symbol,
                setup,
                order.side if order else "",
                "cancelled",
                ev["reason"],
            )
        elif kind == "fill":
            pos = ev["position"]
            sig: Signal = pos.meta["signal"]
            ctx = dict(sig.context)
            ctx["news"] = pos.meta.get("news")
            pos.meta["trade_id"] = self.tracker.open_trade(
                symbol=symbol,
                asset_class=inst.asset_class,
                side=pos.side,
                setup=sig.setup,
                param_version=self.param_version,
                signal_time=sig.time,
                entry_time=ev["ts"],
                entry_price=pos.entry_price,
                initial_stop=pos.initial_stop,
                target_price=pos.target,
                qty=pos.qty,
                point_value=inst.point_value,
                risk_usd=pos.risk_per_unit * pos.qty * inst.point_value,
                planned_rr=sig.rr,
                context=ctx,
            )
            self.trades_today += 1
            self.symbol_trades[symbol] = self.symbol_trades.get(symbol, 0) + 1
            self.alerts.send(
                "fill",
                f"{symbol} {pos.side} {pos.qty} @ {pos.entry_price:.2f} "
                f"stop {pos.stop:.2f} target {pos.target:.2f} [{sig.setup}]",
            )
        elif kind == "close":
            pos = ev["position"]
            tid = pos.meta.get("trade_id")
            if tid is not None:
                self.tracker.close_trade(
                    tid,
                    exit_time=ev["ts"],
                    exit_price=ev["price"],
                    final_stop=pos.stop,
                    pnl_usd=ev["pnl"],
                    pnl_r=ev["r"],
                    fees_usd=ev["fees"],
                    mfe_r=ev["mfe_r"],
                    mae_r=ev["mae_r"],
                    bars_held=pos.bars_held,
                    exit_reason=ev["reason"],
                )
                self.watchers.append(
                    {
                        "trade_id": tid,
                        "symbol": symbol,
                        "d": pos.direction,
                        "entry": pos.entry_price,
                        "rpu": pos.risk_per_unit,
                        "target": pos.target,
                        "left": self.params["exits"]["post_exit_watch_bars"],
                        "best_r": ev["mfe_r"],
                        "target_hit": False,
                        "skip": True,
                    }
                )
            self.day_pnl += ev["pnl"]
            if ev["pnl"] < 0:
                self.consecutive_losses += 1
                self.last_loss_time = ev["ts"] + self.interval
            else:
                self.consecutive_losses = 0
            self.alerts.send(
                "exit",
                f"{symbol} {ev['reason']} @ {ev['price']:.2f}: {ev['r']:+.2f}R "
                f"(${ev['pnl']:,.2f})",
            )

    # --- post-exit watch (did the stop get run before the target?) ------------
    def _update_watchers(self, symbol: str, bar: pd.Series) -> None:
        keep = []
        for w in self.watchers:
            if w["symbol"] != symbol:
                keep.append(w)
                continue
            if w.pop("skip", False):  # the exit bar itself is not "after" the exit
                keep.append(w)
                continue
            fav = (
                (float(bar["high"]) - w["entry"])
                if w["d"] == 1
                else (w["entry"] - float(bar["low"]))
            )
            w["best_r"] = max(w["best_r"], fav / w["rpu"] if w["rpu"] > 0 else 0.0)
            if (w["d"] == 1 and bar["high"] >= w["target"]) or (
                w["d"] == -1 and bar["low"] <= w["target"]
            ):
                w["target_hit"] = True
            w["left"] -= 1
            if w["left"] <= 0:
                self.tracker.update_post_exit(
                    w["trade_id"], w["best_r"], w["target_hit"]
                )
            else:
                keep.append(w)
        self.watchers = keep

    def _flush_watchers(self) -> None:
        for w in self.watchers:
            self.tracker.update_post_exit(w["trade_id"], w["best_r"], w["target_hit"])
        self.watchers = []

    # --- entries -------------------------------------------------------------
    @staticmethod
    def _atr(df: pd.DataFrame) -> float:
        from .indicators import atr

        v = atr(df.iloc[-60:]).iloc[-1]
        return float(v) if pd.notna(v) else float("nan")

    def _account(self, symbol: str) -> AccountState:
        open_risk = sum(p.open_risk() for p in self.broker.positions.values())
        open_risk += sum(
            o.meta.get("risk_usd", 0.0) for o in self.broker.pending.values()
        )
        return AccountState(
            equity=self.broker.equity,
            peak_equity=self.peak_equity,
            day_pnl=self.day_pnl,
            open_risk=open_risk,
            trades_today=self.trades_today,
            symbol_trades_today=self.symbol_trades,
            open_slots=len(self.broker.positions) + len(self.broker.pending),
            consecutive_losses=self.consecutive_losses,
            last_loss_time=self.last_loss_time,
            halted_reason=self._halted(),
            symbol_busy=self.broker.busy(symbol),
        )

    def _cheap_precheck(self, inst: Instrument, close_time: pd.Timestamp) -> bool:
        if not self.strategies or not self.risk.in_entry_window(
            close_time, inst.asset_class
        ):
            return False
        zones = set(active_zones(close_time - self.interval))
        if zones & set(self.params["timing"].get("avoid_zones", [])):
            return False
        for s in self.strategies:
            if inst.asset_class not in s.p.get("assets", ["stock", "future"]):
                continue
            allowed = s.p.get("allowed_zones") or []
            if not allowed or zones & set(allowed):
                return True
        return False

    def _consider_entries(
        self, symbol: str, df: pd.DataFrame, inst: Instrument, close_time: pd.Timestamp
    ) -> None:
        if len(df) < 120 or not self._cheap_precheck(inst, close_time):
            return
        state = self.state.setdefault(symbol, {})
        ctx = build_context(symbol, df, inst, self.params, state)
        signals: list[Signal] = []
        for strat in self.strategies:
            if inst.asset_class in strat.p.get("assets", ["stock", "future"]):
                signals += strat.generate(ctx)
        if not signals:
            return
        signals.sort(key=lambda s: -s.score)
        acct = self._account(symbol)
        for sig in signals:
            slip = self.broker.slip(inst) * (2 if sig.order_type == "market" else 1)
            bp = (
                acct.equity * self.params["account"]["leverage"]
                - self.broker.open_notional()
            )
            sizing = size_position(sig, inst, self.params, acct.equity, bp, slip)
            news_reason = self.news.blocked(close_time, symbol)
            new_risk = sizing.risk_usd if isinstance(sizing, Sizing) else 0.0
            verdict = self.risk.check(
                sig, inst, acct, close_time, new_risk, ctx.rvol, news_reason
            )
            if not verdict.ok or not isinstance(sizing, Sizing):
                reason = "; ".join(verdict.reasons) if not verdict.ok else str(sizing)
                self.tracker.log_signal(
                    close_time,
                    symbol,
                    sig.setup,
                    sig.side,
                    "rejected",
                    reason,
                    sig.rr,
                    sig.context,
                )
                continue
            max_chase = self.params["exits"]["max_chase_r"] * sig.risk_per_unit
            order = Order(
                symbol,
                sig.side,
                sizing.qty,
                sig.order_type,
                sig.entry,
                sig.stop,
                sig.target,
                sig.expires_bars,
                max_chase,
                inst,
                close_time,
                {
                    "signal": sig,
                    "setup": sig.setup,
                    "risk_usd": sizing.risk_usd,
                    "news": news_reason,
                },
            )
            self.broker.submit(order)
            self.tracker.log_signal(
                close_time,
                symbol,
                sig.setup,
                sig.side,
                "taken",
                f"{sizing.qty} units, limiter: {sizing.limiter}",
                sig.rr,
                sig.context,
            )
            self.alerts.send(
                "signal",
                f"{symbol} {sig.setup} {sig.side} {sig.order_type} {sizing.qty} @ "
                f"{sig.entry:.2f} stop {sig.stop:.2f} target {sig.target:.2f} ({sig.rr:.1f}R)",
            )
            return

    # --- end of data ---------------------------------------------------------
    def close_all(
        self, ts: pd.Timestamp, prices: dict[str, float], reason: str = "end_of_data"
    ) -> None:
        for symbol in list(self.broker.pending) + list(self.broker.positions):
            if symbol in prices:
                for ev in self.broker.force_close(symbol, ts, prices[symbol], reason):
                    self._handle_event(ev, self.instrument(symbol))
        self._flush_watchers()
