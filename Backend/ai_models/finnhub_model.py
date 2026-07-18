import requests
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import FINNHUB_API_KEY

# Get analyst recommendations from Finnhub
def get_recommendations(ticker: str) -> dict:
    try:
        url      = (f"https://finnhub.io/api/v1/stock/recommendation"
                    f"?symbol={ticker}&token={FINNHUB_API_KEY}")
        response = requests.get(url, timeout=15)

        if response.status_code != 200:
            return {"error": f"API returned {response.status_code}"}

        data = response.json()

        if not data:
            return {"error": "No recommendations found"}

        latest      = data[0]
        strong_buy  = latest.get("strongBuy",  0)
        buy         = latest.get("buy",        0)
        neutral     = latest.get("neutral",    0)
        sell        = latest.get("sell",       0)
        strong_sell = latest.get("strongSell", 0)

        return {
            "strong_buy" : strong_buy,
            "buy"        : buy,
            "neutral"    : neutral,
            "sell"       : sell,
            "strong_sell": strong_sell,
            "period"     : latest.get("period", "N/A"),
            "total"      : strong_buy + buy + neutral + sell + strong_sell
        }

    except Exception as e:
        return {"error": str(e)}

# Generate prediction signal from recommendations
def predict(ticker: str) -> dict:
    try:
        rec = get_recommendations(ticker)

        if "error" in rec:
            return {
                "model"     : "Finnhub",
                "ticker"    : ticker,
                "signal"    : "NEUTRAL",
                "confidence": 0.0,
                "error"     : rec["error"]
            }

        strong_buy  = rec["strong_buy"]
        buy         = rec["buy"]
        neutral     = rec["neutral"]
        sell        = rec["sell"]
        strong_sell = rec["strong_sell"]
        total       = rec["total"]

        if total == 0:
            return {
                "model"     : "Finnhub",
                "ticker"    : ticker,
                "signal"    : "NEUTRAL",
                "confidence": 0.0,
                "reason"    : "No recommendations available"
            }

        total_buy  = strong_buy + buy
        total_sell = sell + strong_sell

        if total_buy > total_sell and total_buy > neutral:
            signal     = "BUY"
            confidence = round((total_buy / total) * 100, 2)
        elif total_sell > total_buy and total_sell > neutral:
            signal     = "SELL"
            confidence = round((total_sell / total) * 100, 2)
        else:
            signal     = "NEUTRAL"
            confidence = round((neutral / total) * 100, 2)

        return {
            "model"      : "Finnhub",
            "ticker"     : ticker,
            "signal"     : signal,
            "confidence" : confidence,
            "strong_buy" : strong_buy,
            "buy"        : buy,
            "neutral"    : neutral,
            "sell"       : sell,
            "strong_sell": strong_sell,
            "total"      : total,
            "period"     : rec["period"]
        }

    except Exception as e:
        return {
            "model"     : "Finnhub",
            "ticker"    : ticker,
            "signal"    : "NEUTRAL",
            "confidence": 0.0,
            "error"     : str(e)
        }

# Test this file
if __name__ == "__main__":
    test_tickers = ["AAPL", "TSLA", "GOOGL"]

    print("=" * 50)
    print("Testing Finnhub Model")
    print("=" * 50)

    for ticker in test_tickers:
        print(f"\nTesting {ticker}...")
        result = predict(ticker)
        print(f"  Signal      : {result['signal']}")
        print(f"  Confidence  : {result['confidence']}%")
        print(f"  Strong Buy  : {result.get('strong_buy',  'N/A')}")
        print(f"  Buy         : {result.get('buy',         'N/A')}")
        print(f"  Neutral     : {result.get('neutral',     'N/A')}")
        print(f"  Sell        : {result.get('sell',        'N/A')}")
        print(f"  Strong Sell : {result.get('strong_sell', 'N/A')}")
        print(f"  Period      : {result.get('period',      'N/A')}")
        if "error" in result:
            print(f"  Error       : {result['error']}")

    print("\n" + "=" * 50)
    print("Finnhub Model Test Complete")
    print("=" * 50)