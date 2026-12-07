"""Contract specs for futures and the default spec for stocks.

Commissions are APPROXIMATE round-number placeholders. Check them against your
broker before trusting any dollar figure the backtester prints.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Instrument:
    symbol: str
    asset_class: str  # "stock" | "future"
    tick_size: float = 0.01
    point_value: float = 1.0  # dollars per 1.00 of price, per share or per contract
    commission: float = 0.0  # dollars per share/contract per side
    data_symbol: str = ""  # symbol to ask the data provider for
    allow_short: bool = True

    def round_price(self, price: float) -> float:
        ticks = round(price / self.tick_size)
        return round(ticks * self.tick_size, 10)


# root, tick size, point value, commission/side (approx.), data symbol
_FUTURES_SPECS = [
    ("ES", 0.25, 50.0, 2.25, "ES=F"),
    ("MES", 0.25, 5.0, 0.75, "ES=F"),
    ("NQ", 0.25, 20.0, 2.25, "NQ=F"),
    ("MNQ", 0.25, 2.0, 0.75, "NQ=F"),
    ("YM", 1.0, 5.0, 2.25, "YM=F"),
    ("MYM", 1.0, 0.5, 0.75, "YM=F"),
    ("RTY", 0.1, 50.0, 2.25, "RTY=F"),
    ("M2K", 0.1, 5.0, 0.75, "RTY=F"),
    ("CL", 0.01, 1000.0, 2.50, "CL=F"),
    ("MCL", 0.01, 100.0, 0.85, "CL=F"),
    ("GC", 0.1, 100.0, 2.50, "GC=F"),
    ("MGC", 0.1, 10.0, 0.85, "GC=F"),
]

FUTURES = {
    root: Instrument(root, "future", tick, pv, comm, data, True)
    for root, tick, pv, comm, data in _FUTURES_SPECS
}


def get_instrument(
    symbol: str, stock_commission: float = 0.0, allow_short_stocks: bool = False
) -> Instrument:
    root = symbol.upper().replace("=F", "")
    if root in FUTURES:
        return FUTURES[root]
    sym = symbol.upper()
    return Instrument(
        sym, "stock", 0.01, 1.0, stock_commission, sym, allow_short_stocks
    )
