from datetime import datetime, timedelta, timezone
from decimal import Decimal as D

from moneybot.backtest.engine import BacktestConfig, run_backtest
from moneybot.core.types import Bar
from moneybot.strategies.sma_cross import SmaCross

t0 = datetime(2024, 1, 1, tzinfo=timezone.utc)
prices = [10, 10, 10, 10, 10, 11, 12, 13, 12, 10, 8, 7]
bars = []
for i, p in enumerate(prices):
    ts = t0 + timedelta(hours=i)
    bars.append(Bar("BTCUSDT", "1h", ts, ts + timedelta(minutes=59),
                    D(p), D(p), D(p), D(p), D(1)))

res = run_backtest(bars, SmaCross(fast=3, slow=5), BacktestConfig())
for f in res.fills:
    print(f)
print("points:", len(res.equity_curve), "final equity:", res.equity_curve[-1][1])