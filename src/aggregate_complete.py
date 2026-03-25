from dotenv import load_dotenv
from massive import RESTClient
import os 
from datetime import datetime
from trade_engine import TradeEngine
import pytz

load_dotenv()
key = os.getenv("MASSIVE_API_KEY")
client = RESTClient(key)

tz = pytz.timezone("US/Eastern")

start = tz.localize(datetime(2026, 3, 24, 9, 30))
end   = tz.localize(datetime(2026, 3, 24, 10, 30))

from_ts = int(start.timestamp() * 1000)
to_ts   = int(end.timestamp() * 1000)

aggs = []
for a in client.list_aggs(
    ticker="MSFT",
    multiplier=5,
    timespan="minute",
    from_=from_ts,
    to=to_ts,
):
    aggs.append(a)

# ENGINEEE

engine = TradeEngine(client)

session_low = None 

for i, candle in enumerate(aggs):
    close = candle.close 
    low = candle.low 
    ts = candle.timestamp / 1000  # convert ms → sec
    dt = datetime.fromtimestamp(ts, tz)

    print(f"\nCandle {i}: Close={close}, Low={low}")

    if session_low is None:
        session_low = low 
        print(f"Initialize session_low = {session_low}")
        continue

    if close < session_low * (1 - 0.001):
        print("========BREAKDOWN SIGNAL TRIGGERED==========")

        breakdown_strength = (session_low - close) /session_low
        trade = engine.generate_trade(
            ticker="MSFT",
            spot_price=close,
            timestamp=dt,
            breakdown_strength=breakdown_strength
        )

        if trade:
            print("\n =======TRADE RECOMMENDATION:==============")
            for k, v in trade.items():
                print(f"{k}: {v}")

    session_low = min(session_low, low)
    print(f"Updated session_low = {session_low}")