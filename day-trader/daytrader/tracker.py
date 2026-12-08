"""Trade tracker: every signal, fill, exit and parameter change, in one SQLite file.

The analyzer and autocorrect read ONLY from here, so the same review works for
backtests, paper trading, and trades you log by hand (see `log_manual_trade`).
"""

from __future__ import annotations

import csv
import json
import os
import sqlite3
from typing import Any

import pandas as pd

from .models import jsonable

SCHEMA = """
CREATE TABLE IF NOT EXISTS trades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT, asset_class TEXT, side TEXT, setup TEXT, param_version INTEGER,
    signal_time TEXT, entry_time TEXT, exit_time TEXT,
    entry_price REAL, exit_price REAL, initial_stop REAL, final_stop REAL, target_price REAL,
    qty INTEGER, point_value REAL, risk_usd REAL, planned_rr REAL,
    pnl_usd REAL, pnl_r REAL, fees_usd REAL, mfe_r REAL, mae_r REAL, bars_held INTEGER,
    exit_reason TEXT, status TEXT,
    post_exit_best_r REAL, post_exit_target_hit INTEGER,
    labels TEXT, context TEXT
);
CREATE TABLE IF NOT EXISTS signals (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, symbol TEXT, setup TEXT, side TEXT,
    action TEXT, reason TEXT, rr REAL, context TEXT
);
CREATE TABLE IF NOT EXISTS param_versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, params TEXT, reason TEXT,
    parent INTEGER, status TEXT, changes TEXT
);
CREATE TABLE IF NOT EXISTS reviews (id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, report TEXT);
CREATE TABLE IF NOT EXISTS equity (ts TEXT, equity REAL);
"""

TRADE_COLUMNS = [
    "symbol",
    "asset_class",
    "side",
    "setup",
    "param_version",
    "signal_time",
    "entry_time",
    "exit_time",
    "entry_price",
    "exit_price",
    "initial_stop",
    "final_stop",
    "target_price",
    "qty",
    "point_value",
    "risk_usd",
    "planned_rr",
    "pnl_usd",
    "pnl_r",
    "fees_usd",
    "mfe_r",
    "mae_r",
    "bars_held",
    "exit_reason",
    "status",
    "post_exit_best_r",
    "post_exit_target_hit",
    "labels",
    "context",
]


def _ts(value: Any) -> str | None:
    if value is None:
        return None
    return pd.Timestamp(value).isoformat()


class Tracker:
    def __init__(self, path: str = ":memory:"):
        self.path = path
        if path != ":memory:" and not path.startswith("file:"):
            folder = os.path.dirname(path) or "."
            try:
                os.makedirs(folder, exist_ok=True)
            except OSError as exc:
                raise OSError(
                    f"cannot create tracker folder {folder!r}: {exc}"
                ) from exc
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)
        self.db.commit()

    def close(self) -> None:
        self.db.close()

    # --- trades --------------------------------------------------------------
    def open_trade(self, **f: Any) -> int:
        f.setdefault("status", "open")
        for k in ("signal_time", "entry_time"):
            f[k] = _ts(f.get(k))
        f["context"] = json.dumps(jsonable(f.get("context", {})))
        cols = [c for c in TRADE_COLUMNS if c in f]
        cur = self.db.execute(
            f"INSERT INTO trades ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
            [jsonable(f[c]) if c != "context" else f[c] for c in cols],
        )
        self.db.commit()
        return int(cur.lastrowid)

    def close_trade(self, trade_id: int, **f: Any) -> None:
        f["status"] = "closed"
        f["exit_time"] = _ts(f.get("exit_time"))
        cols = [c for c in TRADE_COLUMNS if c in f]
        self.db.execute(
            f"UPDATE trades SET {','.join(c + '=?' for c in cols)} WHERE id=?",
            [jsonable(f[c]) for c in cols] + [trade_id],
        )
        self.db.commit()

    def update_post_exit(self, trade_id: int, best_r: float, target_hit: bool) -> None:
        self.db.execute(
            "UPDATE trades SET post_exit_best_r=?, post_exit_target_hit=? WHERE id=?",
            (float(best_r), int(bool(target_hit)), trade_id),
        )
        self.db.commit()

    def set_labels(self, trade_id: int, labels: list[str]) -> None:
        self.db.execute(
            "UPDATE trades SET labels=? WHERE id=?", (json.dumps(labels), trade_id)
        )
        self.db.commit()

    def log_manual_trade(self, **f: Any) -> int:
        """Record a trade you took yourself so it gets the same review as the engine's."""
        f.setdefault("setup", "manual")
        f.setdefault("status", "closed")
        risk = (
            abs(f["entry_price"] - f["initial_stop"])
            * f.get("qty", 1)
            * f.get("point_value", 1.0)
        )
        f.setdefault("risk_usd", risk)
        if "pnl_usd" in f and "pnl_r" not in f and risk > 0:
            f["pnl_r"] = f["pnl_usd"] / risk
        f["exit_time"] = _ts(f.get("exit_time"))
        return self.open_trade(**f)

    def trades(
        self, status: str | None = "closed", since: str | None = None
    ) -> list[dict[str, Any]]:
        q, args = "SELECT * FROM trades WHERE 1=1", []
        if status:
            q += " AND status=?"
            args.append(status)
        if since:
            q += " AND entry_time>=?"
            args.append(since)
        rows = []
        for row in self.db.execute(q + " ORDER BY entry_time, id", args):
            d = dict(row)
            d["context"] = json.loads(d["context"]) if d.get("context") else {}
            d["labels"] = json.loads(d["labels"]) if d.get("labels") else []
            rows.append(d)
        return rows

    def trades_df(self, status: str | None = "closed") -> pd.DataFrame:
        return pd.DataFrame(self.trades(status))

    # --- signals, equity, reviews --------------------------------------------
    def log_signal(
        self,
        ts: Any,
        symbol: str,
        setup: str,
        side: str,
        action: str,
        reason: str = "",
        rr: float = 0.0,
        context: dict | None = None,
    ) -> None:
        self.db.execute(
            "INSERT INTO signals (ts,symbol,setup,side,action,reason,rr,context) VALUES (?,?,?,?,?,?,?,?)",
            (
                _ts(ts),
                symbol,
                setup,
                side,
                action,
                reason,
                float(rr),
                json.dumps(jsonable(context or {})),
            ),
        )
        self.db.commit()

    def signal_counts(self) -> list[dict[str, Any]]:
        q = "SELECT setup, action, COUNT(*) n FROM signals GROUP BY setup, action ORDER BY setup, action"
        return [dict(r) for r in self.db.execute(q)]

    def record_equity(self, ts: Any, equity: float) -> None:
        self.db.execute(
            "INSERT INTO equity (ts, equity) VALUES (?,?)", (_ts(ts), float(equity))
        )
        self.db.commit()

    def save_review(self, ts: Any, report: dict) -> None:
        self.db.execute(
            "INSERT INTO reviews (ts, report) VALUES (?,?)",
            (_ts(ts), json.dumps(jsonable(report))),
        )
        self.db.commit()

    # --- parameter versions -------------------------------------------------
    def save_params(
        self,
        params: dict,
        reason: str,
        parent: int | None = None,
        status: str = "active",
        changes: list[dict] | None = None,
        ts: Any = None,
    ) -> int:
        if status == "active":
            self.db.execute(
                "UPDATE param_versions SET status='retired' WHERE status='active'"
            )
        cur = self.db.execute(
            "INSERT INTO param_versions (ts, params, reason, parent, status, changes) VALUES (?,?,?,?,?,?)",
            (
                _ts(ts or pd.Timestamp.now(tz="UTC")),
                json.dumps(jsonable(params)),
                reason,
                parent,
                status,
                json.dumps(jsonable(changes or [])),
            ),
        )
        self.db.commit()
        return int(cur.lastrowid)

    def active_params(self) -> dict[str, Any] | None:
        row = self.db.execute(
            "SELECT * FROM param_versions WHERE status='active' ORDER BY id DESC LIMIT 1"
        ).fetchone()
        if row is None:
            return None
        d = dict(row)
        d["params"] = json.loads(d["params"])
        d["changes"] = json.loads(d["changes"] or "[]")
        return d

    def param_history(self) -> list[dict[str, Any]]:
        rows = self.db.execute(
            "SELECT id, ts, reason, parent, status, changes FROM param_versions ORDER BY id"
        )
        return [dict(r) for r in rows]

    def rollback(self) -> int | None:
        """Re-activate the parent of the active version. Returns the new active id."""
        cur = self.active_params()
        if not cur or not cur["parent"]:
            return None
        self.db.execute(
            "UPDATE param_versions SET status='rolled_back' WHERE id=?", (cur["id"],)
        )
        self.db.execute(
            "UPDATE param_versions SET status='active' WHERE id=?", (cur["parent"],)
        )
        self.db.commit()
        return int(cur["parent"])

    # --- export --------------------------------------------------------------
    def export_csv(self, path: str) -> int:
        rows = self.trades(status=None)
        with open(path, "w", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=["id"] + TRADE_COLUMNS)
            writer.writeheader()
            for r in rows:
                r = dict(r)
                r["context"] = json.dumps(r["context"])
                r["labels"] = json.dumps(r["labels"])
                writer.writerow(r)
        return len(rows)
