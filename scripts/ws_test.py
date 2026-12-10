import asyncio
from moneybot.exchange.ws import stream_klines
import logging

async def main():
    print("BTCUSDT 1m canli veri dinleniyor (Durdurmak icin Ctrl+C)...")
    async for candle in stream_klines("BTCUSDT", "1m"):
        durum = "KAPANDI (SAVED)" if candle["is_closed"] else "akiyor..."
        print(f"[{candle['symbol']} {candle['timeframe']}] Fiyat: {candle['close']} | Mum Durumu: {durum}")

logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s    ")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nTest durduruldu.")