from collections.abc import Iterable
from dataclasses import dataclass,field
from datetime import datetime
from decimal import Decimal

from moneybot.core.execution import slipped_price
from moneybot.core.portfolio import Fill,Portfolio
from moneybot.core.sizing import risk_based_notional
from moneybot.core.types import Bar,Position
from moneybot.strategies.base import Strategy


@dataclass(frozen=True)
class BacktestConfig:
    cash:Decimal = Decimal(1000)
    commission_rate:Decimal =Decimal("0.001")
    slippage_bps:Decimal=Decimal(5)
    risk_pct:Decimal=Decimal("0.01")
    stop_pct:Decimal=Decimal("0.02")

@dataclass
class BacktestResult:
    equity_curve :list[tuple[datetime,Decimal]] = field(default_factory=list)
    fills: list[Fill] = field(default_factory=list)


def _rebalance(pf:Portfolio,target:Position,price:Decimal,cfg:BacktestConfig)->list[Fill]:
    fills:list[Fill] = []
    if pf.position is not Position.FLAT:
        side = "SELL" if pf.position is Position.LONG else "BUY"
        fills.append(pf.close(slipped_price(price,side,cfg.slippage_bps)))
    if target is not Position.FLAT:
        side = "BUY" if target is Position.LONG else "SELL"
        notional = risk_based_notional(pf.equity,cfg.risk_pct,cfg.stop_pct,pf.max_notional)
        fills.append(pf.open(target,notional,slipped_price(price,side,cfg.slippage_bps)))
    return fills

def run_backtest(bars:Iterable[Bar],strategy:Strategy,cfg:BacktestConfig)->BacktestResult:
    pf=Portfolio(cash=cfg.cash,commission_rate=cfg.commission_rate)
    result = BacktestResult()
    pending:Position|None=None
    for bar in bars:
        if pending is not None:
            result.fills += _rebalance(pf,pending,bar.open,cfg)
            pending=None
        pf.mark_price=bar.close
        result.equity_curve.append((bar.close_time,pf.equity))
        signal = strategy.on_bar(bar)
        if signal is not None and signal.target != pf.position:
            pending=signal.target
    return result