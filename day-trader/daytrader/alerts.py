"""Alerts: console, a JSON-lines log, and an optional webhook (Slack/Discord/ntfy-style)."""

from __future__ import annotations

import json
import os
import urllib.request
from datetime import datetime, timezone
from typing import Any


class Alerts:
    def __init__(
        self,
        log_path: str | None = None,
        webhook: str | None = None,
        console: bool = True,
    ):
        self.log_path = log_path
        self.webhook = webhook or os.environ.get("DAYTRADER_WEBHOOK")
        self.console = console

    def send(self, kind: str, message: str, **data: Any) -> None:
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if self.console:
            print(f"[{kind.upper()}] {message}", flush=True)
        if self.log_path:
            try:
                os.makedirs(os.path.dirname(self.log_path) or ".", exist_ok=True)
                with open(self.log_path, "a") as fh:
                    record = {"ts": stamp, "kind": kind, "message": message, **data}
                    fh.write(json.dumps(record, default=str) + "\n")
            except OSError:
                pass  # a full disk must not stop the trading loop
        if self.webhook and kind in ("fill", "exit", "halt", "review"):
            try:
                req = urllib.request.Request(
                    self.webhook,
                    data=json.dumps({"text": message}).encode(),
                    headers={"Content-Type": "application/json"},
                )
                urllib.request.urlopen(req, timeout=5).close()
            except OSError:
                pass  # an alert must never break the trading loop
