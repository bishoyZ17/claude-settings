"""Post-trade review: statistics, edge by group, and a mistake label for every loss.

Labels (a losing trade can carry several; the first is the primary one):
  RULE_VIOLATION   planned reward:risk below the minimum (the engine broke its rules)
  REVENGE_TRADE    entered within N minutes of a loss
  NEWS_RISK        entered inside a news window
  COUNTER_TREND    against the higher-timeframe bias
  OFF_SESSION      outside every kill zone, or at lunch
  LATE_ENTRY       in the last 45 minutes of the entry window
  LOW_PARTICIPATION relative volume under 0.8
  STOP_TOO_TIGHT   stopped out, then price went on to the original target
  NO_BREAKEVEN     was +1R or better, then lost
  BAD_ENTRY        never got +0.25R before the stop
  TIME_EXIT_LOSS   closed by the clock at a loss (no follow-through)
  VALID_LOSS       none of the above: a loss inside the plan, the cost of the setup
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from collections.abc import Iterable
from typing import Any

import numpy as np
import pandas as pd

from .sessions import hhmm

LABEL_ORDER = [
    "RULE_VIOLATION",
    "REVENGE_TRADE",
    "NEWS_RISK",
    "COUNTER_TREND",
    "OFF_SESSION",
    "LATE_ENTRY",
    "LOW_PARTICIPATION",
    "STOP_TOO_TIGHT",
    "NO_BREAKEVEN",
    "BAD_ENTRY",
    "TIME_EXIT_LOSS",
    "VALID_LOSS",
]

ADVICE = {
    "RULE_VIOLATION": "Engine took a trade below min reward:risk. Check strategy target logic.",
    "REVENGE_TRADE": "Losses cluster right after losses. Lengthen the cooldown.",
    "NEWS_RISK": "Losses near news. Load an economic calendar and widen the blackout.",
    "COUNTER_TREND": "Counter-trend trades lose. Require higher-timeframe alignment.",
    "OFF_SESSION": "Losses outside the kill zones. Narrow the allowed zones.",
    "LATE_ENTRY": "Late entries run out of time. End the entry window earlier.",
    "LOW_PARTICIPATION": "Low-volume entries fail. Raise the minimum relative volume.",
    "STOP_TOO_TIGHT": "Stops get run then price hits the target. Widen the stop buffer (size shrinks to match).",
    "NO_BREAKEVEN": "Winners turn into losers. Move the stop to breakeven at +1R.",
    "BAD_ENTRY": "Price goes straight against the entry. Demand more confirmation for this setup.",
    "TIME_EXIT_LOSS": "Trades go nowhere and get closed by the clock. Add a time stop or skip late setups.",
    "VALID_LOSS": "Loss inside the plan. Nothing to fix; this is the cost of the setup.",
}


def _f(value: Any, default: float = float("nan")) -> float:
    try:
        v = float(value)
        return v if math.isfinite(v) else default
    except (TypeError, ValueError):
        return default


def classify_trade(
    t: dict[str, Any], params: dict[str, Any], prev_loss_time: Any | None = None
) -> list[str]:
    """Mistake labels for one closed trade (empty for winners)."""
    if _f(t.get("pnl_r"), 0.0) >= 0:
        return []
    ctx = t.get("context") or {}
    labels = []
    min_rr = params["risk"]["min_rr"]
    if _f(t.get("planned_rr"), min_rr) + 1e-6 < min_rr:
        labels.append("RULE_VIOLATION")
    if prev_loss_time is not None and t.get("entry_time"):

        gap = pd.Timestamp(t["entry_time"]) - pd.Timestamp(prev_loss_time)
        if pd.Timedelta(0) <= gap <= pd.Timedelta(minutes=15):
            labels.append("REVENGE_TRADE")
    if ctx.get("news"):
        labels.append("NEWS_RISK")
    bias = ctx.get("htf_bias", "none")
    if (t["side"] == "long" and bias == "bear") or (
        t["side"] == "short" and bias == "bull"
    ):
        labels.append("COUNTER_TREND")
    zones = ctx.get("zones") or []
    is_ict = str(t.get("setup", "")).startswith("ict_")
    if "ny_lunch" in zones or (is_ict and not zones):
        labels.append("OFF_SESSION")
    windows = params["timing"]["entry_windows"].get(t.get("asset_class") or "stock", [])
    entry_min = ctx.get("entry_minute")
    if windows and entry_min is not None:
        last_end = max(hhmm(w[1]) for w in windows)
        if last_end - 45 <= entry_min <= last_end:
            labels.append("LATE_ENTRY")
    rvol = _f(ctx.get("rvol"))
    if math.isfinite(rvol) and rvol < 0.8:
        labels.append("LOW_PARTICIPATION")
    reason = t.get("exit_reason")
    if reason == "stop" and t.get("post_exit_target_hit"):
        labels.append("STOP_TOO_TIGHT")
    mfe = _f(t.get("mfe_r"), 0.0)
    if mfe >= 1.0:
        labels.append("NO_BREAKEVEN")
    elif reason == "stop" and mfe < 0.25:
        labels.append("BAD_ENTRY")
    if reason in ("flat_by", "time_stop", "stale_overnight"):
        labels.append("TIME_EXIT_LOSS")
    return labels or ["VALID_LOSS"]


def label_trades(
    trades: list[dict[str, Any]], params: dict[str, Any]
) -> list[dict[str, Any]]:
    last_loss = None
    for t in trades:
        t["labels"] = classify_trade(t, params, last_loss)
        if _f(t.get("pnl_r"), 0.0) < 0:
            last_loss = t.get("exit_time")
    return trades


def bootstrap_mean_ci(
    values: Iterable[float], level: float = 0.90, n_boot: int = 2000, seed: int = 7
):
    arr = np.asarray([v for v in values if math.isfinite(v)], dtype=float)
    if len(arr) < 2:
        m = float(arr.mean()) if len(arr) else float("nan")
        return m, float("-inf"), float("inf")
    rng = np.random.default_rng(seed)
    means = rng.choice(arr, size=(n_boot, len(arr)), replace=True).mean(axis=1)
    lo, hi = np.quantile(means, [(1 - level) / 2, 1 - (1 - level) / 2])
    return float(arr.mean()), float(lo), float(hi)


def wilson(wins: int, n: int, z: float = 1.645):
    if n == 0:
        return float("nan"), float("nan")
    p = wins / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return centre - half, centre + half


def metrics(trades: list[dict[str, Any]], ci_level: float = 0.90) -> dict[str, Any]:
    rs = [_f(t.get("pnl_r"), 0.0) for t in trades]
    n = len(rs)
    if n == 0:
        return {"trades": 0}
    wins = [r for r in rs if r > 0]
    losses = [r for r in rs if r <= 0]
    mean, lo, hi = bootstrap_mean_ci(rs, ci_level)
    cum = np.cumsum(rs)
    peak = np.maximum.accumulate(np.concatenate([[0.0], cum]))[1:]
    wl, wh = wilson(len(wins), n)
    gross_loss = abs(sum(losses))
    return {
        "trades": n,
        "win_rate": len(wins) / n,
        "win_rate_ci": [wl, wh],
        "avg_r": mean,
        "avg_r_ci": [lo, hi],
        "total_r": float(sum(rs)),
        "avg_win_r": float(np.mean(wins)) if wins else 0.0,
        "avg_loss_r": float(np.mean(losses)) if losses else 0.0,
        "profit_factor": (sum(wins) / gross_loss) if gross_loss > 0 else float("inf"),
        "max_drawdown_r": float((peak - cum).max()) if n else 0.0,
        "pnl_usd": float(sum(_f(t.get("pnl_usd"), 0.0) for t in trades)),
        "fees_usd": float(sum(_f(t.get("fees_usd"), 0.0) for t in trades)),
    }


def group_metrics(
    trades: list[dict[str, Any]], key, ci_level: float = 0.90
) -> dict[str, dict[str, Any]]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for t in trades:
        groups[str(key(t))].append(t)
    return {k: metrics(v, ci_level) for k, v in sorted(groups.items())}


def review(trades: list[dict[str, Any]], params: dict[str, Any]) -> dict[str, Any]:
    """Full review: overall stats, edge by group, mistake labels and plain-English findings."""
    ci = params.get("autocorrect", {}).get("ci_level", 0.90)
    trades = label_trades([dict(t) for t in trades], params)
    losers = [t for t in trades if _f(t.get("pnl_r"), 0.0) < 0]
    label_counts = Counter(t["labels"][0] for t in losers if t["labels"])
    all_label_counts = Counter(lbl for t in losers for lbl in t["labels"])
    report = {
        "overall": metrics(trades, ci),
        "by_setup": group_metrics(trades, lambda t: t.get("setup"), ci),
        "by_side": group_metrics(trades, lambda t: t.get("side"), ci),
        "by_symbol": group_metrics(trades, lambda t: t.get("symbol"), ci),
        "by_zone": group_metrics(
            trades, lambda t: (t.get("context") or {}).get("zone", "none"), ci
        ),
        "by_htf_alignment": group_metrics(
            trades,
            lambda t: (
                "aligned"
                if (t.get("context") or {}).get("htf_aligned")
                else "not_aligned"
            ),
            ci,
        ),
        "by_exit_reason": group_metrics(trades, lambda t: t.get("exit_reason"), ci),
        "loss_labels_primary": dict(label_counts),
        "loss_labels_all": dict(all_label_counts),
        "losers": len(losers),
        "findings": [],
        "trades": trades,
    }
    findings = report["findings"]
    if losers:
        for label, count in all_label_counts.most_common():
            if label == "VALID_LOSS":
                continue
            share = count / len(losers)
            if share >= 0.2:
                findings.append(
                    f"{label}: {count}/{len(losers)} losses ({share:.0%}). {ADVICE[label]}"
                )
    for setup, m in report["by_setup"].items():
        if m["trades"] >= 10 and m["avg_r_ci"][1] < 0:
            findings.append(
                f"Setup {setup}: avg {m['avg_r']:+.2f}R over {m['trades']} trades, "
                f"even the optimistic end of the {ci:.0%} range is negative. It has no edge here."
            )
    o = report["overall"]
    if o.get("trades", 0) and o["trades"] < 30:
        findings.append(
            f"Only {o['trades']} trades: too few to tell skill from luck. Keep paper trading."
        )
    return report


def format_review(report: dict[str, Any]) -> str:
    o = report["overall"]
    lines = ["=== Trade review ==="]
    if not o.get("trades"):
        return "\n".join(lines + ["No closed trades yet."])
    lines.append(
        f"Trades {o['trades']} | win rate {o['win_rate']:.0%} "
        f"({o['win_rate_ci'][0]:.0%}-{o['win_rate_ci'][1]:.0%}) | avg {o['avg_r']:+.2f}R "
        f"({o['avg_r_ci'][0]:+.2f} to {o['avg_r_ci'][1]:+.2f}) | total {o['total_r']:+.1f}R | "
        f"PF {o['profit_factor']:.2f} | max DD {o['max_drawdown_r']:.1f}R | P&L ${o['pnl_usd']:,.2f} "
        f"(fees ${o['fees_usd']:,.2f})"
    )
    for title, key in (
        ("By setup", "by_setup"),
        ("By zone", "by_zone"),
        ("By HTF alignment", "by_htf_alignment"),
        ("By exit", "by_exit_reason"),
    ):
        lines.append(f"-- {title}")
        for name, m in report[key].items():
            lines.append(
                f"   {name:<20} n={m['trades']:<4} win {m['win_rate']:.0%}  avg {m['avg_r']:+.2f}R  "
                f"total {m['total_r']:+.1f}R"
            )
    if report["losers"]:
        lines.append(f"-- Why the {report['losers']} losses happened (primary label)")
        for label, count in sorted(
            report["loss_labels_primary"].items(), key=lambda kv: -kv[1]
        ):
            lines.append(f"   {label:<18} {count}")
    if report["findings"]:
        lines.append("-- Findings")
        lines += [f" * {f}" for f in report["findings"]]
    return "\n".join(lines)
