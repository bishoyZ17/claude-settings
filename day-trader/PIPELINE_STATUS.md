# PIPELINE_STATUS — day-trader

Current stage: **7 (Test Coverage)** → next checkpoint: real-data validation (Stage 8/9 gate)

## Override log
- 2026-12-06: Stages 1–4 combined. The user asked directly for working code ("build me a code that
  includes all possible skills..."). Concept, scope and architecture were decided inline and are recorded below.

## Concept (Stage 1)
Automated day-trading engine for futures and stocks that journals every trade, explains every loss
and corrects its parameters from evidence, for a solo trader using the /trader-* skills.

## Scope fence (Stage 2)
In: 4 setups (ICT sweep→FVG, ICT OTE, ORB, VWAP pullback), risk gate, sizing, paper broker, backtest/
walk-forward, SQLite tracker, mistake analyzer, guarded autocorrect, scanner, news guard, congress bias, CLI.
Not yet: live broker order placement (stays with /trader-broker approvals), partial exits, options,
Senate disclosures, tick/orderflow data, a web dashboard.

## Decisions
- Paper only. No code path sends real orders.
- Conservative fills (stop-first on ambiguous bars, no target credit on a limit-fill bar).
- Autocorrect may only reduce risk automatically; tuning changes need out-of-sample validation.

## Verification
- 29 pytest tests green (incl. no-look-ahead truncation test).
- scripts/noedge_check.py on random-walk data: see the PR description for the result.
- Real-data backtest: NOT run here (the sandbox cannot reach Yahoo). Owed on the user's machine.
