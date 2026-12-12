"""Command line: python -m daytrader <command> ...  (run from the day-trader folder)."""

from __future__ import annotations

import argparse
import json
import os
import sys

import pandas as pd

from . import autocorrect
from .alerts import Alerts
from .analyzer import format_review, review
from .backtest import load_bars, oos_backtest_fn, run_backtest
from .config import load_params, save_params
from .data import make_provider
from .tracker import Tracker

DEFAULT_DB = os.path.join("state", "trades.db")


def _symbols(text: str) -> list[str]:
    return [s.strip().upper() for s in text.split(",") if s.strip()]


def _print_metrics(title: str, m: dict) -> None:
    if not m.get("trades"):
        print(f"{title}: no trades")
        return
    print(
        f"{title}: {m['trades']} trades | win {m['win_rate']:.0%} | avg {m['avg_r']:+.2f}R "
        f"({m['avg_r_ci'][0]:+.2f}..{m['avg_r_ci'][1]:+.2f}) | total {m['total_r']:+.1f}R | "
        f"max DD {m['max_drawdown_r']:.1f}R | equity ${m['starting_equity']:,.0f} -> ${m['ending_equity']:,.2f}"
    )


def cmd_backtest(a) -> None:
    params = load_params(a.params)
    provider = make_provider(a.provider, a.data, a.seed)
    bars = load_bars(provider, _symbols(a.symbols), params["interval_min"], a.days)
    if a.db and os.path.exists(a.db) and a.fresh:
        os.remove(a.db)
    tracker = Tracker(a.db or ":memory:")
    tracker.save_params(params, f"backtest {a.provider} {a.symbols}")
    res = run_backtest(bars, params, tracker)
    _print_metrics("Backtest", res["metrics"])
    rep = review(res["trades"], params)
    for t in rep["trades"]:
        tracker.set_labels(t["id"], t["labels"])
    print(format_review(rep))
    print("Signals:", json.dumps(tracker.signal_counts()))


def cmd_walkforward(a) -> None:
    """Same data twice: fixed parameters vs. autocorrect between days. Shows whether adapting helps."""
    params = load_params(a.params)
    provider = make_provider(a.provider, a.data, a.seed)
    bars = load_bars(provider, _symbols(a.symbols), params["interval_min"], a.days)
    static = run_backtest(bars, params, Tracker(":memory:"))
    tracker = Tracker(a.db or ":memory:")
    tracker.save_params(params, "walk-forward start")
    log = []
    counter = {"days": 0}

    def on_day_end(engine, day):
        counter["days"] += 1
        if counter["days"] % a.review_every:
            return
        res = autocorrect.run(
            tracker,
            engine.params,
            None,
            a.mode,
            ts=pd.Timestamp(str(day), tz="America/New_York"),
        )
        if res["changes"]:
            log.append((day, autocorrect.format_changes(res)))
        if res.get("version"):
            engine.set_params(res["params"], res["version"])

    adaptive = run_backtest(bars, params, tracker, on_day_end=on_day_end)
    _print_metrics("Fixed parameters   ", static["metrics"])
    _print_metrics("With autocorrect   ", adaptive["metrics"])
    for day, text in log:
        print(f"--- after {day}\n{text}")
    if not log:
        print("Autocorrect found no change worth making on this data.")


def cmd_demo(a) -> None:
    print(
        "DEMO on synthetic random-walk data. It has no edge by design, so a fair engine should end near\n"
        "zero minus costs. Use real data (--provider csv/yahoo) to learn anything about a setup.\n"
    )
    a.provider, a.data, a.params = "synthetic", None, a.params
    a.fresh = True
    cmd_backtest(a)


def cmd_paper(a) -> None:
    from .live import run_live

    params = load_params(a.params)
    os.makedirs("state", exist_ok=True)
    tracker = Tracker(a.db or DEFAULT_DB)
    alerts = Alerts(log_path=os.path.join("state", "alerts.jsonl"))
    run_live(
        params,
        _symbols(a.symbols),
        make_provider(a.provider, a.data),
        tracker,
        alerts,
        a.poll,
        halt_file=os.path.join("state", "HALT"),
    )


def cmd_review(a) -> None:
    tracker = Tracker(a.db or DEFAULT_DB)
    active = tracker.active_params()
    params = active["params"] if active else load_params(a.params)
    rep = review(tracker.trades("closed", a.since), params)
    for t in rep["trades"]:
        tracker.set_labels(t["id"], t["labels"])
    print(format_review(rep))
    if a.verbose:
        for t in rep["trades"]:
            if t["labels"]:
                print(
                    f"  #{t['id']} {t['entry_time']} {t['symbol']} {t['setup']} {t['side']} "
                    f"{t['pnl_r']:+.2f}R exit={t['exit_reason']} mfe={t['mfe_r']:.2f}R -> {', '.join(t['labels'])}"
                )


def cmd_autocorrect(a) -> None:
    tracker = Tracker(a.db or DEFAULT_DB)
    if a.rollback:
        vid = tracker.rollback()
        print(
            f"Rolled back to parameter version {vid}"
            if vid
            else "Nothing to roll back."
        )
        return
    if a.history:
        for row in tracker.param_history():
            print(f"v{row['id']} {row['ts']} [{row['status']}] {row['reason']}")
        return
    active = tracker.active_params()
    params = active["params"] if active else load_params(a.params)
    if not active:
        tracker.save_params(params, "initial parameters")
    fn = None
    if a.validate_provider:
        provider = make_provider(a.validate_provider, a.data, a.seed)
        bars = load_bars(provider, _symbols(a.symbols), params["interval_min"], a.days)
        fn = oos_backtest_fn(bars, params["autocorrect"]["oos_fraction"])
    result = autocorrect.run(tracker, params, fn, a.mode)
    print(autocorrect.format_changes(result))
    if result.get("version") and a.write_params:
        save_params(result["params"], a.write_params)
        print(f"Wrote {a.write_params}")


def cmd_scan(a) -> None:
    from .congress import bias, load_rows
    from .scanner import scan, write_watchlist

    cb = bias(load_rows(a.congress)) if a.congress else None
    hits = scan(make_provider(a.provider, a.data, a.seed), _symbols(a.symbols), cb)
    for h in hits:
        if "error" in h:
            print(f"{h['symbol']:<8} error: {h['error']}")
        else:
            print(
                f"{h['symbol']:<8} score {h['score']:>6.2f}  ATR {h['atr_pct']:.1f}%  rvol {h['rvol']:.2f}  "
                f"gap {h['gap_pct']:+.1f}%  {' '.join(h['tags'])}"
            )
    write_watchlist(hits, a.out)
    print(f"Wrote {a.out}")


def cmd_log_trade(a) -> None:
    tracker = Tracker(a.db or DEFAULT_DB)
    tid = tracker.log_manual_trade(
        symbol=a.symbol.upper(),
        asset_class=a.asset_class,
        side=a.side,
        setup=a.setup,
        entry_time=a.entry_time,
        exit_time=a.exit_time,
        entry_price=a.entry,
        exit_price=a.exit,
        initial_stop=a.stop,
        target_price=a.target,
        qty=a.qty,
        point_value=a.point_value,
        pnl_usd=(a.exit - a.entry)
        * (1 if a.side == "long" else -1)
        * a.qty
        * a.point_value
        - a.fees,
        fees_usd=a.fees,
        exit_reason=a.exit_reason,
        planned_rr=abs(a.target - a.entry) / abs(a.entry - a.stop),
        mfe_r=a.mfe_r,
        context={
            "htf_bias": a.htf_bias,
            "zone": a.zone,
            "zones": [a.zone] if a.zone else [],
            "notes": a.notes,
        },
    )
    print(
        f"Logged trade #{tid}. Run `python -m daytrader review` to see it in the analysis."
    )


def cmd_export(a) -> None:
    n = Tracker(a.db or DEFAULT_DB).export_csv(a.out)
    print(f"Exported {n} trades to {a.out}")


def cmd_halt(a) -> None:
    os.makedirs("state", exist_ok=True)
    with open(os.path.join("state", "HALT"), "w") as fh:
        fh.write((a.reason or "manual halt") + "\n")
    print("Kill switch ON: no new entries until `python -m daytrader resume`.")


def cmd_resume(_a) -> None:
    path = os.path.join("state", "HALT")
    if os.path.exists(path):
        os.remove(path)
    print("Kill switch OFF.")


def cmd_compare(a) -> None:
    from .feeds import compare_bars
    from .instruments import get_instrument

    left = make_provider(a.provider, a.data, a.seed)
    right = make_provider(a.against, a.against_data, a.seed)
    for sym in _symbols(a.symbols):
        tick = get_instrument(sym).tick_size
        r = compare_bars(
            left.bars(sym, interval_min=a.interval, days=a.days),
            right.bars(sym, interval_min=a.interval, days=a.days),
            tick,
        )
        print(f"{sym}: {a.provider} vs {a.against}")
        for k, v in r.items():
            print(f"   {k:<22} {v}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="daytrader", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp, symbols="ES,NQ,AAPL"):
        sp.add_argument("--symbols", default=symbols)
        sp.add_argument("--params", help="JSON file overriding the defaults")
        sp.add_argument(
            "--provider",
            default="synthetic",
            choices=[
                "synthetic",
                "csv",
                "tradingview",
                "ninjatrader",
                "webull",
                "databento",
                "massive",
                "yahoo",
            ],
        )
        sp.add_argument(
            "--data",
            help="folder of exports for --provider csv/tradingview/ninjatrader",
        )
        sp.add_argument("--days", type=int, default=40)
        sp.add_argument("--seed", type=int, default=7)
        sp.add_argument(
            "--db", help=f"tracker database (default {DEFAULT_DB} for live commands)"
        )

    sp = sub.add_parser("backtest", help="replay bars through the engine")
    common(sp)
    sp.add_argument("--fresh", action="store_true", help="delete --db first")
    sp.set_defaults(fn=cmd_backtest)

    sp = sub.add_parser(
        "compare", help="check one data source against another, bar by bar"
    )
    common(sp)
    sp.add_argument(
        "--against",
        required=True,
        choices=[
            "synthetic",
            "csv",
            "tradingview",
            "ninjatrader",
            "webull",
            "databento",
            "massive",
            "yahoo",
        ],
    )
    sp.add_argument("--against-data", help="export folder for --against")
    sp.add_argument("--interval", type=int, default=5)
    sp.set_defaults(fn=cmd_compare)

    sp = sub.add_parser("demo", help="synthetic end-to-end run")
    common(sp)
    sp.set_defaults(fn=cmd_demo)

    sp = sub.add_parser(
        "walkforward", help="fixed params vs. autocorrect on the same data"
    )
    common(sp)
    sp.add_argument(
        "--review-every", type=int, default=5, help="trading days between reviews"
    )
    sp.add_argument("--mode", default="auto", choices=["auto", "propose"])
    sp.set_defaults(fn=cmd_walkforward)

    sp = sub.add_parser("paper", help="live paper trading on delayed Yahoo bars")
    common(sp, "ES,NQ")
    sp.set_defaults(provider="yahoo")
    sp.add_argument("--poll", type=int, default=20)
    sp.set_defaults(fn=cmd_paper)

    sp = sub.add_parser("review", help="analyze the trade journal, label every loss")
    sp.add_argument("--db")
    sp.add_argument("--params")
    sp.add_argument("--since")
    sp.add_argument("-v", "--verbose", action="store_true")
    sp.set_defaults(fn=cmd_review)

    sp = sub.add_parser(
        "autocorrect", help="propose / apply / roll back parameter fixes"
    )
    common(sp)
    sp.add_argument("--mode", default="auto", choices=["auto", "propose", "off"])
    sp.add_argument(
        "--validate-provider",
        choices=["synthetic", "csv", "yahoo"],
        help="bars used to validate tuning changes out of sample",
    )
    sp.add_argument("--rollback", action="store_true")
    sp.add_argument("--history", action="store_true")
    sp.add_argument(
        "--write-params", help="also write the new parameters to this JSON file"
    )
    sp.set_defaults(fn=cmd_autocorrect)

    sp = sub.add_parser("scan", help="rank a watchlist; writes watchlist.json")
    common(sp, "AAPL,MSFT,NVDA,TSLA,AMD,META,AMZN,SPY,QQQ")
    sp.add_argument(
        "--congress", help="rows from /trader-pelosi (json or csv) to bias the ranking"
    )
    sp.add_argument("--out", default=os.path.join("state", "watchlist.json"))
    sp.set_defaults(fn=cmd_scan)

    sp = sub.add_parser("log-trade", help="add a trade you took by hand to the journal")
    sp.add_argument("--db")
    sp.add_argument("--symbol", required=True)
    sp.add_argument("--side", choices=["long", "short"], required=True)
    sp.add_argument("--entry", type=float, required=True)
    sp.add_argument("--exit", type=float, required=True)
    sp.add_argument("--stop", type=float, required=True)
    sp.add_argument("--target", type=float, required=True)
    sp.add_argument("--qty", type=int, default=1)
    sp.add_argument("--point-value", type=float, default=1.0)
    sp.add_argument("--asset-class", default="stock", choices=["stock", "future"])
    sp.add_argument("--setup", default="manual")
    sp.add_argument("--entry-time", required=True)
    sp.add_argument("--exit-time", required=True)
    sp.add_argument(
        "--exit-reason",
        default="manual",
        choices=["stop", "target", "manual", "flat_by"],
    )
    sp.add_argument("--fees", type=float, default=0.0)
    sp.add_argument(
        "--mfe-r",
        type=float,
        default=None,
        help="best open profit in R before the exit",
    )
    sp.add_argument("--htf-bias", default="none", choices=["bull", "bear", "none"])
    sp.add_argument("--zone", default="")
    sp.add_argument("--notes", default="")
    sp.set_defaults(fn=cmd_log_trade)

    sp = sub.add_parser("export", help="journal to CSV")
    sp.add_argument("--db")
    sp.add_argument("--out", default="trades.csv")
    sp.set_defaults(fn=cmd_export)

    sp = sub.add_parser("halt", help="kill switch: block new entries")
    sp.add_argument("--reason")
    sp.set_defaults(fn=cmd_halt)
    sp = sub.add_parser("resume", help="turn the kill switch off")
    sp.set_defaults(fn=cmd_resume)
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    args.fn(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
