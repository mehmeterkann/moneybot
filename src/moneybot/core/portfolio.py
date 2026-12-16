from dataclasses import dataclass
from decimal import Decimal

from moneybot.core.types import Position

@dataclass(frozen=True,slots=True)
class Fill:
    side:str
    price:Decimal
    quantity:Decimal
    commission:Decimal


@dataclass
class Portfolio:
    cash:Decimal
    commission_rate:Decimal=Decimal("0.001")
    max_leverage : Decimal = Decimal(1)
    quantity:Decimal=Decimal(0)
    mark_price:Decimal = Decimal(0)

    def __post_init__(self)->None:
        if self.max_leverage !=1:
            raise NotImplementedError("Liquidation is not modelled yet; use 1x")

    @property
    def position(self)->Position:
        if self.quantity>0:
            return Position.LONG
        return Position.SHORT if self.quantity<0 else Position.FLAT


    @property
    def equity(self)->Decimal:
        return self.cash + self.quantity*self.mark_price

    @property
    def max_notional(self)->Decimal:
        return self.equity*self.max_leverage/(1+self.commission_rate)

    def open(self,side:Position,notional:Decimal, price:Decimal)->Fill:
        if side is Position.FLAT or self.quantity !=0:
            raise ValueError("Open needs LONG/SHORT and a flat portfolio")
        
        fee = notional*self.commission_rate
        if notional+fee > self.equity*self.max_leverage:
            raise ValueError("Exceeds Leverage Limit")
        sign = 1 if side is Position.LONG else -1
        self.cash-=sign*notional+fee
        self.quantity=sign*notional/price
        return Fill(side="BUY" if sign>0 else "SELL",price=price,quantity=abs(self.quantity),commission=fee)

    def close(self,price:Decimal)->Fill:
        if self.quantity ==0:
            raise ValueError("No open position")
        qty=self.quantity
        fee = abs(qty)*price*self.commission_rate

        self.cash+=qty*price-fee
        self.quantity=Decimal(0)
        return Fill(side="SELL" if qty>0 else "BUY",price=price,quantity=abs(qty),commission=fee)
