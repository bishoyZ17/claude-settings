# day-trader — automated day-trading engine (paper trading)

An end-to-end engine for futures (ES, NQ, YM, RTY, CL, GC and their micros) and US stocks.
It scans, finds ICT and classic setups on live bars, plans the stop and target, gates every
trade through risk limits, sizes it, and paper-trades it. Every trade goes into a journal.
Each loss gets a label that says why it happened, and parameters are corrected from that
evidence with guardrails.

> **Read this first.** No code can promise profit, this one included. Most day traders
> lose money. This engine makes losses small, makes mistakes visible, and stops repeating
> them. Whether a setup has an edge is decided by *your* real-data results over hundreds
> of trades, never by a demo. Nothing here sends orders to a real broker.

## How it maps to the `/trader-*` skills

| Skill | Module | What it adds |
|---|---|---|
| `/trader-scanner` | `scanner.py` | ATR%, rvol, gap, trend, 20d breakout ranking; writes the same `watchlist.json` shape |
| `/trader-news` | `news.py` | entry blackout around high-impact events (calendar JSON) |
| `/trader-entry` | `strategies.py` | 4 setups (below), long **and** short, bar-close confirmation |
| `/trader-exit` | `strategies.py`, `exits.py` | liquidity targets, breakeven, ATR trail, time stop, flat-by |
| `/trader-timemachine` | `backtest.py` | replays bars through the *same* engine used live |
| `/trader-risk` | `risk.py` | per-trade / daily loss, trades/day, streak stop, cooldown, drawdown kill switch |
| `/trader-budget` | `budget.py` | whole shares/contracts; refuses rather than shrinking below 1 |
| `/trader-broker` | `broker.py` | **paper** broker with conservative fills; real orders stay with `/trader-broker` |
| `/trader-alerts` | `alerts.py` | console, JSONL log, optional webhook (`DAYTRADER_WEBHOOK`) |
| `/trader-pelosi` | `congress.py` | congress disclosures as a *watchlist* bias only (filings lag up to 45 days) |
| *(new)* tracker | `tracker.py` | SQLite journal: signals, fills, exits, MFE/MAE, post-exit price, parameter versions |
| *(new)* analyst | `analyzer.py` | stats with confidence ranges, edge by setup/zone/trend, a mistake label per loss |
| *(new)* autocorrect | `autocorrect.py` | evidence-based parameter fixes, versioned, out-of-sample validated, reversible |

## Setups

- **ict_sweep_fvg**: liquidity sweep of PDH/PDL, overnight/Asia/London highs and lows, opening
  range, equal highs/lows or swing points → market structure shift → limit entry in the fresh
  fair value gap left by the displacement (consequent encroachment by default). Stop goes beyond the
  sweep wick. Target is the nearest opposing liquidity paying ≥ 2R. Run in the 03–04, 10–11 and 14–15
  NY windows, this is the "Silver Bullet" model.
- **ict_ote**: break of structure / CHoCH with an FVG in the leg → limit at the 70.5% retracement
  (OTE 62–79%), stop beyond the leg origin, target the leg extreme.
- **orb**: opening-range breakout on a bar *close*, volume check, stop at range mid (same rule as `/trader-entry`).
- **vwap_pullback**: trend continuation after a pullback to VWAP/20 EMA and a reclaim bar.

All setups respect kill zones, the higher-timeframe (1h) bias, premium/discount, the lunch
filter and the entry windows. Every parameter is in `daytrader/config.py`. Override any of them
with `--params my.json`.

On "Wolf Warrior": I have no reliable source for that trader's exact rules, so nothing here
claims to copy them. The four setups above are public, well-defined techniques.

## Why every loss gets a label

| Label | Meaning | Automatic fix (when the evidence is strong enough) |
|---|---|---|
| STOP_TOO_TIGHT | stopped out, then price reached the target | wider stop buffer (size shrinks to keep $ risk) — validated first |
| NO_BREAKEVEN | was +1R, ended a loss | breakeven at +1R — validated first |
| COUNTER_TREND | against the 1h trend | require alignment |
| OFF_SESSION | outside kill zones / at lunch | drop the losing zone |
| REVENGE_TRADE | within 15 min of a loss | longer cooldown |
| LOW_PARTICIPATION | relative volume < 0.8 | raise min rvol |
| LATE_ENTRY | last 45 min of the window | end the window earlier |
| BAD_ENTRY | never reached +0.25R | flags the setup; disabled if its whole range is negative |
| VALID_LOSS | none of the above | nothing — a loss inside the plan is the cost of the setup |

Autocorrect guardrails: minimum sample sizes, bootstrap confidence ranges, at most 3 changes
per run, risk is never raised, tuning changes must pass an out-of-sample backtest, every change is
a saved parameter version (`autocorrect --history`, `--rollback`).

## Use

```bash
cd day-trader
pip install numpy pandas pytest            # Python 3.10+
python -m pytest -q                          # 29 tests, incl. a no-look-ahead test
python scripts/noedge_check.py               # must say PASS: no fake edge

# Real data (Yahoo, free, delayed: 5m bars go back ~60 days)
python -m daytrader backtest --provider yahoo --symbols MES,MNQ --days 60 --db state/bt.db --fresh
python -m daytrader walkforward --provider yahoo --symbols MES,MNQ --days 60   # fixed vs. autocorrect

# Your own data: folder of <SYMBOL>.csv with timestamp,open,high,low,close,volume
python -m daytrader backtest --provider csv --data ./data --symbols ES,NQ

# Live paper trading (polls closed bars; reviews + autocorrects after the close)
python -m daytrader paper --symbols MES,MNQ
python -m daytrader review -v                # why each loss happened
python -m daytrader autocorrect --mode propose --validate-provider yahoo --symbols MES,MNQ
python -m daytrader log-trade --symbol ES --side long --entry 5000 --exit 4996 --stop 4996 \
    --target 5010 --entry-time "2026-12-07 10:05" --exit-time "2026-12-07 10:20" --exit-reason stop
python -m daytrader halt / resume            # kill switch
```

## Data sources

A 25k account trades the micros (MES/MNQ): one full ES/NQ contract risks more
than the $125 per-trade cap, so nearly every setup is refused.

| `--provider` | Source | What you need |
|---|---|---|
| `yahoo` | Free delayed Yahoo bars, 5m back ~60 days | nothing |
| `tradingview` | TradingView chart export (chart menu > Export chart data, ISO or UNIX time) | `--data` folder of `<SYMBOL>.csv` |
| `ninjatrader` | NinjaTrader 8: Tools > Historical Data > Export, Minute bars (UTC, end-of-bar stamps are converted) | `--data` folder with `MNQ 12-26.Last.txt` or `MNQ.txt` |
| `webull` | Webull OpenAPI futures and stock bars, 5m back up to 180 days | `WEBULL_APP_KEY`, `WEBULL_APP_SECRET` (and `WEBULL_ACCESS_TOKEN` if 2FA is on) in the environment |
| `csv` | Any `timestamp,open,high,low,close,volume` file | `--data` folder |

Free feeds print bad ticks; every source passes through `clean_bars()`, and
`compare` checks one source against another bar by bar before you trust a backtest:

```bash
python -m daytrader compare --provider yahoo --against tradingview --against-data ./tv --symbols MNQ --days 60
python -m daytrader compare --provider webull --against ninjatrader --against-data ./nt --symbols MES,MNQ --days 60
```

Webull futures use the dated front contract (MNQZ6), rolled 8 days before the
third Friday; set `WEBULL_CONTRACTS="MNQ=MNQH7"` to override, and for any
non-index future.

## The honest path to "does it make money"

1. `noedge_check.py` passes: the engine shows no profit where none exists.
2. Real-data backtest over 60+ days. Note the average R **and its range**, not just the total.
3. `walkforward` shows whether autocorrect helps *out of sample*.
4. Paper trade for 4–8 weeks / 100+ trades. Compare paper results with the backtest.
5. Only then, and only through `/trader-broker`'s per-order approval, use micros (MES/MNQ) at minimum size.

If step 2 or 4 shows an average R whose range includes zero, there is no proven edge. Keep the
money in the account.
