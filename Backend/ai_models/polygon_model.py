import requests
import yfinance as yf
import time
import os
import sys
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import POLYGON_API_KEY

# Cache storage
_cache = {}
CACHE_MINUTES = 15

# Check if cache is still valid
def _is_cache_valid(ticker: str) -> bool:
    if ticker not in _cache:
        return False
    cached_time = _cache[ticker]["timestamp"]
    return datetime.now() - cached_time < timedelta(minutes=CACHE_MINUTES)

# Get cached result
def _get_cache(ticker: str) -> dict:
    if _is_cache_valid(ticker):
        print(f"  Using cached data for {ticker}")
        return _cache[ticker]["data"]
    return None

# Store result in cache
def _set_cache(ticker: str, data: dict):
    data["cached"] = True    # Mark as cached
    _cache[ticker] = {
        "data"     : data,
        "timestamp": datetime.now()
    }

# Get RSI from Polygon
def get_rsi(ticker: str) -> dict:
    try:
        url      = (f"https://api.polygon.io/v1/indicators/rsi/{ticker}"
                    f"?timespan=day&adjusted=true&window=14"
                    f"&series_type=close&order=desc&limit=1"
                    f"&apiKey={POLYGON_API_KEY}")
        response = requests.get(url, timeout=15).json()

        if (response.get("status") != "OK" or
            not response.get("results", {}).get("values")):
            return {"error": f"RSI failed: {response.get('error', response)}"}

        value = float(response["results"]["values"][0]["value"])
        return {"rsi": round(value, 2)}

    except Exception as e:
        return {"error": str(e)}

# Get MACD from Polygon
def get_macd(ticker: str) -> dict:
    try:
        url      = (f"https://api.polygon.io/v1/indicators/macd/{ticker}"
                    f"?timespan=day&adjusted=true&short_window=12"
                    f"&long_window=26&signal_window=9"
                    f"&series_type=close&order=desc&limit=1"
                    f"&apiKey={POLYGON_API_KEY}")
        response = requests.get(url, timeout=15).json()

        if (response.get("status") != "OK" or
            not response.get("results", {}).get("values")):
            return {"error": f"MACD failed: {response.get('error', response)}"}

        data = response["results"]["values"][0]
        return {
            "macd"     : round(float(data["value"]),     4),
            "signal"   : round(float(data["signal"]),    4),
            "histogram": round(float(data["histogram"]), 4)
        }

    except Exception as e:
        return {"error": str(e)}

# Calculate EMA locally using yfinance (no API call needed)
def get_ema_local(ticker: str) -> dict:
    try:
        stock = yf.Ticker(ticker)
        df    = stock.history(period="3mo")

        if df.empty or len(df) < 50:
            return {"error": "Not enough data for EMA"}

        close       = df["Close"]
        ema20_value = round(float(close.ewm(span=20).mean().iloc[-1]), 4)
        ema50_value = round(float(close.ewm(span=50).mean().iloc[-1]), 4)

        return {
            "ema_20": ema20_value,
            "ema_50": ema50_value
        }

    except Exception as e:
        return {"error": str(e)}

# Generate prediction signal
def predict(ticker: str) -> dict:
    try:
        # Check cache first
        cached = _get_cache(ticker)
        if cached:
            return cached

        # Fetch RSI from Polygon
        print(f"  Fetching RSI for {ticker}...")
        rsi_data = get_rsi(ticker)
        time.sleep(13)  # Polygon free tier rate limit: 5 API calls per minute

        # Fetch MACD from Polygon
        print(f"  Fetching MACD for {ticker}...")
        macd_data = get_macd(ticker)

        # Calculate EMA locally (instant no API call)
        print(f"  Calculating EMA locally for {ticker}...")
        ema_data = get_ema_local(ticker)

        # Check errors
        if "error" in rsi_data:
            return {
                "model"     : "Polygon",
                "ticker"    : ticker,
                "signal"    : "NEUTRAL",
                "confidence": 0.0,
                "error"     : rsi_data["error"]
            }

        if "error" in macd_data:
            return {
                "model"     : "Polygon",
                "ticker"    : ticker,
                "signal"    : "NEUTRAL",
                "confidence": 0.0,
                "error"     : macd_data["error"]
            }

        rsi_value   = rsi_data["rsi"]
        macd_value  = macd_data["macd"]
        macd_signal = macd_data["signal"]
        macd_hist   = macd_data["histogram"]
        ema20_value = ema_data.get("ema_20", None)
        ema50_value = ema_data.get("ema_50", None)

        # Scoring logic
        buy_score  = 0
        sell_score = 0

        # RSI scoring
        if rsi_value < 30:
            buy_score  += 3
        elif rsi_value < 40:
            buy_score  += 2
        elif rsi_value < 50:
            buy_score  += 1
        elif rsi_value > 70:
            sell_score += 3
        elif rsi_value > 60:
            sell_score += 2
        elif rsi_value > 50:
            sell_score += 1

        # MACD scoring
        if macd_value > macd_signal:
            buy_score  += 2
        else:
            sell_score += 2

        # Histogram scoring
        if macd_hist > 0:
            buy_score  += 1
        else:
            sell_score += 1

        # EMA crossover scoring
        if ema20_value and ema50_value:
            if ema20_value > ema50_value:
                buy_score  += 1
            else:
                sell_score += 1

        total = buy_score + sell_score

        if buy_score > sell_score:
            signal     = "BUY"
            confidence = round((buy_score / total) * 100, 2)
        elif sell_score > buy_score:
            signal     = "SELL"
            confidence = round((sell_score / total) * 100, 2)
        else:
            signal     = "NEUTRAL"
            confidence = 50.0

        result = {
            "model"      : "Polygon",
            "ticker"     : ticker,
            "signal"     : signal,
            "confidence" : confidence,
            "rsi"        : rsi_value,
            "macd"       : macd_value,
            "macd_signal": macd_signal,
            "macd_hist"  : macd_hist,
            "ema_20"     : ema20_value,
            "ema_50"     : ema50_value,
            "cached"     : False
        }

        # Store in cache
        _set_cache(ticker, result)
        return result

    except Exception as e:
        return {
            "model"     : "Polygon",
            "ticker"    : ticker,
            "signal"    : "NEUTRAL",
            "confidence": 0.0,
            "error"     : str(e)
        }

# Test this file
if __name__ == "__main__":
    test_tickers = ["AAPL", "TSLA"]

    print("=" * 50)
    print("Testing Polygon Model")
    print("=" * 50)

    for i, ticker in enumerate(test_tickers):
        if i > 0:
            print(f"\nWaiting 15 seconds before next ticker...")
            time.sleep(15)

        print(f"\nTesting {ticker}...")
        result = predict(ticker)
        print(f"  Signal      : {result['signal']}")
        print(f"  Confidence  : {result['confidence']}%")
        print(f"  RSI         : {result.get('rsi',         'N/A')}")
        print(f"  MACD        : {result.get('macd',        'N/A')}")
        print(f"  MACD Signal : {result.get('macd_signal', 'N/A')}")
        print(f"  MACD Hist   : {result.get('macd_hist',   'N/A')}")
        print(f"  EMA 20      : {result.get('ema_20',      'N/A')}")
        print(f"  EMA 50      : {result.get('ema_50',      'N/A')}")
        if "error" in result:
            print(f"  Error       : {result['error']}")

    # Test cache - second call should be instant
    print(f"\nTesting cache for AAPL (should be instant)...")
    start  = datetime.now()
    result = predict("AAPL")
    end    = datetime.now()
    print(f"  Cached       : {result.get('cached', False)}")
    print(f"  Time taken   : {(end-start).seconds} seconds")

    print("\n" + "=" * 50)
    print("Polygon Model Test Complete")
    print("=" * 50)
