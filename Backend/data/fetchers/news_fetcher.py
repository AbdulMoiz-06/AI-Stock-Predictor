import requests
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import NEWS_API_KEY, NEWS_ARTICLES_LIMIT

# Fetch news headlines for a stock
def get_stock_news(ticker: str) -> list:
    try:
        # Remove -USD from crypto tickers for better search
        search_query = ticker.replace("-USD", "")

        url = "https://newsapi.org/v2/everything"
        params = { 
            "q":        search_query,
            "apiKey":   NEWS_API_KEY,
            "language": "en",
            "sortBy":   "publishedAt",
            "pageSize": NEWS_ARTICLES_LIMIT
        }

        response = requests.get(url, params=params)
        data     = response.json()

        if data.get("status") != "ok":
            print(f"News API error for {ticker}: {data.get('message')}")
            return []

        articles = []
        for article in data.get("articles", []):
            articles.append({
                "title":       article.get("title", ""),
                "description": article.get("description", ""),
                "published":   article.get("publishedAt", ""),
                "source":      article.get("source", {}).get("name", "")
            })

        print(f"Fetched {len(articles)} news articles for {ticker}")
        return articles

    except Exception as e:
        print(f"Error fetching news for {ticker}: {e}")
        return []

# Calculate sentiment score from headlines
def get_sentiment_score(ticker: str) -> float:
    try:
        articles = get_stock_news(ticker)

        if not articles:
            return 0.0

        # Positive and negative keyword lists
        positive_words = [
            "up", "rise", "gain", "profit", "growth", "bull",
            "surge", "high", "strong", "beat", "record", "rally",
            "positive", "buy", "upgrade", "boost", "success"
        ]
        negative_words = [
            "down", "fall", "loss", "drop", "bear", "crash",
            "low", "weak", "miss", "decline", "sell", "downgrade",
            "negative", "risk", "fear", "warning", "cut"
        ]

        total_score = 0

        for article in articles:
            text  = (article["title"] + " " + article["description"]).lower()
            score = 0

            for word in positive_words:
                if word in text:
                    score += 1

            for word in negative_words:
                if word in text:
                    score -= 1

            total_score += score

        # Normalize score between -1 and 1
        max_possible = len(articles) * len(positive_words)
        if max_possible == 0:
            return 0.0

        normalized = total_score / max_possible
        normalized = max(-1.0, min(1.0, normalized))

        print(f"Sentiment score for {ticker}: {normalized:.2f}")
        return round(normalized, 2)

    except Exception as e:
        print(f"Error calculating sentiment for {ticker}: {e}")
        return 0.0

# Test this file
if __name__ == "__main__":
    print("Testing news fetcher...\n")

    articles = get_stock_news("AAPL")
    print(f"Articles fetched: {len(articles)}")
    if articles:
        print(f"First headline: {articles[0]['title']}")

    score = get_sentiment_score("AAPL")
    print(f"Sentiment score: {score}")