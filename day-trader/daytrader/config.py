"""Default parameters, loading/merging, and dotted-path access.

Every number here is a starting point, not a recommendation. The autocorrect
module edits these values (with versioning) based on the trade journal.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

ICT_ZONES = [
    "london",
    "silver_bullet_london",
    "ny_am",
    "silver_bullet_am",
    "silver_bullet_pm",
]

DEFAULT_PARAMS: dict[str, Any] = {
    "interval_min": 5,
    "window_bars": 600,
    "state_dir": "state",
    "account": {"starting_equity": 25000.0, "leverage": 1.0},
    "risk": {
        "risk_per_trade_pct": 0.5,  # of equity
        "max_loss_per_trade_usd": 125.0,  # hard cap, whichever is smaller
        "daily_loss_limit_usd": 375.0,
        "max_trades_per_day": 6,
        "max_trades_per_symbol_per_day": 2,
        "max_concurrent_positions": 2,
        "min_rr": 2.0,
        "max_consecutive_losses": 3,  # stop for the day after this many losses in a row
        "cooldown_minutes_after_loss": 10,
        "max_drawdown_pct": 8.0,  # from peak equity -> halt (kill switch)
        "max_position_pct": 25.0,  # stocks: max notional as % of equity
        "max_contracts": 3,
        "futures_margin_per_contract": {},  # e.g. {"ES": 500, "MES": 50}; empty = not enforced
        "blocked_symbols": [],
        "allow_short_stocks": False,
        "min_stop_atr": 0.25,  # stops tighter than this are noise
        "max_stop_atr": 3.0,
    },
    "timing": {
        "entry_windows": {
            "stock": [["09:45", "15:30"]],
            "future": [["02:00", "05:00"], ["08:30", "15:30"]],
        },
        "avoid_zones": ["ny_lunch"],
        "flat_by": {"stock": "15:55", "future": "15:55"},
    },
    "costs": {
        "stock_slippage": 0.01,
        "future_slippage_ticks": 1,
        "stock_commission_per_share": 0.0,
    },
    "filters": {"min_rvol": 0.0},
    "exits": {
        "be_at_r": None,  # move stop to breakeven once trade is +X R (None = off)
        "be_offset_r": 0.05,
        "trail_after_r": None,  # start an ATR trail once +X R (None = off)
        "trail_atr_mult": 1.5,
        "max_bars_in_trade": None,
        "max_chase_r": 0.3,  # cancel a market entry if it would fill worse than this
        "post_exit_watch_bars": 24,
    },
    "news": {
        "calendar_file": None,
        "minutes_before": 15,
        "minutes_after": 15,
        "impacts": ["high"],
    },
    "strategies": {
        "ict_sweep_fvg": {
            "enabled": True,
            "assets": ["stock", "future"],
            "allowed_zones": list(ICT_ZONES),
            "sweep_lookback": 12,
            "min_fvg_atr": 0.15,
            "disp_atr": 0.6,
            "require_mss": True,
            "htf_mode": "aligned_or_neutral",
            "fvg_entry_frac": 0.5,  # 0.5 = consequent encroachment, 0 = near edge
            "stop_buffer_atr": 0.1,
            "min_rr": 2.0,
            "fixed_target_rr": None,  # fall back to a fixed R target when no liquidity fits
            "expires_bars": 8,
            "require_discount": True,
            "dealing_lookback": 60,
        },
        "ict_ote": {
            "enabled": True,
            "assets": ["stock", "future"],
            "allowed_zones": list(ICT_ZONES),
            "max_event_age": 6,
            "min_leg_atr": 1.5,
            "max_leg_atr": 8.0,
            "ote_entry": 0.705,
            "require_fvg_in_leg": True,
            "htf_mode": "aligned_or_neutral",
            "stop_buffer_atr": 0.1,
            "target_ext": 0.0,
            "min_rr": 2.0,
            "expires_bars": 10,
        },
        "orb": {
            "enabled": True,
            "assets": ["stock", "future"],
            "allowed_zones": [],  # empty = any time inside the entry window
            "or_minutes": 15,
            "min_volume_x": 1.0,
            "stop_mode": "or_mid",  # or_mid | or_low
            "stop_buffer_atr": 0.0,
            "target_r": 2.0,
            "allow_short": True,
            "last_entry": "11:30",
        },
        "vwap_pullback": {
            "enabled": True,
            "assets": ["stock", "future"],
            "allowed_zones": [],
            "ema_fast": 20,
            "ema_slow": 50,
            "pullback_lookback": 6,
            "touch_tol_atr": 0.15,
            "stop_buffer_atr": 0.1,
            "target_r": 2.0,
            "cooldown_bars": 12,
            "min_bars_since_open": 8,
            "htf_mode": "aligned_or_neutral",
        },
    },
    "autocorrect": {
        "mode": "auto",  # auto = apply protective + validated tuning; propose = write only; off
        "min_trades_setup": 30,
        "min_trades_pattern": 15,
        "ci_level": 0.90,
        "max_changes_per_run": 3,
        "stop_widen_step_atr": 0.1,
        "stop_buffer_atr_max": 0.5,
        "stop_too_tight_share": 0.35,
        "gave_back_share": 0.25,
        "revenge_share": 0.2,
        "min_oos_trades": 15,
        "oos_fraction": 0.3,
        "tolerance_r": 0.02,
    },
}


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    out = copy.deepcopy(base)
    for key, value in (override or {}).items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = deep_merge(out[key], value)
        else:
            out[key] = copy.deepcopy(value)
    return out


def load_params(path: str | None = None) -> dict[str, Any]:
    if not path:
        return copy.deepcopy(DEFAULT_PARAMS)
    with open(path) as fh:
        return deep_merge(DEFAULT_PARAMS, json.load(fh))


def save_params(params: dict[str, Any], path: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as fh:
        json.dump(params, fh, indent=2, sort_keys=True)


def get_path(d: dict[str, Any], path: str, default: Any = None) -> Any:
    cur: Any = d
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return default
        cur = cur[part]
    return cur


def set_path(d: dict[str, Any], path: str, value: Any) -> None:
    parts = path.split(".")
    cur = d
    for part in parts[:-1]:
        cur = cur.setdefault(part, {})
    cur[parts[-1]] = value
