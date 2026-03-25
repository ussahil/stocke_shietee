from dotenv import load_dotenv
from massive import RESTClient
import os 
from datetime import datetime
import pytz

# OHLC
load_dotenv()
key=os.getenv("MASSIVE_API_KEY")

tz = pytz.timezone("US/Eastern")
start = tz.localize(datetime(2026,3,24,9,30))
end   = tz.localize(datetime(2026, 3, 24, 9, 35))
from_ts = int(start.timestamp() * 1000)
to_ts   = int(end.timestamp() * 1000)


client = RESTClient(key)


aggs = []
for a in client.list_aggs(
    ticker="MSFT",
    multiplier=1,
    timespan="minute",
    from_=from_ts,
    to=to_ts,
):
    
    aggs.append(a)

print(aggs)
