import pandas as pd
import numpy as np
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Calculate RSI
def calculate_rsi(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    try:
        delta    = df["close"].diff()
        gain     = delta.where(delta > 0, 0)
        loss     = -delta.where(delta < 0, 0)
        avg_gain = gain.rolling(window=period).mean()
        avg_loss = loss.rolling(window=period).mean()
        rs       = avg_gain / avg_loss
        df["rsi"] = 100 - (100 / (1 + rs))
        print("RSI calculated")
        return df
    except Exception as e:
        print(f"Error calculating RSI: {e}")
        return df

# Calculate MACD
def calculate_macd(df: pd.DataFrame) -> pd.DataFrame:
    try:
        ema12             = df["close"].ewm(span=12, adjust=False).mean()
        ema26             = df["close"].ewm(span=26, adjust=False).mean()
        df["macd"]        = ema12 - ema26
        df["macd_signal"] = df["macd"].ewm(span=9, adjust=False).mean()
        df["macd_hist"]   = df["macd"] - df["macd_signal"]
        print("MACD calculated")
        return df
    except Exception as e:
        print(f"Error calculating MACD: {e}")
        return df

# Calculate Bollinger Bands
def calculate_bollinger_bands(df: pd.DataFrame, period: int = 20) -> pd.DataFrame:
    try:
        df["bb_middle"] = df["close"].rolling(window=period).mean()
        std             = df["close"].rolling(window=period).std()
        df["bb_upper"]  = df["bb_middle"] + (2 * std)
        df["bb_lower"]  = df["bb_middle"] - (2 * std)
        df["bb_width"]  = df["bb_upper"] - df["bb_lower"]
        print("Bollinger Bands calculated")
        return df
    except Exception as e:
        print(f"Error calculating Bollinger Bands: {e}")
        return df

# Calculate Moving Averages
def calculate_moving_averages(df: pd.DataFrame) -> pd.DataFrame:
    try:
        df["sma_10"] = df["close"].rolling(window=10).mean()
        df["sma_20"] = df["close"].rolling(window=20).mean()
        df["sma_50"] = df["close"].rolling(window=50).mean()
        df["ema_10"] = df["close"].ewm(span=10, adjust=False).mean()
        df["ema_20"] = df["close"].ewm(span=20, adjust=False).mean()
        print("Moving averages calculated")
        return df
    except Exception as e:
        print(f"Error calculating moving averages: {e}")
        return df

# Calculate Volume Indicators
def calculate_volume_indicators(df: pd.DataFrame) -> pd.DataFrame:
    try:
        df["volume_sma"]   = df["volume"].rolling(window=20).mean()
        df["volume_ratio"] = df["volume"] / df["volume_sma"]
        df["obv"]          = (np.sign(df["close"].diff()) * df["volume"]).cumsum()
        print("Volume indicators calculated")
        return df
    except Exception as e:
        print(f"Error calculating volume indicators: {e}")
        return df

# Calculate Momentum
def calculate_momentum(df: pd.DataFrame) -> pd.DataFrame:
    try:
        df["roc_5"]           = df["close"].pct_change(periods=5)  * 100
        df["roc_10"]          = df["close"].pct_change(periods=10) * 100
        df["price_change"]    = df["close"].diff()
        df["price_change_pct"] = df["close"].pct_change() * 100
        df["hl_spread"]       = df["high"] - df["low"]
        print("Momentum calculated")
        return df
    except Exception as e:
        print(f"Error calculating momentum: {e}")
        return df

# Calculate ATR
def calculate_atr(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    try:
        high_low   = df["high"] - df["low"]
        high_close = abs(df["high"] - df["close"].shift())
        low_close  = abs(df["low"]  - df["close"].shift())
        true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        df["atr"]  = true_range.rolling(window=period).mean()
        print("ATR calculated")
        return df
    except Exception as e:
        print(f"Error calculating ATR: {e}")
        return df

# Calculate Stochastic Oscillator
def calculate_stochastic(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    try:
        lowest_low    = df["low"].rolling(window=period).min()
        highest_high  = df["high"].rolling(window=period).max()
        df["stoch_k"] = ((df["close"] - lowest_low) /
                         (highest_high - lowest_low)) * 100
        df["stoch_d"] = df["stoch_k"].rolling(window=3).mean()
        print("Stochastic calculated")
        return df
    except Exception as e:
        print(f"Error calculating Stochastic: {e}")
        return df

# Calculate Williams R
def calculate_williams_r(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    try:
        highest_high     = df["high"].rolling(window=period).max()
        lowest_low       = df["low"].rolling(window=period).min()
        df["williams_r"] = ((highest_high - df["close"]) /
                            (highest_high - lowest_low)) * -100
        print("Williams R calculated")
        return df
    except Exception as e:
        print(f"Error calculating Williams R: {e}")
        return df

# Calculate CCI
def calculate_cci(df: pd.DataFrame, period: int = 20) -> pd.DataFrame:
    try:
        typical_price = (df["high"] + df["low"] + df["close"]) / 3
        mean_price    = typical_price.rolling(window=period).mean()
        mean_dev      = typical_price.rolling(window=period).apply(
                        lambda x: np.mean(np.abs(x - x.mean())))
        df["cci"]     = (typical_price - mean_price) / (0.015 * mean_dev)
        print("CCI calculated")
        return df
    except Exception as e:
        print(f"Error calculating CCI: {e}")
        return df

# Calculate Price Patterns
def calculate_price_patterns(df: pd.DataFrame) -> pd.DataFrame:
    try:
        df["gap"]          = df["open"] - df["close"].shift(1)
        df["gap_pct"]      = df["gap"] / df["close"].shift(1) * 100
        df["body_size"]    = abs(df["close"] - df["open"])
        df["body_pct"]     = df["body_size"] / df["open"] * 100
        df["upper_shadow"] = df["high"] - df[["open", "close"]].max(axis=1)
        df["lower_shadow"] = df[["open", "close"]].min(axis=1) - df["low"]
        print("Price patterns calculated")
        return df
    except Exception as e:
        print(f"Error calculating price patterns: {e}")
        return df

# Calculate Trend Strength
def calculate_trend_strength(df: pd.DataFrame) -> pd.DataFrame:
    try:
        # Price position within 52 week range
        high_52w             = df["close"].rolling(window=120).max()
        low_52w              = df["close"].rolling(window=120).min()
        df["price_position"] = (df["close"] - low_52w) / (high_52w - low_52w)

        # Distance from moving averages
        df["dist_sma20"] = (df["close"] - df["sma_20"]) / df["sma_20"] * 100
        df["dist_sma50"] = (df["close"] - df["sma_50"]) / df["sma_50"] * 100

        # Moving average crossover signal
        df["ma_cross"] = (df["sma_10"] > df["sma_20"]).astype(int)

        # RSI zones
        df["rsi_overbought"] = (df["rsi"] > 70).astype(int)
        df["rsi_oversold"]   = (df["rsi"] < 30).astype(int)

        # MACD crossover signal
        df["macd_cross"] = (df["macd"] > df["macd_signal"]).astype(int)

        # Consecutive up and down days
        df["up_days"]   = (df["close"].diff() > 0).astype(int).rolling(5).sum()
        df["down_days"] = (df["close"].diff() < 0).astype(int).rolling(5).sum()

        print("Trend strength calculated")
        return df
    except Exception as e:
        print(f"Error calculating trend strength: {e}")
        return df

# Add sentiment score
def add_sentiment(df: pd.DataFrame, sentiment_score: float) -> pd.DataFrame:
    try:
        df["sentiment"] = sentiment_score
        print(f"Sentiment added: {sentiment_score}")
        return df
    except Exception as e:
        print(f"Error adding sentiment: {e}")
        return df

# Main feature engineering function
def engineer_features(df: pd.DataFrame, sentiment_score: float = 0.0) -> pd.DataFrame:
    try:
        if df is None or df.empty:
            print("Empty dataframe received")
            return None

        print(f"Engineering features for {len(df)} rows")

        df = calculate_rsi(df)
        df = calculate_macd(df)
        df = calculate_bollinger_bands(df)
        df = calculate_moving_averages(df)
        df = calculate_volume_indicators(df)
        df = calculate_momentum(df)
        df = calculate_atr(df)
        df = calculate_stochastic(df)
        df = calculate_williams_r(df)
        df = calculate_cci(df)
        df = calculate_price_patterns(df)
        df = calculate_trend_strength(df)
        df = add_sentiment(df, sentiment_score)

        df = df.dropna()
        df = df.reset_index(drop=True)

        print(f"Feature engineering complete. {len(df)} rows, {len(df.columns)} features")
        return df

    except Exception as e:
        print(f"Error in feature engineering: {e}")
        return None

# Get feature column names
def get_feature_columns(df: pd.DataFrame) -> list:
    try:
        exclude = ["date", "index"]
        return [col for col in df.columns if col not in exclude]
    except Exception as e:
        print(f"Error getting feature columns: {e}")
        return []

# Test this file
if __name__ == "__main__":
    import yfinance as yf
    from datetime import datetime, timedelta
    from data_cleaner import clean_stock_data

    print("Testing feature engineer...\n")
    stock    = yf.Ticker("AAPL")
    df       = stock.history(start=datetime.now() - timedelta(days=365),
                             end=datetime.now())
    df.columns = [col.lower() for col in df.columns]
    df       = df[["open", "high", "low", "close", "volume"]]
    cleaned  = clean_stock_data(df)
    featured = engineer_features(cleaned, sentiment_score=0.5)

    if featured is not None:
        print(f"\nShape     : {featured.shape}")
        print(f"Columns   : {list(featured.columns)}")
        print(featured.tail(3))