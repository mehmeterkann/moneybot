from datetime import datetime,timedelta
from itertools import pairwise

from sqlalchemy import select

from moneybot.core.types import Bar
from moneybot.data.backfill import TF_MS
from moneybot.db.models import Candle
from moneybot.db.session import SessionLocal


def to_bar(c:Candle)->Bar:
    return Bar(c.symbol,c.timeframe,c.open_time,c.close_time,
               c.open,c.high,c.low,c.close,c.volume)


async def load_bars(symbol:str,timeframe:str,start:datetime|None=None,
                    end:datetime|None =None)->list[Bar]:
    stmt=select(Candle).where(Candle.symbol ==symbol,Candle.timeframe==timeframe)
    if start:
       stmt= stmt.where(Candle.open_time>=start)
    if end:
       stmt = stmt.where(Candle.open_time<end)
    async with SessionLocal() as db:
       rows = (await db.scalars(stmt.order_by(Candle.open_time))).all()
    return [to_bar(r) for r in rows]

def find_gaps(bars:list[Bar])->list[tuple[datetime,datetime]]:
    if not bars:
      return []
    step = timedelta(milliseconds=TF_MS[bars[0].timeframe])
    return[(a.open_time,b.open_time) for a,b in pairwise(bars) if b.open_time-a.open_time != step]