import asyncio
import logging
import sys
import time
from datetime import datetime,timezone

from sqlalchemy.dialects.postgresql import insert

from moneybot.db.models import Candle
from moneybot.db.session import SessionLocal , engine
from moneybot.exchange.ws import stream_klines
from moneybot.data.backfill import TF_MS , backfill_from

logger = logging.getLogger(__name__)


def _ts(ms:int)->datetime:
    return datetime.fromtimestamp(ms/1000,tz=timezone.utc)


def to_row(c:dict)->dict:
    return {
        "symbol" : c["symbol"],
        "timeframe": c["timeframe"],
        "open_time" :_ts(c["open_time"]),
        "close_time": _ts(c["close_time"]),
        "open": c["open"],"high":c["high"],
        "low":c["low"],"close":c["close"],
        "volume":c["volume"],"trade_count":c["trade_count"]
    }


async def producer(queue:asyncio.Queue,symbol:str,timeframe:str)->None:
    async for c in stream_klines(symbol,timeframe):
        if c["is_closed"]:
            await queue.put(c)


async def consumer(queue:asyncio.Queue)->None:
    while True:
        c = await queue.get()
        try:
            async with SessionLocal() as db:
                stmt = insert(Candle).values(to_row(c)).on_conflict_do_nothing()
                await db.execute(stmt)
                await db.commit()
            logger.info("Saved %s %s close=%s",c["symbol"],c["timeframe"],c["close"])
        except Exception:
            logger.exception("DB write failed for candle %s",c["open_time"])
        finally:
            queue.task_done()


async def reconciler(symbol:str,timeframe:str,every_s: int=300)->None:
    lookback =5000
    while True:
        try:
            start_ms= int(time.time()*1000)-lookback*TF_MS[timeframe]
            n= await backfill_from(symbol=symbol,timeframe=timeframe,start_ms=start_ms)
            logger.info("Reconcile: %d missing candles have been added",n)
        except Exception:   
            logger.info("Reconcile has failed, Retrying in next time.")
            lookback = 500
            await asyncio.sleep(every_s)

async def main()->None:
    logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s")
    symbol,timeframe = sys.argv[1],sys.argv[2]
    queue: asyncio.Queue = asyncio.Queue(maxsize=1000)
    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(producer(queue=queue,symbol=symbol,timeframe=timeframe))
            tg.create_task(consumer(queue=queue))
            tg.create_task(reconciler(symbol=symbol,timeframe=timeframe))
    finally:
        await engine.dispose()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass