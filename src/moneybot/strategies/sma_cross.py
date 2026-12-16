from collections import deque
from decimal import Decimal
from itertools import islice

from moneybot.core.types import Bar,Position,Signal
from moneybot.strategies.base import Strategy

class SmaCross(Strategy):

    def __init__(self, fast:int = 10, slow:int = 30, allow_short:bool=False)->None:
        if fast>=slow:
            raise ValueError("Fast must be lower than slow!")
        self.fast,self.slow,self.allow_short=fast,slow,allow_short
        self._closses:deque[Decimal] = deque(maxlen=slow)

    @property
    def warmup_bars(self) -> int:
        return self.slow

    def on_bar(self, bar:Bar) -> Signal|None:
        self._closses.append(bar.close)

        if len(self._closses)<self.slow:
            return None 

        slow_sma = sum(self._closses)/self.slow
        fast_sma = sum(islice(self._closses,self.slow-self.fast,None))/self.fast

        if fast_sma>slow_sma:
            return Signal(Position.LONG,f"SMA{self.fast} > SMA{self.slow}")

        if fast_sma<slow_sma:
            target = Position.SHORT if self.allow_short else Position.FLAT
            return Signal(target,f"SMA{self.fast}<SMA{self.slow}")
        return None