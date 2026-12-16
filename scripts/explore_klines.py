import json
from datetime import datetime,timezone
from decimal import Decimal
from urllib.request import urlopen

URL = "https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=1h&limit=5000"

with urlopen(URL,timeout=10) as resp:
    rows = json.load(resp)
print(f"Limit: {len(rows)}")
for row in rows:
    open_time = datetime.fromtimestamp(row[0]/1000,tz=timezone.utc)
    o,h,low,c,v = (Decimal(x) for x in row[1:6])
    print(f"{open_time:%Y-%m-%d %H:%M} UTC O={o}, H={h}, L={low}, C={c}, V={v}")

last=rows[-1]
now_ms = datetime.now(timezone.utc).timestamp()*1000

print("Has The Last Candle Been Closed?", "Closed" if last[6]<now_ms else"Not Closed" )