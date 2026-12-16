from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum

class Position(str,Enum):
    LONG="LONG"
    SHORT="SHORT"
    FLAT="FLAT"

@dataclass(frozen=True,slots=True)
class Bar:
    symbol:str
    timeframe:str
    open_time:datetime
    close_time:datetime
    open:Decimal
    high:Decimal
    low:Decimal
    close:Decimal
    volume:Decimal

    def __post_init__(self)->None:
        if self.open_time.tzinfo is None:
            raise ValueError("open_time timezone-aware must be UTC.")


@dataclass(frozen=True,slots=True)
class Signal:
    target: Position
    reason : str = ""