import yfinance as yf
import pandas as pd
import os
import sys
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Cache storage
_cache = {}
CACHE_MINUTES = 15

# Check cache validity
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

# Store in cache
def _set_cache(ticker: str, data: dict):
    data["cached"] = True    # Mark as cached
    _cache[ticker] = {
        "data"     : data,
        "timestamp": datetime.now()
    }

# Fetch stock data from yfinance
def get_stock_data(ticker: str) -> pd.DataFrame:
    try:
        stock = yf.Ticker(ticker)
        df    = stock.history(period="6mo")

        if df.empty or len(df) < 50:
            return None

        df.columns = [c.lower() for c in df.columns]
        return df

    except Exception as e:
        print(f"  Error fetching data: {e}")
        return None

# Calculate RSI
def calc_rsi(close: pd.Series, period: int = 14) -> float:
    delta    = close.diff()
    gain     = delta.where(delta > 0, 0)
    loss     = -delta.where(delta < 0, 0)
    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()
    rs       = avg_gain / avg_loss
    rsi      = 100 - (100 / (1 + rs))
    return round(float(rsi.iloc[-1]), 2)

# Calculate MACD
def calc_macd(close: pd.Series) -> dict:
    ema12  = close.ewm(span=12).mean()
    ema26  = close.ewm(span=26).mean()
    macd   = ema12 - ema26
    signal = macd.ewm(span=9).mean()
    hist   = macd - signal
    return {
        "macd"  : round(float(macd.iloc[-1]),   4),
        "signal": round(float(signal.iloc[-1]), 4),
        "hist"  : round(float(hist.iloc[-1]),   4)
    }

# Calculate Bollinger Bands
def calc_bollinger(close: pd.Series, period: int = 20) -> dict:
    sma    = close.rolling(period).mean()
    std    = close.rolling(period).std()
    upper  = sma + (2 * std)
    lower  = sma - (2 * std)
    return {
        "upper"  : round(float(upper.iloc[-1]),  4),
        "middle" : round(float(sma.iloc[-1]),    4),
        "lower"  : round(float(lower.iloc[-1]),  4),
        "current": round(float(close.iloc[-1]),  2)
    }

# Calculate Stochastic Oscillator
def calc_stochastic(df: pd.DataFrame, period: int = 14) -> dict:
    low14   = df["low"].rolling(period).min()
    high14  = df["high"].rolling(period).max()
    stoch_k = ((df["close"] - low14) /
               (high14 - low14) * 100)
    stoch_d = stoch_k.rolling(3).mean()
    return {
        "k": round(float(stoch_k.iloc[-1]), 2),
        "d": round(float(stoch_d.iloc[-1]), 2)
    }

# Calculate Moving Averages
def calc_moving_averages(close: pd.Series) -> dict:
    sma20 = close.rolling(20).mean()
    sma50 = close.rolling(50).mean()
    ema20 = close.ewm(span=20).mean()
    return {
        "sma20"  : round(float(sma20.iloc[-1]),   4),
        "sma50"  : round(float(sma50.iloc[-1]),   4),
        "ema20"  : round(float(ema20.iloc[-1]),   4),
        "current": round(float(close.iloc[-1]),   2)
    }

# Calculate Volume indicators
def calc_volume(df: pd.DataFrame) -> dict:
    vol_avg  = df["volume"].rolling(20).mean()
    vol_curr = df["volume"].iloc[-1]
    vol_ratio = vol_curr / vol_avg.iloc[-1]
    return {
        "current": int(vol_curr),
        "average": int(vol_avg.iloc[-1]),
        "ratio"  : round(float(vol_ratio), 2)
    }

# Generate prediction signal
def predict(ticker: str) -> dict:
    try:
        # Check cache first
        cached = _get_cache(ticker)
        if cached:
            return cached

        # Fetch data
        print(f"  Fetching data for {ticker}...")
        df = get_stock_data(ticker)

        if df is None:
            return {
                "model"     : "Technicals",
                "ticker"    : ticker,
                "signal"    : "NEUTRAL",
                "confidence": 0.0,
                "error"     : "Not enough data"
            }

        close = df["close"]

        # Calculate all indicators
        rsi     = calc_rsi(close)
        macd    = calc_macd(close)
        bb      = calc_bollinger(close)
        stoch   = calc_stochastic(df)
        ma      = calc_moving_averages(close)
        vol     = calc_volume(df)
        current = round(float(close.iloc[-1]), 2)

        # Scoring logic
        buy_score  = 0
        sell_score = 0

        # RSI Scoring (Relative Strength Index)
        # RSI < 30  → Oversold condition (strong BUY signal)    = +3 points
        # RSI 30-40 → Moderately oversold                        = +2 points
        # RSI 40-50 → Slightly oversold                          = +1 point
        # RSI > 70  → Overbought condition (strong SELL signal) = +3 points
        # RSI 60-70 → Moderately overbought                      = +2 points
        # RSI 50-60 → Slightly overbought                        = +1 point

        if rsi < 30:   buy_score  += 3   # Oversold
        elif rsi < 40: buy_score  += 2   # Moderately oversold
        elif rsi < 50: buy_score  += 1   # Slightly oversold
        elif rsi > 70: sell_score += 3   # Overbought
        elif rsi > 60: sell_score += 2   # Moderately overbought
        elif rsi > 50: sell_score += 1   # Slightly overbought

        # MACD scoring
        if macd["macd"] > macd["signal"]:
            buy_score  += 2
        else:
            sell_score += 2

        if macd["hist"] > 0:
            buy_score  += 1
        else:
            sell_score += 1

        # Bollinger Bands scoring
        if current <= bb["lower"]:
            buy_score  += 2
        elif current >= bb["upper"]:
            sell_score += 2

        # Moving Average trend scoring
        if current > ma["sma20"] > ma["sma50"]:
            buy_score  += 2
        elif current < ma["sma20"] < ma["sma50"]:
            sell_score += 2

        # Stochastic scoring
        if stoch["k"] < 20:
            buy_score  += 1
        elif stoch["k"] > 80:
            sell_score += 1

        # Volume confirmation
        if vol["ratio"] > 1.5:
            if buy_score > sell_score:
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
            "model"        : "Technicals",
            "ticker"       : ticker,
            "signal"       : signal,
            "confidence"   : confidence,
            "current_price": current,
            "rsi"          : rsi,
            "macd"         : macd["macd"],
            "macd_signal"  : macd["signal"],
            "macd_hist"    : macd["hist"],
            "bb_upper"     : bb["upper"],
            "bb_lower"     : bb["lower"],
            "bb_position"  : ("BELOW"  if current < bb["lower"]
                              else "ABOVE" if current > bb["upper"]
                              else "INSIDE"),
            "sma20"        : ma["sma20"],
            "sma50"        : ma["sma50"],
            "stoch_k"      : stoch["k"],
            "stoch_d"      : stoch["d"],
            "volume_ratio" : vol["ratio"],
            "above_sma50"  : bool(current > ma["sma50"]),
            "cached"       : False
        }

        # Store in cache
        _set_cache(ticker, result)
        return result

    except Exception as e:
        return {
            "model"     : "Technicals",
            "ticker"    : ticker,
            "signal"    : "NEUTRAL",
            "confidence": 0.0,
            "error"     : str(e)
        }

# Test this file
if __name__ == "__main__":
    test_tickers = ["AAPL", "TSLA", "GOOGL"]

    print("=" * 50)
    print("Testing Technicals Model")
    print("=" * 50)

    for ticker in test_tickers:
        print(f"\nTesting {ticker}...")
        result = predict(ticker)
        print(f"  Signal        : {result['signal']}")
        print(f"  Confidence    : {result['confidence']}%")
        print(f"  Current Price : ${result.get('current_price', 'N/A')}")
        print(f"  RSI           : {result.get('rsi',          'N/A')}")
        print(f"  MACD          : {result.get('macd',         'N/A')}")
        print(f"  MACD Signal   : {result.get('macd_signal',  'N/A')}")
        print(f"  BB Position   : {result.get('bb_position',  'N/A')}")
        print(f"  SMA20         : {result.get('sma20',        'N/A')}")
        print(f"  SMA50         : {result.get('sma50',        'N/A')}")
        print(f"  Stoch K       : {result.get('stoch_k',      'N/A')}")
        print(f"  Volume Ratio  : {result.get('volume_ratio', 'N/A')}")
        print(f"  Above SMA50   : {result.get('above_sma50',  'N/A')}")
        if "error" in result:
            print(f"  Error         : {result['error']}")

    # Test cache
    print(f"\nTesting cache for AAPL...")
    start  = datetime.now()
    result = predict("AAPL")
    end    = datetime.now()
    print(f"  Cached     : {result.get('cached', False)}")
    print(f"  Time taken : {(end - start).seconds} seconds")

    print("\n" + "=" * 50)
    print("Technicals Model Test Complete")
    print("=" * 50)
