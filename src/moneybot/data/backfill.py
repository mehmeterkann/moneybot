import asyncio
import sys
import time

import aiohttp
from sqlalchemy.dialects.postgresql import insert

from moneybot.db.models import Candle
from moneybot.db.session import SessionLocal,engine
from moneybot.exchange.rest import fetch_klines,row_to_candle

TF_MS ={"1m":60_000,"5m":300_000,"15m":900_000,"1h":3_600_000,"4h":14_400_000,"1d":86_400_000}

async def backfill_from(symbol:str,timeframe:str,start_ms:int)->int:
    now_ms = int(time.time()*1000)
    cursor = start_ms
    total = 0
    async with aiohttp.ClientSession() as http, SessionLocal() as db:
        while cursor<now_ms:
            rows= await fetch_klines(http,symbol,timeframe,cursor)
            if not rows:
                break
            closed = [r for r in rows if r[6] < now_ms]
            if closed:
                stmt = insert(Candle).values([row_to_candle(symbol,timeframe,r) for r in closed])
                result = await db.execute(stmt.on_conflict_do_nothing())
                await db.commit()
                total += result.rowcount
            cursor = rows[-1][0] + TF_MS[timeframe]
            await asyncio.sleep(0.2)
    return total

async def backfill(symbol:str,timeframe:str,days:int)->int:
    start_ms = int(time.time()*1000)-days*86_400_000
    return await backfill_from(symbol=symbol,timeframe=timeframe,start_ms=start_ms)

async def main() -> None:
    symbol,timeframe,days = sys.argv[1],sys.argv[2],int(sys.argv[3] )
    n= await backfill(symbol=symbol,timeframe=timeframe,days=days)
    print(f"{symbol} {timeframe}: {n} new candles have been written.")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())

    