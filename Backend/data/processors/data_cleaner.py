import pandas as pd
import numpy as np
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Remove missing values from dataframe
def remove_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    try:
        before = len(df)
        df = df.dropna()
        after = len(df)
        print(f"Removed {before - after} rows with missing values")
        return df
    except Exception as e:
        print(f"Error removing missing values: {e}")
        return df

# Remove outliers using IQR method
def remove_outliers(df: pd.DataFrame, column: str) -> pd.DataFrame:
    try:
        Q1 = df[column].quantile(0.25)
        Q3 = df[column].quantile(0.75)  
        IQR = Q3 - Q1
#data fethe
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR

        before = len(df)
        df = df[(df[column] >= lower_bound) & (df[column] <= upper_bound)]
        after = len(df)

        print(f"Removed {before - after} outliers from {column}")
        return df
    except Exception as e:
        print(f"Error removing outliers from {column}: {e}")
        return df

# Normalize values between 0 and 1
def normalize_column(df: pd.DataFrame, column: str) -> pd.DataFrame:
    try:
        min_val = df[column].min()
        max_val = df[column].max()

        if max_val - min_val == 0:
            df[column] = 0
        else:
            df[column] = (df[column] - min_val) / (max_val - min_val)

        return df
    except Exception as e:
        print(f"Error normalizing column {column}: {e}")
        return df

# Fill missing values with forward fill then backward fill
def fill_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    try:
        df = df.ffill()
        df = df.bfill()
        return df
    except Exception as e:
        print(f"Error filling missing values: {e}")
        return df

# Main clean function that runs all cleaning steps
def clean_stock_data(df: pd.DataFrame) -> pd.DataFrame:
    try:
        if df is None or df.empty:
            print("Empty dataframe received")
            return None

        print(f"Starting cleaning with {len(df)} rows")

        # Step 1 - Fill missing values first
        df = fill_missing_values(df)

        # Step 2 - Remove remaining missing values
        df = remove_missing_values(df)

        # Step 3 - Remove outliers from close price
        df = remove_outliers(df, "close")

        # Step 4 - Remove outliers from volume
        df = remove_outliers(df, "volume")

        # Step 5 - Make sure no negative prices
        df = df[df["close"] > 0]
        df = df[df["open"] > 0]
        df = df[df["high"] > 0]
        df = df[df["low"] > 0]

        # Step 6 - Make sure high is always highest
        df = df[df["high"] >= df["low"]]

        # Step 7 - Reset index
        df = df.reset_index(drop=False)

        # Step 8 - Sort by date
        if "date" in df.columns:
            df = df.sort_values("date")

        print(f"Cleaning complete. {len(df)} rows remaining")
        return df

    except Exception as e:
        print(f"Error cleaning stock data: {e}")
        return None

# Prepare data specifically for LSTM model
def prepare_lstm_data(df: pd.DataFrame, sequence_length: int = 10) -> tuple:
    try:
        features = ["open", "high", "low", "close", "volume"]
        data     = df[features].values

        X = []
        y = []

        for i in range(sequence_length, len(data)):
            X.append(data[i - sequence_length:i])
            # Label based on price movement
            if data[i][3] > data[i-1][3]:   # close price went up
                y.append(0)                  # BUY
            elif data[i][3] < data[i-1][3]: # close price went down
                y.append(1)                  # SELL
            else:
                y.append(2)                  # NEUTRAL

        return np.array(X), np.array(y)

    except Exception as e:
        print(f"Error preparing LSTM data: {e}")
        return None, None

# Prepare data for XGBoost and Random Forest
def prepare_ml_data(df: pd.DataFrame) -> tuple:
    try:
        feature_columns = [col for col in df.columns if col not in
                          ["date", "signal", "label"]]

        X = df[feature_columns].values

        # Label based on price movement
        labels = []
        close  = df["close"].values

        for i in range(len(close)):
            if i == len(close) - 1:
                labels.append(2)             # NEUTRAL for last row
            elif close[i+1] > close[i]:
                labels.append(0)             # BUY
            elif close[i+1] < close[i]:
                labels.append(1)             # SELL
            else:
                labels.append(2)             # NEUTRAL

        y = np.array(labels)
        return X, y

    except Exception as e:
        print(f"Error preparing ML data: {e}")
        return None, None

# Test this file
if __name__ == "__main__":
    import yfinance as yf
    from datetime import datetime, timedelta

    print("Testing data cleaner...\n")

    stock = yf.Ticker("AAPL")
    df    = stock.history(start=datetime.now() - timedelta(days=60),
                          end=datetime.now())

    df.columns = [col.lower() for col in df.columns]
    df = df[["open", "high", "low", "close", "volume"]]

    cleaned = clean_stock_data(df)
    if cleaned is not None:
        print(f"\nCleaned data shape: {cleaned.shape}")
        print(cleaned.tail(3))

    X_lstm, y_lstm = prepare_lstm_data(cleaned)
    if X_lstm is not None:
        print(f"\nLSTM X shape: {X_lstm.shape}")
        print(f"LSTM y shape: {y_lstm.shape}")

    X_ml, y_ml = prepare_ml_data(cleaned)
    if X_ml is not None:
        print(f"\nML X shape: {X_ml.shape}")
        print(f"ML y shape: {y_ml.shape}")