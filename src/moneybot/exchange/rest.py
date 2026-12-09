from datetime import datetime,timezone
from decimal import Decimal

import aiohttp

BASE_URL = "https://api.binance.com"

async def fetch_klines(http: aiohttp.ClientSession,symbol:str,timeframe:str,start_ms:int,limit:int = 1000)->list:
    params = {"symbol":symbol,"interval":timeframe,"startTime":start_ms,"limit":limit}
    timeout = aiohttp.ClientTimeout(total=10)
    async with http.get(f"{BASE_URL}/api/v3/klines",params=params,timeout=timeout) as resp:
        resp.raise_for_status()
        return await resp.json()

def _ts(ms:int)->datetime:
    return datetime.fromtimestamp(ms/1000,tz=timezone.utc)


def row_to_candle(symbol:str,timeframe:str,row:list,)->dict:
    return{
        "symbol":symbol, "timeframe":timeframe,
        "open_time":_ts(row[0]), "close_time":_ts(row[6]),
        "open":Decimal(row[1]), "high": Decimal(row[2]),
        "low":Decimal(row[3]), "close" : Decimal(row[4]),
        "volume": Decimal(row[5]), "trade_count":row[8]
    }