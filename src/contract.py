from dotenv import load_dotenv
from massive import RESTClient
import os 

load_dotenv()
key=os.getenv("MASSIVE_API_KEY")

client = RESTClient(key)

contracts = client.list_options_contracts(
    underlying_ticker="MSFT",
    expiration_date_gte="2026-02-25"  # today
)

for c in contracts:
    print(c.ticker)
