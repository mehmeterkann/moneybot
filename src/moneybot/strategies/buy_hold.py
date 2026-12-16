from moneybot.core.types import Bar,Signal,Position
from moneybot.strategies.base import Strategy

class BuyAndHold(Strategy):

    warmup_bars=0

    def __init__(self)->None:
        self._entered=False

    def on_bar(self,bar:Bar)->Signal|None:
        if self._entered:
            return None
        self._entered=True
        return Signal(Position.LONG,"buy&hold")
    