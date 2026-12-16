import asyncio
from decimal import Decimal as D

from moneybot.backtest.data import load_bars
from moneybot.backtest.engine import BacktestConfig,run_backtest
from moneybot.db.session import engine
from moneybot.strategies.sma_cross import SmaCross

SCENARIOS = [
    ("no costs",D(0),D(0)),
    ("commission only",D("0.001"),D(0)),
    ("commission+slippage",D("0.001"),D(5))
]

async def main()->None:
    bars = await load_bars("BTCUSDT","1h")
    await engine.dispose()
    for label,fee,bps in SCENARIOS:
        cfg = BacktestConfig(commission_rate=fee,slippage_bps=bps)
        res=run_backtest(bars,SmaCross(10,30),cfg)
        final =res.equity_curve[-1][1]
        paid = sum(f.commission for f in res.fills)
        print(f"{label:20} fills = {len(res.fills):4} fees= {paid:8.2f}"
              f"return = {(final/cfg.cash-1)*100:6.1f}%")

asyncio.run(main())