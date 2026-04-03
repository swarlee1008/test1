import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

class MarketDataEngine:
    def __init__(self):
        # Default tickers for Global Market Briefing
        self.default_tickers = {
            "S&P 500": "^GSPC",
            "Nasdaq": "^IXIC",
            "Dow Jones": "^DJI",
            "US 10Y Yield": "^TNX",
            "Gold": "GC=F",
            "WTI Crude": "CL=F",
            "USD/KRW": "KRW=X",
            "Bitcoin": "BTC-USD",
            "NVIDIA": "NVDA"
        }

    def fetch_market_data(self, tickers=None):
        """Fetch daily data for a list of tickers and return a summary dataframe."""
        if tickers is None:
            tickers = self.default_tickers
        
        results = []
        for name, symbol in tickers.items():
            try:
                ticker = yf.Ticker(symbol)
                # Fetch last 5 days to ensure we have enough data for prev close calculation
                hist = ticker.history(period="5d")
                
                if hist.empty:
                    continue
                
                # Get last two valid close prices
                last_close = hist['Close'].iloc[-1]
                prev_close = hist['Close'].iloc[-2]
                
                change = last_close - prev_close
                pct_change = (change / prev_close) * 100
                
                results.append({
                    "Asset": name,
                    "Symbol": symbol,
                    "Price": round(last_close, 2),
                    "Change": round(change, 2),
                    "Change (%)": round(pct_change, 2),
                    "High": round(hist['High'].iloc[-1], 2),
                    "Low": round(hist['Low'].iloc[-1], 2),
                    "Volume": int(hist['Volume'].iloc[-1]) if 'Volume' in hist.columns else 0
                })
            except Exception as e:
                print(f"Error fetching {symbol}: {e}")
                continue
                
        return pd.DataFrame(results)

    def get_historical_data(self, symbol, period="1mo"):
        """Fetch historical data for charting."""
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period=period)
            return hist
        except Exception as e:
            print(f"Error fetching historical for {symbol}: {e}")
            return pd.DataFrame()

    def get_market_news(self, symbol="^GSPC", count=5):
        """Fetch latest news for a given symbol."""
        try:
            ticker = yf.Ticker(symbol)
            news = ticker.news
            return news[:count] if news else []
        except Exception as e:
            print(f"Error fetching news for {symbol}: {e}")
            return []

if __name__ == "__main__":
    # Test
    engine = MarketDataEngine()
    df = engine.fetch_market_data()
    print(df)
