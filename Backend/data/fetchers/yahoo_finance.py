import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import SUPPORTED_TICKERS, LOOKBACK_DAYS

# Fetch Current Stock Price 
def get_current_price(ticker: str) -> dict:
    try:
        stock = yf.Ticker(ticker)
        info  = stock.info

        return {
            "ticker":        ticker,
            "current_price": info.get("currentPrice") or info.get("regularMarketPrice", 0),
            "open_price":    info.get("open", 0),
            "high_price":    info.get("dayHigh", 0),
            "low_price":     info.get("dayLow", 0),
            "volume":        info.get("volume", 0),
            "last_updated":  datetime.now()
        }

    except Exception as e:
        print(f" Error fetching current price for {ticker}: {e}")
        return None

# Fetch Historical Price Data 
def get_historical_data(ticker: str, days: int = LOOKBACK_DAYS) -> pd.DataFrame:
    try:
        end_date   = datetime.now()
        start_date = end_date - timedelta(days=days)

        stock = yf.Ticker(ticker)
        df    = stock.history(start=start_date, end=end_date)

        if df.empty:
            print(f" No historical data found for {ticker}")
            return None

        # Clean column names
        df = df[["Open", "High", "Low", "Close", "Volume"]]
        df.columns = ["open", "high", "low", "close", "volume"]
        df.index.name = "date"
        df = df.dropna()

        print(f" Fetched {len(df)} days of data for {ticker}")
        return df

    except Exception as e:
        print(f" Error fetching historical data for {ticker}: {e}")
        return None

# Fetch Data For Chart Display 
def get_chart_data(ticker: str, days: int = 30) -> dict:
    try:
        df = get_historical_data(ticker, days)

        if df is None:
            return None

        return {
            "ticker":  ticker,
            "dates":   [str(date.date()) for date in df.index],
            "open":    df["open"].tolist(),
            "close":   df["close"].tolist(),
            "high":    df["high"].tolist(),
            "low":     df["low"].tolist(),
            "volume":  df["volume"].tolist()
        }

    except Exception as e:
        print(f" Error preparing chart data for {ticker}: {e}")
        return None

# Validate Ticker 
def is_valid_ticker(ticker: str) -> bool:
    try:
        if ticker not in SUPPORTED_TICKERS:
            return False
        stock = yf.Ticker(ticker)
        info  = stock.info
        return "currentPrice" in info or "regularMarketPrice" in info
    except:
        return False

# Test This File 
if __name__ == "__main__":
    print("Testing Yahoo Finance fetcher...\n")

    # Test current price
    price = get_current_price("AAPL")
    if price:
        print(f" AAPL Current Price: ${price['current_price']}")

    # Test historical data
    df = get_historical_data("AAPL", days=10)
    if df is not None:
        print(f" Historical Data Sample:")
        print(df.tail(3))

    # Test chart data
    chart = get_chart_data("AAPL", days=7)
    if chart:
        print(f" Chart Data Dates: {chart['dates']}")