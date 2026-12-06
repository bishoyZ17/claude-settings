"""Entry setups. Each one turns a Context into zero or more Signals.

Setups
- ict_sweep_fvg  Liquidity sweep -> market structure shift -> enter the fair value
                 gap left by the displacement (the ICT "Silver Bullet" model when
                 run in the 03-04 / 10-11 / 14-15 NY windows).
- ict_ote        Break of structure with displacement -> limit at the 70.5%
                 optimal trade entry retracement, stop beyond the leg origin.
- orb            Opening range breakout on a bar CLOSE (same rule as /trader-entry).
- vwap_pullback  Trend continuation: pullback to VWAP / 20 EMA and a reclaim bar.

Strategies decide WHERE; risk, sizing and fills are handled elsewhere.
"""

from __future__ import annotations

import math

import numpy as np

from . import ict
from .context import Context
from .indicators import ema, ny_day_and_minute, session_vwap
from .models import LONG, SHORT, Signal
from .sessions import day_key, hhmm, minute_of_day


def htf_ok(side: str, bias: str, mode: str) -> bool:
    if mode == "off":
        return True
    want = "bull" if side == LONG else "bear"
    if mode == "aligned":
        return bias == want
    return bias in (want, "none")  # aligned_or_neutral


class Strategy:
    name = "base"

    def __init__(self, params: dict):
        self.p = params

    def zone_ok(self, ctx: Context) -> bool:
        allowed = self.p.get("allowed_zones") or []
        if allowed and not set(allowed) & set(ctx.zones):
            return False
        avoid = ctx.params["timing"].get("avoid_zones", [])
        return not set(avoid) & set(ctx.zones)

    def side_ok(self, ctx: Context, side: str) -> bool:
        return side == LONG or (
            ctx.inst.allow_short and self.p.get("allow_short", True)
        )

    def base_context(self, ctx: Context, side: str) -> dict:
        return {
            "zones": list(ctx.zones),
            "zone": ctx.zones[0] if ctx.zones else "none",
            "htf_bias": ctx.htf_bias,
            "htf_aligned": htf_ok(side, ctx.htf_bias, "aligned"),
            "rvol": ctx.rvol,
            "atr": ctx.atr,
            "entry_minute": minute_of_day(ctx.now),
        }

    def generate(self, ctx: Context) -> list[Signal]:  # pragma: no cover - interface
        raise NotImplementedError


class IctSweepFvg(Strategy):
    name = "ict_sweep_fvg"

    def generate(self, ctx: Context) -> list[Signal]:
        p, df, a = self.p, ctx.bars, ctx.atr
        if not math.isfinite(a) or a <= 0 or not self.zone_ok(ctx):
            return []
        lv = ctx.levels
        highs = {
            k: lv[k]
            for k in ("pdh", "on_high", "asia_high", "london_high", "or_high")
            if k in lv
        }
        lows = {
            k: lv[k]
            for k in ("pdl", "on_low", "asia_low", "london_low", "or_low")
            if k in lv
        }
        lookback_df = (
            df.iloc[: -int(p["sweep_lookback"])]
            if len(df) > p["sweep_lookback"] + 20
            else df
        )
        sw_h, sw_l = ict.recent_swings(lookback_df.iloc[-120:], n=3, count=3)
        for i, v in enumerate(sw_h):
            highs[f"swing_high_{i}"] = v
        for i, v in enumerate(sw_l):
            lows[f"swing_low_{i}"] = v
        eqh, eql = ict.equal_levels(lookback_df.iloc[-120:], tol=0.1 * a)
        for i, v in enumerate(eqh):
            highs[f"eqh_{i}"] = v
        for i, v in enumerate(eql):
            lows[f"eql_{i}"] = v

        sweeps = ict.find_sweeps(df, highs, lows, lookback=int(p["sweep_lookback"]))
        if not sweeps:
            return []
        structure = (
            ict.market_structure(df.iloc[-200:], n=2)
            if p.get("require_mss", True)
            else None
        )
        offset = max(0, len(df) - 200)
        emitted = ctx.state.setdefault("emitted", set())
        out: list[Signal] = []
        for sw in reversed(sweeps):
            side = LONG if sw.side == "ssl" else SHORT
            if not self.side_ok(ctx, side) or not htf_ok(
                side, ctx.htf_bias, p["htf_mode"]
            ):
                continue
            want_dir = "bull" if side == LONG else "bear"
            fvgs = [
                f
                for f in ict.find_fvgs(
                    df, min_size=p["min_fvg_atr"] * a, start=sw.sweep_idx
                )
                if f.direction == want_dir and f.idx >= sw.sweep_idx
            ]
            fvgs = [
                f
                for f in fvgs
                if abs(df["close"].iloc[f.idx - 1] - df["open"].iloc[f.idx - 1])
                >= p["disp_atr"] * a
            ]
            fvgs = [f for f in fvgs if ict.fvg_state(df, f) == "fresh"]
            if not fvgs:
                continue
            fvg = fvgs[-1]
            if structure is not None:
                mss = [
                    e
                    for e in structure.events
                    if e.idx + offset >= sw.sweep_idx
                    and e.direction == ("up" if side == LONG else "down")
                ]
                if not mss:
                    continue
            key = (self.name, sw.name, round(sw.level, 6), str(df.index[fvg.idx]))
            if key in emitted:
                continue
            entry = fvg.level(p["fvg_entry_frac"])
            buf = p["stop_buffer_atr"] * a
            stop = sw.extreme - buf if side == LONG else sw.extreme + buf
            risk = abs(entry - stop)
            if p.get("require_discount", True):
                rng = df.iloc[-int(p["dealing_lookback"]) :]
                mid = (rng["high"].max() + rng["low"].min()) / 2
                if (side == LONG and entry > mid) or (side == SHORT and entry < mid):
                    continue
            if side == LONG:
                cands = dict(highs)
                cands["day_high"] = lv.get("day_high")
                cands["recent_high"] = float(
                    df["high"].iloc[-int(p["dealing_lookback"]) :].max()
                )
            else:
                cands = dict(lows)
                cands["day_low"] = lv.get("day_low")
                cands["recent_low"] = float(
                    df["low"].iloc[-int(p["dealing_lookback"]) :].min()
                )
            tgt = ict.pick_target(side, entry, risk, cands, p["min_rr"])
            if tgt is None and p.get("fixed_target_rr"):
                rr = float(p["fixed_target_rr"])
                tgt = (
                    "fixed_r",
                    entry + rr * risk if side == LONG else entry - rr * risk,
                )
            if tgt is None:
                continue
            inst = ctx.inst
            sig = Signal(
                ctx.symbol,
                side,
                self.name,
                ctx.now,
                inst.round_price(entry),
                inst.round_price(stop),
                inst.round_price(tgt[1]),
                "limit",
                int(p["expires_bars"]),
            )
            sig.context = self.base_context(ctx, side)
            sig.context.update(
                {
                    "sweep_level_name": sw.name,
                    "sweep_level": sw.level,
                    "sweep_extreme": sw.extreme,
                    "fvg": [fvg.bottom, fvg.top],
                    "fvg_size_atr": fvg.size / a,
                    "target_name": tgt[0],
                    "planned_rr": sig.rr,
                }
            )
            major = sw.name in (
                "pdh",
                "pdl",
                "on_high",
                "on_low",
                "london_high",
                "london_low",
            )
            sig.score = (
                min(sig.rr, 5)
                + (1.0 if major else 0.0)
                + (1.0 if sig.context["htf_aligned"] else 0.0)
                + (0.5 if (ctx.rvol or 0) >= 1.2 else 0.0)
            )
            emitted.add(key)
            out.append(sig)
            break
        return out


class IctOte(Strategy):
    name = "ict_ote"

    def generate(self, ctx: Context) -> list[Signal]:
        p, df, a = self.p, ctx.bars, ctx.atr
        if not math.isfinite(a) or a <= 0 or not self.zone_ok(ctx):
            return []
        window = df.iloc[-200:]
        st = ict.market_structure(window, n=2)
        if not st.events:
            return []
        ev = st.events[-1]
        size = len(window)
        if size - 1 - ev.idx > p["max_event_age"]:
            return []
        side = LONG if ev.direction == "up" else SHORT
        if not self.side_ok(ctx, side) or not htf_ok(side, ctx.htf_bias, p["htf_mode"]):
            return []
        key = (self.name, str(window.index[ev.idx]))
        emitted = ctx.state.setdefault("emitted", set())
        if key in emitted:
            return []
        high = window["high"].to_numpy(dtype=float)
        low = window["low"].to_numpy(dtype=float)
        origin = ev.origin_price
        if side == LONG:
            e_idx = ev.origin_idx + int(np.argmax(high[ev.origin_idx :]))
            extreme = float(high[e_idx])
            leg = extreme - origin
            entry = extreme - p["ote_entry"] * leg
            if (
                low[ev.origin_idx + 1 :].min(initial=np.inf) <= origin
                or low[e_idx:].min() <= entry
            ):
                return []
            stop = origin - p["stop_buffer_atr"] * a
            target = extreme + p["target_ext"] * leg
        else:
            e_idx = ev.origin_idx + int(np.argmin(low[ev.origin_idx :]))
            extreme = float(low[e_idx])
            leg = origin - extreme
            entry = extreme + p["ote_entry"] * leg
            if (
                high[ev.origin_idx + 1 :].max(initial=-np.inf) >= origin
                or high[e_idx:].max() >= entry
            ):
                return []
            stop = origin + p["stop_buffer_atr"] * a
            target = extreme - p["target_ext"] * leg
        if not (p["min_leg_atr"] * a <= leg <= p["max_leg_atr"] * a):
            return []
        if p.get("require_fvg_in_leg", True):
            want = "bull" if side == LONG else "bear"
            gaps = [
                f
                for f in ict.find_fvgs(window, start=ev.origin_idx + 2)
                if f.direction == want and f.idx <= e_idx
            ]
            if not gaps:
                return []
        inst = ctx.inst
        sig = Signal(
            ctx.symbol,
            side,
            self.name,
            ctx.now,
            inst.round_price(entry),
            inst.round_price(stop),
            inst.round_price(target),
            "limit",
            int(p["expires_bars"]),
        )
        if sig.validate() or sig.rr < p["min_rr"]:
            return []
        sig.context = self.base_context(ctx, side)
        sig.context.update(
            {
                "structure": ev.kind,
                "leg_atr": leg / a,
                "planned_rr": sig.rr,
                "target_name": "leg_extreme",
            }
        )
        sig.score = (
            min(sig.rr, 5)
            + (1.0 if ev.kind == "CHoCH" else 0.5)
            + (1.0 if sig.context["htf_aligned"] else 0)
        )
        emitted.add(key)
        return [sig]


class OpeningRangeBreakout(Strategy):
    name = "orb"

    def generate(self, ctx: Context) -> list[Signal]:
        p, df, a = self.p, ctx.bars, ctx.atr
        if not math.isfinite(a) or not self.zone_ok(ctx):
            return []
        day, minute = ny_day_and_minute(df.index)
        today = day[-1]
        or_end = 570 + int(p["or_minutes"])
        now_min = minute_of_day(ctx.now)
        if now_min <= or_end or now_min > hhmm(p.get("last_entry", "11:30")):
            return []
        done = ctx.state.setdefault("orb_done", set())
        if today in done:
            return []
        orm = (day == today) & (minute >= 570) & (minute < or_end)
        if orm.sum() < max(1, int(p["or_minutes"]) // ctx.interval_min):
            return []
        or_df = df[orm]
        orh, orl = float(or_df["high"].max()), float(or_df["low"].min())
        after = df[(day == today) & (minute >= or_end)]
        closes = after["close"].to_numpy(dtype=float)
        last = df.iloc[-1]
        side = None
        if closes[-1] > orh and (closes[:-1] <= orh).all():
            side = LONG
        elif closes[-1] < orl and (closes[:-1] >= orl).all():
            side = SHORT
        if side is None:
            if ((closes > orh) | (closes < orl)).any():
                done.add(today)  # the range already broke earlier; one shot per day
            return []
        done.add(today)
        if not self.side_ok(ctx, side):
            return []
        if last["volume"] < p["min_volume_x"] * float(or_df["volume"].mean()):
            return []
        entry = float(last["close"])
        mid = (orh + orl) / 2
        buf = p.get("stop_buffer_atr", 0.0) * a
        if side == LONG:
            stop = (mid if p["stop_mode"] == "or_mid" else orl) - buf
            target = entry + p["target_r"] * (entry - stop)
        else:
            stop = (mid if p["stop_mode"] == "or_mid" else orh) + buf
            target = entry - p["target_r"] * (stop - entry)
        inst = ctx.inst
        sig = Signal(
            ctx.symbol,
            side,
            self.name,
            ctx.now,
            inst.round_price(entry),
            inst.round_price(stop),
            inst.round_price(target),
            "market",
            1,
        )
        if sig.validate():
            return []
        sig.context = self.base_context(ctx, side)
        sig.context.update(
            {
                "or_high": orh,
                "or_low": orl,
                "planned_rr": sig.rr,
                "target_name": "fixed_r",
                "breakout_volume_x": float(last["volume"])
                / max(1.0, float(or_df["volume"].mean())),
            }
        )
        sig.score = 2.0 + (1.0 if sig.context["htf_aligned"] else 0.0)
        return [sig]


class VwapPullback(Strategy):
    name = "vwap_pullback"

    def generate(self, ctx: Context) -> list[Signal]:
        p, df, a = self.p, ctx.bars, ctx.atr
        if (
            not math.isfinite(a)
            or a <= 0
            or not self.zone_ok(ctx)
            or len(df) < p["ema_slow"] + 5
        ):
            return []
        vwap = session_vwap(df)
        today_bars = int(vwap.notna().sum())
        if today_bars < p["min_bars_since_open"]:
            return []
        last_sig = ctx.state.get("vwap_last_bar")
        if last_sig is not None and (df.index[-1] - last_sig) < p["cooldown_bars"] * (df.index[-1] - df.index[-2]):
            return []
        close = df["close"]
        e_fast, e_slow = ema(close, p["ema_fast"]), ema(close, p["ema_slow"])
        c, o = float(close.iloc[-1]), float(df["open"].iloc[-1])
        v = float(vwap.iloc[-1])
        lb = int(p["pullback_lookback"])
        recent = df.iloc[-lb:]
        support = np.maximum(vwap.iloc[-lb:].to_numpy(), e_fast.iloc[-lb:].to_numpy())
        resist = np.minimum(vwap.iloc[-lb:].to_numpy(), e_fast.iloc[-lb:].to_numpy())
        tol = p["touch_tol_atr"] * a
        side = None
        if (
            c > v
            and e_fast.iloc[-1] > e_slow.iloc[-1]
            and e_fast.iloc[-1] > e_fast.iloc[-4]
            and (recent["low"].to_numpy() <= support + tol).any()
            and c > o
            and c > float(df["high"].iloc[-2])
        ):
            side = LONG
        elif (
            c < v
            and e_fast.iloc[-1] < e_slow.iloc[-1]
            and e_fast.iloc[-1] < e_fast.iloc[-4]
            and (recent["high"].to_numpy() >= resist - tol).any()
            and c < o
            and c < float(df["low"].iloc[-2])
        ):
            side = SHORT
        if (
            side is None
            or not self.side_ok(ctx, side)
            or not htf_ok(side, ctx.htf_bias, p["htf_mode"])
        ):
            return []
        buf = p["stop_buffer_atr"] * a
        if side == LONG:
            stop = float(df["low"].iloc[-4:].min()) - buf
            target = c + p["target_r"] * (c - stop)
        else:
            stop = float(df["high"].iloc[-4:].max()) + buf
            target = c - p["target_r"] * (stop - c)
        inst = ctx.inst
        sig = Signal(
            ctx.symbol,
            side,
            self.name,
            ctx.now,
            inst.round_price(c),
            inst.round_price(stop),
            inst.round_price(target),
            "market",
            1,
        )
        if sig.validate():
            return []
        ctx.state["vwap_last_bar"] = df.index[-1]
        sig.context = self.base_context(ctx, side)
        sig.context.update({"vwap": v, "planned_rr": sig.rr, "target_name": "fixed_r"})
        sig.score = 1.5 + (1.0 if sig.context["htf_aligned"] else 0.0)
        return [sig]


STRATEGIES: dict[str, type[Strategy]] = {
    cls.name: cls for cls in (IctSweepFvg, IctOte, OpeningRangeBreakout, VwapPullback)
}


def build_strategies(params: dict) -> list[Strategy]:
    out = []
    for name, cfg in params["strategies"].items():
        if cfg.get("enabled", True) and name in STRATEGIES:
            out.append(STRATEGIES[name](cfg))
    return out


__all__ = ["STRATEGIES", "Strategy", "build_strategies", "day_key", "htf_ok"]
