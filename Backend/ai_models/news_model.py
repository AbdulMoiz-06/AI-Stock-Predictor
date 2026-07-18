import requests
import os
import sys
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import NEWS_API_KEY

# Cache storage
_cache = {}
CACHE_MINUTES = 30

# Company name mapping for better news search
COMPANY_MAP = {
    "AAPL" : "Apple",
    "TSLA" : "Tesla",
    "GOOGL": "Google",
    "MSFT" : "Microsoft",
    "AMZN" : "Amazon",
    "META" : "Meta Facebook",
    "NFLX" : "Netflix",
    "NVDA" : "Nvidia",
    "INTC" : "Intel",
    "AMD"  : "AMD",
    "UBER" : "Uber",
    "SPOT" : "Spotify",
    "DIS"  : "Disney",
    "NKE"  : "Nike",
    "SSNLF": "Samsung"
}

# Keyword lists
STRONG_POSITIVE = [
    "record high", "all time high", "beat expectations",
    "strong earnings", "revenue surge", "massive growth",
    "breakthrough", "new partnership", "major acquisition",
    "stock split", "share buyback", "dividend increase",
    "record profit", "exceeds forecast", "raises guidance"
]

STRONG_NEGATIVE = [
    "crash", "collapse", "bankruptcy", "fraud", "lawsuit",
    "sec investigation", "ceo arrested", "massive loss",
    "product recall", "data breach", "major hack",
    "heavy fine", "regulatory penalty", "miss expectations",
    "revenue decline", "profit warning", "guidance cut",
    "mass layoffs", "criminal charges", "accounting scandal"
]

POSITIVE_WORDS = [
    "up", "rise", "gain", "growth", "profit", "bull",
    "surge", "high", "strong", "beat", "record", "rally",
    "positive", "buy", "upgrade", "boost", "success",
    "innovative", "expand", "revenue", "outperform",
    "exceed", "launch", "partnership", "deal"
]

NEGATIVE_WORDS = [
    "down", "fall", "loss", "drop", "bear", "low",
    "weak", "miss", "decline", "sell", "downgrade",
    "negative", "risk", "fear", "warning", "cut",
    "concern", "struggle", "debt", "volatile", "slump",
    "plunge", "tumble", "disappoint", "shortfall"
]

# Check cache validity
def _is_cache_valid(ticker: str) -> bool:
    if ticker not in _cache:
        return False
    cached_time = _cache[ticker]["timestamp"]
    return datetime.now() - cached_time < timedelta(minutes=CACHE_MINUTES)

# Get cached result
def _get_cache(ticker: str) -> dict:
    if _is_cache_valid(ticker):
        print(f"  Using cached news for {ticker}")
        return _cache[ticker]["data"]
    return None

# Store in cache
def _set_cache(ticker: str, data: dict):
    data["cached"] = True    # Mark as cached
    _cache[ticker] = {
        "data"     : data,
        "timestamp": datetime.now()
    }
    
# Fetch news articles
def get_news(ticker: str) -> list:
    try:
        company = COMPANY_MAP.get(ticker, ticker)
        url     = (f"https://newsapi.org/v2/everything"
                   f"?q={company}+stock"
                   f"&language=en"
                   f"&sortBy=publishedAt"
                   f"&pageSize=10"
                   f"&apiKey={NEWS_API_KEY}")

        response = requests.get(url, timeout=15)
        data     = response.json()

        if data.get("status") != "ok":
            return []

        return data.get("articles", [])

    except Exception as e:
        print(f"  News fetch error: {e}")
        return []

# Analyze sentiment from articles
def analyze_sentiment(articles: list) -> dict:
    if not articles:
        return {
            "sentiment_score": 0.0,
            "breaking_score" : 0,
            "is_breaking"    : False,
            "article_count"  : 0
        }

    total_score    = 0
    breaking_score = 0
    article_count  = len(articles)

    for article in articles:
        title = (article.get("title")       or "").lower()
        desc  = (article.get("description") or "").lower()
        text  = title + " " + desc

        article_score = 0

        # Check strong breaking news
        for phrase in STRONG_POSITIVE:
            if phrase in text:
                breaking_score += 2
                article_score  += 2

        for phrase in STRONG_NEGATIVE:
            if phrase in text:
                breaking_score -= 2
                article_score  -= 2

        # Check normal keywords
        for word in POSITIVE_WORDS:
            if word in text:
                article_score += 1

        for word in NEGATIVE_WORDS:
            if word in text:
                article_score -= 1

        total_score += article_score

    # Normalize between -1 and 1
    max_possible = article_count * (
        len(POSITIVE_WORDS) + len(STRONG_POSITIVE) * 2
    )

    if max_possible == 0:
        if article_count == 0:
            print(f"  ⚠️  No articles found for {ticker} - sentiment score set to 0")
        sentiment = 0.0
    else:
        sentiment = max(-1.0, min(1.0,
                    total_score / max_possible))

    return {
        "sentiment_score": round(sentiment, 4),
        "breaking_score" : breaking_score,
        "is_breaking"    : abs(breaking_score) >= 4,
        "article_count"  : article_count
    }

# Generate prediction signal
def predict(ticker: str) -> dict:
    try:
        # Check cache first
        cached = _get_cache(ticker)
        if cached:
            return cached

        # Fetch news
        print(f"  Fetching news for {ticker}...")
        articles  = get_news(ticker)
        sentiment = analyze_sentiment(articles)

        score          = sentiment["sentiment_score"]
        breaking_score = sentiment["breaking_score"]
        is_breaking    = sentiment["is_breaking"]
        article_count  = sentiment["article_count"]

        # Generate signal
        # Breaking News Threshold
        # Score <= -4 → Severe negative news (strong SELL)
        # Score >= +4 → Significant positive news (strong BUY)
        # Between -4 and +4 → Not breaking, use normal sentiment analysis

        if is_breaking and breaking_score <= -4:
            signal      = "SELL"
            confidence  = min(95.0, abs(breaking_score) * 10)
            signal_type = "BREAKING NEGATIVE"

        elif is_breaking and breaking_score >= 4:
            signal      = "BUY"
            confidence  = min(95.0, breaking_score * 10)
            signal_type = "BREAKING POSITIVE"

        elif score > 0.3:
            signal      = "BUY"
            confidence  = round(score * 100, 2)
            signal_type = "POSITIVE"

        elif score < -0.3:
            signal      = "SELL"
            confidence  = round(abs(score) * 100, 2)
            signal_type = "NEGATIVE"

        else:
            signal      = "NEUTRAL"
            confidence  = 50.0
            signal_type = "NEUTRAL"

        result = {
            "model"           : "News",
            "ticker"          : ticker,
            "signal"          : signal,
            "confidence"      : confidence,
            "sentiment_score" : score,
            "breaking_score"  : breaking_score,
            "is_breaking"     : is_breaking,
            "signal_type"     : signal_type,
            "article_count"   : article_count,
            "cached"          : False
        }

        # Store in cache
        _set_cache(ticker, result)
        return result

    except Exception as e:
        return {
            "model"          : "News",
            "ticker"         : ticker,
            "signal"         : "NEUTRAL",
            "confidence"     : 0.0,
            "sentiment_score": 0.0,
            "breaking_score" : 0,
            "is_breaking"    : False,
            "signal_type"    : "ERROR",
            "error"          : str(e)
        }

# Test this file
if __name__ == "__main__":
    test_tickers = ["AAPL", "TSLA", "GOOGL"]

    print("=" * 50)
    print("Testing News Sentiment Model")
    print("=" * 50)

    for ticker in test_tickers:
        print(f"\nTesting {ticker}...")
        result = predict(ticker)
        print(f"  Signal           : {result['signal']}")
        print(f"  Confidence       : {result['confidence']}%")
        print(f"  Sentiment Score  : {result.get('sentiment_score', 'N/A')}")
        print(f"  Breaking Score   : {result.get('breaking_score',  'N/A')}")
        print(f"  Is Breaking News : {result.get('is_breaking',     'N/A')}")
        print(f"  Signal Type      : {result.get('signal_type',     'N/A')}")
        print(f"  Articles Analyzed: {result.get('article_count',   'N/A')}")
        if "error" in result:
            print(f"  Error            : {result['error']}")

    # Test cache
    print(f"\nTesting cache for AAPL...")
    result = predict("AAPL")
    print(f"  Cached : {result.get('cached', False)}")

    print("\n" + "=" * 50)
    print("News Model Test Complete")
    print("=" * 50)
    