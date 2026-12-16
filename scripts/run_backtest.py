import asyncio

from moneybot.backtest.data import find_gaps,load_bars
from moneybot.backtest.engine import BacktestConfig,run_backtest
from moneybot.db.session import engine
from moneybot.strategies.buy_hold import BuyAndHold
from moneybot.strategies.sma_cross import SmaCross

async def main()->None:
    bars=await load_bars("BTCUSDT","1h")
    await engine.dispose()
    if not bars:
        raise SystemExit("No data")
    gaps = find_gaps(bars)
    print(f"{len(bars)} bars {bars[0].open_time:%Y-%m-%d} -> {bars[-1].open_time:%Y-%m-%d}, gaps: {len(gaps)}")
    if gaps:
        raise SystemExit(f"Data has gaps,first: {gaps[0]}")
    print(f"raw BTC move: {(bars[-1].close/bars[0].close -1)*100:.1f}%")
    cfg = BacktestConfig()
    for name , s in [("buy&hold",BuyAndHold()),("sma long",SmaCross(10,30)),("sma 1/s",SmaCross(10,30,allow_short=True))]:
        final = run_backtest(bars,s,cfg).equity_curve[-1][1]
        print(f"{name:10} final= {final:.2f} return={(final/cfg.cash-1)*100:.1f}%")

asyncio.run(main())