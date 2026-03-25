from datetime import timedelta

class TradeEngine:
    def __init__(self,client) -> None:
        self.client = client

    def get_nearest_expiry(self,date):
        # 
        days_ahead = 4 - date.weekday()
        if days_ahead < 0:
            days_ahead += 7
        
        expiry = date + timedelta(days=days_ahead)
        return expiry.strftime("%Y-%m-%d")
    
    def get_strikes(self,spot_price):
        atm = round(spot_price/5) * 5
        return{
            "atm": atm,
            "otm_put": atm - 5,   # for momentum
            "itm_put": atm + 5 
        }
    
    def choose_strike_type(self,breakdown_strength):
        if breakdown_strength > 0.003:
            return "otm_put"   # strong move → explosive
        elif breakdown_strength > 0.001:
            return "atm"       # normal move → balanced
        else:
            return "itm_put"

    def get_option_contracts(self,underlying,expiry,strike):
        contracts = []

        for c in self.client.list_options_contracts(
            underlying_ticker=underlying,
            contract_type="put",
            expiration_date=expiry,
            limit=1000
        ):
            if c.strike_price == strike:
                contracts.append(c)
        return contracts
    
    def select_best_contract(self,contracts,spot_price):
        if not contracts:
            return None
        
        return min(contracts,key=lambda x: abs(x.strike_price - spot_price))
    
    def generate_trade(self, ticker, spot_price, timestamp,breakdown_strength):
        expiry = self.get_nearest_expiry(timestamp)
        strikes = self.get_strikes(spot_price)

        strike_type = self.choose_strike_type(breakdown_strength)
        strike = strikes[strike_type]
        

        contracts = self.get_option_contracts(ticker, expiry, strike)

        best = self.select_best_contract(contracts, spot_price)

        if not best:
            return None

        trade = {
            "type": "PUT",
            "underlying": ticker,
            "strike": best.strike_price,
            "expiry": expiry,
            "option_ticker": best.ticker,
            "spot_price": spot_price
        }

        return trade