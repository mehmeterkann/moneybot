import asyncio
import json
import logging
from decimal import Decimal
from typing import AsyncGenerator,Dict,Any
import websockets

logger = logging.getLogger(__name__)
WS_BASE_URL = "wss://stream.binance.com:443/ws"

async def stream_klines(symbol:str,timeframe:str)->AsyncGenerator[Dict[str,Any],None]:

    stream_name = f"{symbol.lower()}@kline_{timeframe}"
    url = f"{WS_BASE_URL}/{stream_name}"

    while True:
        try:
            logger.info("WebSocket is trying to connect: %s",url)
            async with websockets.connect(url,ping_interval=20,ping_timeout=20) as ws:
                logger.info("WebSocket has been connected.")
                async for message in ws:
                    data = json.loads(message)
                    k= data.get("k",{})
                    yield {
                        "symbol" : k.get("s"),
                        "timeframe" : k.get("i"),
                        "open_time" : k.get("t"),
                        "close_time": k.get("T"),
                        "open": Decimal(k.get("o")),
                        "high" : Decimal(k.get("h")),
                        "low" : Decimal(k.get("l")),
                        "close" : Decimal(k.get("c")),
                        "volume":Decimal(k.get("v")),
                        "is_closed":k.get("x",False)    

                    }
        except (websockets.ConnectionClosedError,websockets.ConnectionClosedOK) as e:
            logger.warning("WebSocket has been closed (%s).Reconnecting...",e)
            await asyncio.sleep(3)
        except Exception as e:
            logger.error("Undefined error has occured %s. Trying again after 5 sec.",e)
            await asyncio.sleep(5)
