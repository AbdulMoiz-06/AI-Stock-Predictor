import os
import sys
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_models.finnhub_model    import predict as finnhub_predict
from ai_models.polygon_model    import predict as polygon_predict
from ai_models.technicals_model import predict as technicals_predict
from ai_models.news_model       import predict as news_predict

# Cache storage
_cache = {}
CACHE_MINUTES      = 15
CONFIDENCE_THRESHOLD = 60    # Minimum confidence difference for tie breaking

# Check cache validity
def _is_cache_valid(ticker: str) -> bool:
    if ticker not in _cache:
        return False
    cached_time = _cache[ticker]["timestamp"]
    return datetime.now() - cached_time < timedelta(minutes=CACHE_MINUTES)

# Get cached result
def _get_cache(ticker: str) -> dict:
    if _is_cache_valid(ticker):
        print(f"Using cached ensemble for {ticker}")
        return _cache[ticker]["data"]
    return None

# Store in cache
def _set_cache(ticker: str, data: dict):
    data["cached"] = True
    _cache[ticker] = {
        "data"     : data,
        "timestamp": datetime.now()
    }

# Run all 4 models and combine results
def predict(ticker: str) -> dict:
    try:
        # Check cache first
        cached = _get_cache(ticker)
        if cached:
            return cached

        print(f"\nRunning all models for {ticker}...")

        # Run all 4 models
        print("Running Finnhub model...")
        finnhub    = finnhub_predict(ticker)

        print("Running Polygon model...")
        polygon    = polygon_predict(ticker)

        print("Running Technicals model...")
        technicals = technicals_predict(ticker)

        print("Running News model...")
        news       = news_predict(ticker)

        # Get individual signals
        finnhub_signal    = finnhub.get("signal",    "NEUTRAL")
        polygon_signal    = polygon.get("signal",    "NEUTRAL")
        technicals_signal = technicals.get("signal", "NEUTRAL")
        news_signal       = news.get("signal",       "NEUTRAL")

        # Get individual confidences
        finnhub_conf    = finnhub.get("confidence",    0.0)
        polygon_conf    = polygon.get("confidence",    0.0)
        technicals_conf = technicals.get("confidence", 0.0)
        news_conf       = news.get("confidence",       0.0)

        # Check for breaking news override first
        is_breaking    = news.get("is_breaking",    False)
        breaking_score = news.get("breaking_score", 0)

        if is_breaking and breaking_score <= -4:
            final_signal    = "SELL"
            confidence      = min(95.0, abs(breaking_score) * 10)
            override        = True
            override_reason = "BREAKING NEGATIVE NEWS"

        elif is_breaking and breaking_score >= 4:
            final_signal    = "BUY"
            confidence      = min(95.0, breaking_score * 10)
            override        = True
            override_reason = "BREAKING POSITIVE NEWS"

        else:
            override        = False
            override_reason = None

            # Calculate total confidence per side
            buy_conf = sum([
                finnhub_conf    if finnhub_signal    == "BUY" else 0,
                polygon_conf    if polygon_signal    == "BUY" else 0,
                technicals_conf if technicals_signal == "BUY" else 0,
                news_conf       if news_signal       == "BUY" else 0
            ])
            sell_conf = sum([
                finnhub_conf    if finnhub_signal    == "SELL" else 0,
                polygon_conf    if polygon_signal    == "SELL" else 0,
                technicals_conf if technicals_signal == "SELL" else 0,
                news_conf       if news_signal       == "SELL" else 0
            ])

            # Weighted voting
            # Finnhub counts double (professional analysts)
            votes = [
                finnhub_signal,
                finnhub_signal,      # Double weight
                polygon_signal,
                technicals_signal,
                news_signal
            ]
            buy_votes     = votes.count("BUY")
            sell_votes    = votes.count("SELL")
            neutral_votes = votes.count("NEUTRAL")

            # Decide final signal
            if buy_votes > sell_votes:
                final_signal = "BUY"

            elif sell_votes > buy_votes:
                final_signal = "SELL"

            elif buy_votes == sell_votes and buy_votes > 0:
                # Tie - use confidence difference
                diff = abs(buy_conf - sell_conf)
                if diff >= CONFIDENCE_THRESHOLD:
                    # Strong enough difference
                    final_signal = "BUY" if buy_conf > sell_conf else "SELL"
                else:
                    # Too close to call
                    final_signal = "NEUTRAL"

            else:
                final_signal = "NEUTRAL"

            # Average confidence across all 4 models
            confidence = round(
                (finnhub_conf + polygon_conf +
                 technicals_conf + news_conf) / 4, 2
            )

        # Vote counts for display (without double weight)
        all_signals   = [finnhub_signal, polygon_signal,
                         technicals_signal, news_signal]
        buy_votes     = all_signals.count("BUY")
        sell_votes    = all_signals.count("SELL")
        neutral_votes = all_signals.count("NEUTRAL")

        result = {
            "ticker"           : ticker,
            "final_signal"     : final_signal,
            "confidence"       : confidence,
            "finnhub_signal"   : finnhub_signal,
            "polygon_signal"   : polygon_signal,
            "technicals_signal": technicals_signal,
            "news_signal"      : news_signal,
            "news_type"        : news.get("signal_type",    "NEUTRAL"),
            "buy_votes"        : buy_votes,
            "sell_votes"       : sell_votes,
            "neutral_votes"    : neutral_votes,
            "is_breaking"      : is_breaking,
            "override"         : override,
            "override_reason"  : override_reason,
            "current_price"    : technicals.get("current_price", 0.0),
            "sentiment_score"  : news.get("sentiment_score",     0.0),
            "rsi"              : technicals.get("rsi",           0.0),
            "macd"             : technicals.get("macd",          0.0),
            "finnhub_data"     : finnhub,
            "polygon_data"     : polygon,
            "technicals_data"  : technicals,
            "news_data"        : news,
            "timestamp"        : datetime.now().isoformat(),
            "cached"           : False
        }

        # Store in cache
        _set_cache(ticker, result)
        return result

    except Exception as e:
        return {
            "ticker"      : ticker,
            "final_signal": "NEUTRAL",
            "confidence"  : 0.0,
            "error"       : str(e)
        }

# Get individual model results for comparison
def get_model_comparison(ticker: str) -> dict:
    try:
        result = predict(ticker)
        return {
            "ticker": ticker,
            "models": [
                {
                    "name"      : "Finnhub",
                    "signal"    : result["finnhub_signal"],
                    "confidence": result["finnhub_data"].get("confidence", 0)
                },
                {
                    "name"      : "Polygon",
                    "signal"    : result["polygon_signal"],
                    "confidence": result["polygon_data"].get("confidence", 0)
                },
                {
                    "name"      : "Technicals",
                    "signal"    : result["technicals_signal"],
                    "confidence": result["technicals_data"].get("confidence", 0)
                },
                {
                    "name"      : "News",
                    "signal"    : result["news_signal"],
                    "confidence": result["news_data"].get("confidence", 0)
                }
            ],
            "final_signal": result["final_signal"],
            "confidence"  : result["confidence"]
        }
    except Exception as e:
        return {"error": str(e)}

# Test this file
if __name__ == "__main__":
    print("=" * 60)
    print("Testing Ensemble Model")
    print("=" * 60)

    ticker = "AAPL"
    print(f"\nRunning full ensemble for {ticker}...")
    result = predict(ticker)

    print(f"\n{'─' * 60}")
    print(f"ENSEMBLE RESULTS FOR {ticker}")
    print(f"{'─' * 60}")
    print(f"  Finnhub    : {result['finnhub_signal']} "
          f"({result['finnhub_data'].get('confidence', 0)}%)")
    print(f"  Polygon    : {result['polygon_signal']} "
          f"({result['polygon_data'].get('confidence', 0)}%)")
    print(f"  Technicals : {result['technicals_signal']} "
          f"({result['technicals_data'].get('confidence', 0)}%)")
    print(f"  News       : {result['news_signal']} "
          f"({result['news_data'].get('confidence', 0)}%) "
          f"[{result.get('news_type', '')}]")
    print(f"{'─' * 60}")
    print(f"  BUY  votes : {result['buy_votes']}/4")
    print(f"  SELL votes : {result['sell_votes']}/4")
    print(f"  NEUTRAL    : {result['neutral_votes']}/4")
    if result.get("override"):
        print(f"  OVERRIDE   : {result['override_reason']}")
    print(f"{'═' * 60}")
    print(f"  FINAL      : {result['final_signal']} "
          f"({result['confidence']}% confidence)")
    print(f"  Price      : ${result.get('current_price', 'N/A')}")
    print(f"  RSI        : {result.get('rsi',            'N/A')}")
    print(f"  Sentiment  : {result.get('sentiment_score','N/A')}")
    print(f"{'═' * 60}")

    # Test model comparison
    print(f"\nTesting model comparison...")
    comparison = get_model_comparison(ticker)
    print(f"  Models compared: {len(comparison.get('models', []))}")

    # Test cache
    print(f"\nTesting cache (should be instant)...")
    from datetime import datetime as dt
    start  = dt.now()
    result = predict(ticker)
    end    = dt.now()
    print(f"  Cached     : {result.get('cached', False)}")
    print(f"  Time taken : {(end - start).seconds} seconds")

    print("\n" + "=" * 60)
    print("Ensemble Model Test Complete")
    print("=" * 60)
