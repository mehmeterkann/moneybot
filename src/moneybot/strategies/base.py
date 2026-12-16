from abc import ABC,abstractmethod
from moneybot.core.types import Bar,Signal

class Strategy(ABC):

    @property
    @abstractmethod
    def warmup_bars(self)->int:
        ""

    @abstractmethod
    def on_bar(self,bar:Bar)->Signal|None:
        ""