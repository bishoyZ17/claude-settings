"""Honesty check: on random-walk data (no edge exists) the engine must NOT show profit.

If average R is clearly positive here, the backtester is leaking the future or
filling too kindly, and every other result it prints is untrustworthy.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from daytrader.analyzer import metrics
from daytrader.backtest import load_bars, run_backtest
from daytrader.config import load_params
from daytrader.data import SyntheticProvider
from daytrader.tracker import Tracker

symbols = ["AAPL", "MSFT", "NVDA", "AMD"]
days = int(sys.argv[1]) if len(sys.argv) > 1 else 40
all_trades = []
for seed in (101, 202, 303, 404):
    res = run_backtest(
        load_bars(SyntheticProvider(seed=seed), symbols, 5, days),
        load_params(),
        Tracker(),
    )
    m = res["metrics"]
    all_trades += res["trades"]
    print(
        f"seed {seed}: {m.get('trades', 0)} trades, avg {m.get('avg_r', 0):+.3f}R, total {m.get('total_r', 0):+.1f}R"
    )
m = metrics(all_trades)
print(
    f"POOLED: {m['trades']} trades | win {m['win_rate']:.0%} | avg {m['avg_r']:+.3f}R "
    f"(90% range {m['avg_r_ci'][0]:+.3f} to {m['avg_r_ci'][1]:+.3f}) | fees ${m['fees_usd']:.2f}"
)
print(
    "PASS: no fake edge"
    if m["avg_r_ci"][0] <= 0
    else "FAIL: profit on random data -> leakage or optimistic fills"
)
