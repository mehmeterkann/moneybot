import asyncio
import json
import logging
from decimal import Decimal
from typing import AsyncGenerator,Dict,Any
import websockets
import random

logger = logging.getLogger(__name__)
WS_BASE_URL = "wss://stream.binance.com:443/ws"
BACKOFF_START = 1.0
BACKOFF_MAX = 60.0

def next_delay(current:float)->float:
    return min(current*2,BACKOFF_MAX)

async def stream_klines(symbol:str,timeframe:str)->AsyncGenerator[Dict[str,Any],None]:

    stream_name = f"{symbol.lower()}@kline_{timeframe}"
    url = f"{WS_BASE_URL}/{stream_name}"
    delay = BACKOFF_START

    while True:
        try:
            logger.info("WebSocket is trying to connect: %s",url)
            async with websockets.connect(url,ping_interval=20,ping_timeout=20) as ws:
                logger.info("WebSocket has been connected.")
                async for message in ws:
                    delay = BACKOFF_START
                    data = json.loads(message)
                    k= data.get("k",{})
                    if not k :
                        continue
                    yield {
                        "symbol" : k["s"],
                        "timeframe" : k["i"],
                        "open_time" : k["t"],
                        "close_time": k["T"],
                        "open": Decimal(k["o"]),
                        "high" : Decimal(k["h"]),
                        "low" : Decimal(k["l"]),
                        "close" : Decimal(k["c"]),
                        "volume":Decimal(k["v"]),
                        "trade_count": k["n"],
                        "is_closed":k.get("x",False)    

                    }
            logger.warning("WebSocket closed by server.")
        except Exception as e:
            logger.error("WebSocket error: %s",e)
        wait = delay*random.uniform(0.5,1)
        logger.info("Reconnecting in %.1f s",wait)
        await asyncio.sleep(wait)
        delay = next_delay(delay)
        
