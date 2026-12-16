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
    quantity:Decimal=Decimal(0)
    position:Position = Position.FLAT
    mark_price:Decimal = Decimal(0)

    @property
    def equity(self)->Decimal:
        return self.cash + self.quantity*self.mark_price

    @property
    def max_notional(self)->Decimal:
        return self.cash/(1+self.commission_rate)

    def open_long(self,notional:Decimal, price:Decimal)->Fill:
        fee = notional*self.commission_rate
        if notional+fee > self.cash:
            raise ValueError("Insufficient Money")
        self.cash-=notional+fee
        self.quantity=notional/price
        self.position = Position.LONG
        return Fill(side="BUY",price=price,quantity=self.quantity,commission=fee)

    def close_long(self,price:Decimal)->Fill:
        qty,gross=self.quantity,self.quantity*price
        fee = gross*self.commission_rate
        self.cash+=gross-fee
        self.quantity,self.position=Decimal(0),Position.FLAT
        return Fill(side="SELL",price=price,quantity=qty,commission=fee)
