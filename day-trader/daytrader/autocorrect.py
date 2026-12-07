"""Auto-correction: turn the journal's mistake patterns into parameter changes, safely.

It can't make losing trades win. What it does is stop repeating mistakes that
the evidence shows are costly. Guardrails against overfitting:

1. Minimum sample sizes. Nothing changes on a handful of trades.
2. Bootstrap confidence intervals. A setup or filter is cut only when even
   the optimistic end of the range is negative.
3. Two kinds of change:
   - protective  (disable a losing setup, tighten a filter, lengthen the cooldown,
                  cut risk after a drawdown): applied automatically. They only
                  REDUCE exposure, and they are versioned and reversible.
   - tuning      (widen the stop buffer, add breakeven): applied only if an
                  out-of-sample backtest says the new parameters are no worse.
4. Autocorrect NEVER raises risk per trade, loss limits or position caps.
5. At most `max_changes_per_run` changes at a time. Every change is saved as a
   new parameter version with its reason, and `rollback` undoes it.
"""

from __future__ import annotations

import copy
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from typing import Any

from .analyzer import _f, bootstrap_mean_ci, review
from .config import get_path, set_path
from .sessions import hhmm


@dataclass
class Change:
    path: str
    old: Any
    new: Any
    kind: str  # "protective" | "tuning"
    reason: str
    evidence: dict[str, Any] = field(default_factory=dict)
    status: str = "proposed"  # proposed | applied | rejected | inconclusive


def _mins(m: int) -> str:
    return f"{m // 60:02d}:{m % 60:02d}"


def propose(trades: list[dict[str, Any]], params: dict[str, Any]) -> list[Change]:
    ac = params["autocorrect"]
    ci = ac["ci_level"]
    rep = review(trades, params)
    labeled = rep["trades"]
    changes: list[Change] = []

    def ci_hi(rows):
        return bootstrap_mean_ci([_f(t.get("pnl_r"), 0.0) for t in rows], ci)

    # 1. Disable a setup with no edge (protective)
    for setup, m in rep["by_setup"].items():
        path = f"strategies.{setup}.enabled"
        if (
            get_path(params, path)
            and m["trades"] >= ac["min_trades_setup"]
            and m["avg_r_ci"][1] < 0
        ):
            changes.append(
                Change(
                    path,
                    True,
                    False,
                    "protective",
                    f"{setup} averages {m['avg_r']:+.2f}R over {m['trades']} trades; "
                    f"{ci:.0%} range tops out at {m['avg_r_ci'][1]:+.2f}R",
                    {"trades": m["trades"], "avg_r": m["avg_r"], "ci": m["avg_r_ci"]},
                )
            )

    by_setup: dict[str, list[dict]] = {}
    for t in labeled:
        by_setup.setdefault(t.get("setup") or "?", []).append(t)

    for setup, rows in by_setup.items():
        base = f"strategies.{setup}"
        if get_path(params, base) is None or not get_path(
            params, base + ".enabled", True
        ):
            continue
        # 2. Drop a kill zone that loses for this setup (protective)
        zones = get_path(params, base + ".allowed_zones") or []
        for zone in list(zones):
            zrows = [t for t in rows if (t.get("context") or {}).get("zone") == zone]
            if len(zrows) >= ac["min_trades_pattern"] and len(zones) > 1:
                mean, lo, hi = ci_hi(zrows)
                if hi < 0:
                    new = [z for z in zones if z != zone]
                    changes.append(
                        Change(
                            base + ".allowed_zones",
                            zones,
                            new,
                            "protective",
                            f"{setup} in {zone}: {mean:+.2f}R over {len(zrows)} trades",
                            {"trades": len(zrows), "avg_r": mean, "ci": [lo, hi]},
                        )
                    )
                    break
        # 3. Require HTF alignment when counter-trend trades lose (protective)
        mode = get_path(params, base + ".htf_mode")
        if mode and mode != "aligned":
            ct = [t for t in rows if not (t.get("context") or {}).get("htf_aligned")]
            if len(ct) >= ac["min_trades_pattern"]:
                mean, lo, hi = ci_hi(ct)
                if hi < 0:
                    changes.append(
                        Change(
                            base + ".htf_mode",
                            mode,
                            "aligned",
                            "protective",
                            f"{setup} trades not aligned with the 1h trend: {mean:+.2f}R over {len(ct)}",
                            {"trades": len(ct), "avg_r": mean, "ci": [lo, hi]},
                        )
                    )
        # 4. Stops that get run before price reaches the target (tuning)
        stops = [
            t
            for t in rows
            if t.get("exit_reason") == "stop"
            and t.get("post_exit_target_hit") is not None
        ]
        buf = get_path(params, base + ".stop_buffer_atr")
        if buf is not None and len(stops) >= ac["min_trades_pattern"]:
            share = sum(1 for t in stops if t.get("post_exit_target_hit")) / len(stops)
            if share >= ac["stop_too_tight_share"] and buf < ac["stop_buffer_atr_max"]:
                new = round(
                    min(ac["stop_buffer_atr_max"], buf + ac["stop_widen_step_atr"]), 3
                )
                changes.append(
                    Change(
                        base + ".stop_buffer_atr",
                        buf,
                        new,
                        "tuning",
                        f"{share:.0%} of {setup} stop-outs later hit the original target",
                        {"stopouts": len(stops), "share": share},
                    )
                )

    losers = [t for t in labeled if _f(t.get("pnl_r"), 0.0) < 0]
    if losers:
        # 5. Give-backs: add breakeven (tuning)
        gave_back = [t for t in losers if "NO_BREAKEVEN" in t["labels"]]
        if (
            len(losers) >= ac["min_trades_pattern"]
            and len(gave_back) / len(losers) >= ac["gave_back_share"]
        ):
            be = params["exits"].get("be_at_r")
            new = 1.0 if be is None else max(0.75, round(be - 0.25, 2))
            if be is None or new < be:
                changes.append(
                    Change(
                        "exits.be_at_r",
                        be,
                        new,
                        "tuning",
                        f"{len(gave_back)}/{len(losers)} losses were +1R first",
                        {"losers": len(losers), "gave_back": len(gave_back)},
                    )
                )
        # 6. Revenge trading: longer cooldown (protective)
        revenge = [t for t in losers if "REVENGE_TRADE" in t["labels"]]
        cd = params["risk"].get("cooldown_minutes_after_loss", 0) or 0
        if (
            len(losers) >= ac["min_trades_pattern"]
            and len(revenge) / len(losers) >= ac["revenge_share"]
            and cd < 60
        ):
            changes.append(
                Change(
                    "risk.cooldown_minutes_after_loss",
                    cd,
                    min(60, cd + 15),
                    "protective",
                    f"{len(revenge)}/{len(losers)} losses came within 15 min of a loss",
                    {"losers": len(losers), "revenge": len(revenge)},
                )
            )

    # 7. Low relative volume (protective)
    low = [
        t for t in labeled if 0 <= _f((t.get("context") or {}).get("rvol"), -1) < 1.0
    ]
    cur = params["filters"].get("min_rvol", 0.0) or 0.0
    if len(low) >= ac["min_trades_pattern"] and cur < 1.0:
        mean, lo, hi = ci_hi(low)
        if hi < 0:
            changes.append(
                Change(
                    "filters.min_rvol",
                    cur,
                    round(min(1.0, cur + 0.2) if cur else 0.8, 2),
                    "protective",
                    f"entries on below-average volume: {mean:+.2f}R over {len(low)}",
                    {"trades": len(low), "avg_r": mean, "ci": [lo, hi]},
                )
            )

    # 8. Late entries (protective, per asset class)
    for asset in ("stock", "future"):
        windows = params["timing"]["entry_windows"].get(asset)
        if not windows:
            continue
        end = max(hhmm(w[1]) for w in windows)
        late = [
            t
            for t in labeled
            if t.get("asset_class") == asset
            and end - 45 <= ((t.get("context") or {}).get("entry_minute") or -1) <= end
        ]
        if len(late) >= ac["min_trades_pattern"] and end - 30 >= hhmm("14:30"):
            mean, lo, hi = ci_hi(late)
            if hi < 0:
                new = [[w[0], _mins(min(hhmm(w[1]), end - 30))] for w in windows]
                changes.append(
                    Change(
                        f"timing.entry_windows.{asset}",
                        windows,
                        new,
                        "protective",
                        f"{asset} entries in the last 45 min: {mean:+.2f}R over {len(late)}",
                        {"trades": len(late), "avg_r": mean, "ci": [lo, hi]},
                    )
                )

    # 9. Cut risk during a deep drawdown (protective; it only ever cuts)
    recent = labeled[-20:]
    if len(recent) >= 20:
        mean, _, _ = ci_hi(recent)
        if mean < -0.4 and rep["overall"]["max_drawdown_r"] >= 6:
            cur_risk = params["risk"]["risk_per_trade_pct"]
            new = round(max(0.1, cur_risk * 0.75), 3)
            if new < cur_risk:
                changes.append(
                    Change(
                        "risk.risk_per_trade_pct",
                        cur_risk,
                        new,
                        "protective",
                        f"last 20 trades average {mean:+.2f}R in a {rep['overall']['max_drawdown_r']:.1f}R "
                        "drawdown: risking less until it recovers",
                        {"recent_avg_r": mean},
                    )
                )

    # protective first, then by sample size
    changes.sort(
        key=lambda c: (
            c.kind != "protective",
            -int(c.evidence.get("trades", c.evidence.get("losers", 0)) or 0),
        )
    )
    seen, unique = set(), []
    for c in changes:
        if c.path not in seen:
            seen.add(c.path)
            unique.append(c)
    return unique[: ac["max_changes_per_run"]]


def apply_changes(params: dict[str, Any], changes: list[Change]) -> dict[str, Any]:
    new = copy.deepcopy(params)
    for c in changes:
        set_path(new, c.path, copy.deepcopy(c.new))
    return new


def validate(
    old: dict[str, Any],
    new: dict[str, Any],
    backtest_fn: Callable[[dict[str, Any]], dict[str, Any]],
    ac: dict[str, Any],
) -> dict[str, Any]:
    """Run both parameter sets on out-of-sample data; the new set must be no worse."""
    m_old, m_new = backtest_fn(old), backtest_fn(new)
    n_old, n_new = m_old.get("trades", 0), m_new.get("trades", 0)
    result = {
        "old": {
            k: m_old.get(k) for k in ("trades", "avg_r", "total_r", "max_drawdown_r")
        },
        "new": {
            k: m_new.get(k) for k in ("trades", "avg_r", "total_r", "max_drawdown_r")
        },
    }
    if max(n_old, n_new) < ac["min_oos_trades"]:
        result["verdict"] = "inconclusive"
        result["why"] = (
            f"only {max(n_old, n_new)} out-of-sample trades (< {ac['min_oos_trades']})"
        )
        return result
    ok = (
        m_new.get("avg_r", -9) >= m_old.get("avg_r", -9) - ac["tolerance_r"]
        and n_new >= 0.5 * n_old
        and m_new.get("max_drawdown_r", 0) <= m_old.get("max_drawdown_r", 0) * 1.1 + 0.5
    )
    result["verdict"] = "pass" if ok else "fail"
    return result


def run(
    tracker,
    params: dict[str, Any],
    backtest_fn: Callable | None = None,
    mode: str | None = None,
    ts: Any = None,
) -> dict[str, Any]:
    """Review the journal, propose changes, apply what is allowed, version the result."""
    mode = mode or params["autocorrect"].get("mode", "auto")
    trades = tracker.trades("closed")
    changes = propose(trades, params) if mode != "off" else []
    out: dict[str, Any] = {
        "mode": mode,
        "changes": [],
        "params": params,
        "version": None,
    }
    if not changes:
        return out
    to_apply = []
    for c in changes:
        if mode != "auto":
            continue
        if c.kind == "protective":
            c.status = "applied"
            to_apply.append(c)
        elif backtest_fn is None:
            c.status = "inconclusive"
            c.evidence["validation"] = (
                "no out-of-sample data to validate a tuning change"
            )
        else:
            v = validate(
                params,
                apply_changes(params, to_apply + [c]),
                backtest_fn,
                params["autocorrect"],
            )
            c.evidence["validation"] = v
            c.status = {"pass": "applied", "fail": "rejected"}.get(
                v["verdict"], "inconclusive"
            )
            if c.status == "applied":
                to_apply.append(c)
    out["changes"] = [asdict(c) for c in changes]
    if to_apply:
        new_params = apply_changes(params, to_apply)
        parent = tracker.active_params()
        reason = "; ".join(
            f"{c.path}: {c.old} -> {c.new} ({c.reason})" for c in to_apply
        )
        vid = tracker.save_params(
            new_params,
            reason,
            parent["id"] if parent else None,
            "active",
            [asdict(c) for c in to_apply],
            ts,
        )
        out.update(params=new_params, version=vid)
    return out


def format_changes(result: dict[str, Any]) -> str:
    if not result["changes"]:
        return "Autocorrect: no change. Not enough evidence of a repeatable mistake (that is the normal case)."
    lines = [f"Autocorrect ({result['mode']}):"]
    for c in result["changes"]:
        lines.append(
            f" [{c['status']:<12}] {c['kind']:<10} {c['path']}: {c['old']} -> {c['new']}  ({c['reason']})"
        )
        v = c["evidence"].get("validation")
        if isinstance(v, dict):
            lines.append(
                f"      out-of-sample: old {v['old']} | new {v['new']} -> {v['verdict']} {v.get('why', '')}"
            )
    if result.get("version"):
        lines.append(
            f" Saved as parameter version {result['version']} (undo: `daytrader autocorrect --rollback`)."
        )
    return "\n".join(lines)
