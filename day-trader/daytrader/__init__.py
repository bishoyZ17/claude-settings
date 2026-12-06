"""daytrader: an automated day-trading research and paper-trading engine.

Pipeline (mirrors the /trader-* skills):
    scanner -> news guard -> strategies (entry) -> exits -> risk -> budget
    -> broker (paper) -> tracker -> analyzer -> autocorrect

Paper trading only. Nothing in this package sends an order to a real broker.
"""

__version__ = "0.1.0"
