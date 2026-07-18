import requests
import yfinance as yf
import os
import time
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

FINNHUB_KEY  = os.getenv("FINNHUB_API_KEY")
POLYGON_KEY  = os.getenv("POLYGON_API_KEY")

TEST_STOCKS  = ["AAPL", "TSLA", "GOOGL", "MSFT", "NVDA"]

# Model 1 - Finnhub Analyst Recommendations
def finnhub_prediction(ticker: str) -> dict:
    try:
        url      = (f"https://finnhub.io/api/v1/stock/recommendation"
                    f"?symbol={ticker}&token={FINNHUB_KEY}")
        response = requests.get(url, timeout=15)
        data     = response.json()

        if not data:
            return {"signal": "NEUTRAL", "confidence": 0,
                    "reason": "No analyst data found"}

        latest      = data[0]
        strong_buy  = latest.get("strongBuy",  0)
        buy         = latest.get("buy",        0)
        neutral     = latest.get("neutral",    0)
        sell        = latest.get("sell",       0)
        strong_sell = latest.get("strongSell", 0)

        total_buy  = strong_buy + buy
        total_sell = sell + strong_sell
        total      = total_buy + neutral + total_sell

        if total == 0:
            return {"signal": "NEUTRAL", "confidence": 0,
                    "reason": "Zero total recommendations"}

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
            "signal"     : signal,
            "confidence" : confidence,
            "strong_buy" : strong_buy,
            "buy"        : buy,
            "neutral"    : neutral,
            "sell"       : sell,
            "strong_sell": strong_sell,
            "period"     : latest.get("period", "N/A")
        }

    except Exception as e:
        return {"signal": "NEUTRAL", "confidence": 0,
                "error": str(e)}

# Model 2 - Polygon.io Technical Indicators
def polygon_prediction(ticker: str) -> dict:
    try:
        # Get RSI from Polygon
        rsi_url  = (f"https://api.polygon.io/v1/indicators/rsi/{ticker}"
                    f"?timespan=day&adjusted=true&window=14"
                    f"&series_type=close&order=desc&limit=1"
                    f"&apiKey={POLYGON_KEY}")
        rsi_resp = requests.get(rsi_url, timeout=15).json()

        # Get MACD from Polygon
        macd_url = (f"https://api.polygon.io/v1/indicators/macd/{ticker}"
                    f"?timespan=day&adjusted=true&short_window=12"
                    f"&long_window=26&signal_window=9"
                    f"&series_type=close&order=desc&limit=1"
                    f"&apiKey={POLYGON_KEY}")
        macd_resp = requests.get(macd_url, timeout=15).json()

        # Extract RSI
        if (rsi_resp.get("status") != "OK" or
            not rsi_resp.get("results", {}).get("values")):
            return {"signal": "NEUTRAL", "confidence": 0,
                    "reason": f"RSI failed: {rsi_resp.get('error', 'Unknown')}"}

        rsi_value = float(rsi_resp["results"]["values"][0]["value"])
        rsi_date  = rsi_resp["results"]["values"][0].get("timestamp", "N/A")

        # Extract MACD
        if (macd_resp.get("status") != "OK" or
            not macd_resp.get("results", {}).get("values")):
            return {"signal": "NEUTRAL", "confidence": 0,
                    "reason": f"MACD failed: {macd_resp.get('error', 'Unknown')}"}

        macd_data   = macd_resp["results"]["values"][0]
        macd_value  = float(macd_data["value"])
        macd_signal = float(macd_data["signal"])
        macd_hist   = float(macd_data["histogram"])

        # Scoring logic
        buy_score  = 0
        sell_score = 0

        # RSI scoring
        if rsi_value < 30:
            buy_score  += 3    # Strongly oversold
        elif rsi_value < 40:
            buy_score  += 2    # Oversold
        elif rsi_value < 50:
            buy_score  += 1    # Slightly oversold
        elif rsi_value > 70:
            sell_score += 3    # Strongly overbought
        elif rsi_value > 60:
            sell_score += 2    # Overbought
        elif rsi_value > 50:
            sell_score += 1    # Slightly overbought

        # MACD scoring
        if macd_value > macd_signal:
            buy_score  += 2    # Bullish crossover
        else:
            sell_score += 2    # Bearish crossover

        # Histogram scoring
        if macd_hist > 0:
            buy_score  += 1    # Positive momentum
        else:
            sell_score += 1    # Negative momentum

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

        return {
            "signal"     : signal,
            "confidence" : confidence,
            "rsi"        : round(rsi_value, 2),
            "macd"       : round(macd_value, 4),
            "macd_signal": round(macd_signal, 4),
            "macd_hist"  : round(macd_hist,  4),
            "date"       : rsi_date
        }

    except Exception as e:
        return {"signal": "NEUTRAL", "confidence": 0,
                "error": str(e)}

# Model 3 - Technicals using yfinance
def technicals_prediction(ticker: str) -> dict:
    try:
        stock = yf.Ticker(ticker)
        df    = stock.history(period="6mo")

        if df.empty or len(df) < 50:
            return {"signal": "NEUTRAL", "confidence": 0,
                    "reason": "Not enough data"}

        df.columns = [c.lower() for c in df.columns]
        close      = df["close"]
        high       = df["high"]
        low        = df["low"]
        volume     = df["volume"]

        # RSI
        delta    = close.diff()
        gain     = delta.where(delta > 0, 0)
        loss     = -delta.where(delta < 0, 0)
        avg_gain = gain.rolling(14).mean()
        avg_loss = loss.rolling(14).mean()
        rs       = avg_gain / avg_loss
        rsi      = (100 - (100 / (1 + rs))).iloc[-1]

        # MACD
        ema12       = close.ewm(span=12).mean()
        ema26       = close.ewm(span=26).mean()
        macd        = (ema12 - ema26).iloc[-1]
        macd_signal = (ema12 - ema26).ewm(span=9).mean().iloc[-1]

        # Bollinger Bands
        sma20    = close.rolling(20).mean()
        std20    = close.rolling(20).std()
        bb_upper = (sma20 + 2 * std20).iloc[-1]
        bb_lower = (sma20 - 2 * std20).iloc[-1]
        current  = close.iloc[-1]

        # Moving Averages
        sma20_val = sma20.iloc[-1]
        sma50_val = close.rolling(50).mean().iloc[-1]

        # Stochastic
        low14      = low.rolling(14).min()
        high14     = high.rolling(14).max()
        stoch_k    = ((close - low14) / (high14 - low14) * 100).iloc[-1]

        # Volume
        vol_avg  = volume.rolling(20).mean().iloc[-1]
        vol_curr = volume.iloc[-1]

        # Scoring
        buy_score  = 0
        sell_score = 0

        # RSI
        if rsi < 30:   buy_score  += 3
        elif rsi < 45: buy_score  += 1
        elif rsi > 70: sell_score += 3
        elif rsi > 55: sell_score += 1

        # MACD
        if macd > macd_signal: buy_score  += 2
        else:                  sell_score += 2

        # Bollinger
        if current <= bb_lower:  buy_score  += 2
        elif current >= bb_upper: sell_score += 2

        # Moving Average trend
        if current > sma20_val > sma50_val:   buy_score  += 2
        elif current < sma20_val < sma50_val: sell_score += 2

        # Stochastic
        if stoch_k < 20:   buy_score  += 1
        elif stoch_k > 80: sell_score += 1

        # Volume confirmation
        if vol_curr > vol_avg * 1.5:
            if buy_score > sell_score: buy_score  += 1
            else:                      sell_score += 1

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

        return {
            "signal"       : signal,
            "confidence"   : confidence,
            "rsi"          : round(rsi, 2),
            "macd"         : round(macd, 4),
            "stoch_k"      : round(stoch_k, 2),
            "current_price": round(current, 2),
            "above_sma50"  : bool(current > sma50_val),
            "bb_position"  : ("BELOW" if current < bb_lower
                              else "ABOVE" if current > bb_upper
                              else "INSIDE")
        }

    except Exception as e:
        return {"signal": "NEUTRAL", "confidence": 0,
                "error": str(e)}

# Model 4 - News Sentiment with Breaking News Detection
def news_sentiment_prediction(ticker: str) -> dict:
    try:
        NEWS_KEY     = os.getenv("NEWS_API_KEY")
        company_map  = {
            "AAPL"  : "Apple",
            "TSLA"  : "Tesla",
            "GOOGL" : "Google",
            "MSFT"  : "Microsoft",
            "AMZN"  : "Amazon",
            "META"  : "Meta Facebook",
            "NFLX"  : "Netflix",
            "NVDA"  : "Nvidia",
            "INTC"  : "Intel",
            "AMD"   : "AMD",
            "UBER"  : "Uber",
            "SPOT"  : "Spotify",
            "DIS"   : "Disney",
            "NKE"   : "Nike",
            "SSNLF" : "Samsung"
        }

        # Use company name for better news results
        query    = company_map.get(ticker, ticker)
        url      = (f"https://newsapi.org/v2/everything"
                    f"?q={query}+stock"
                    f"&language=en"
                    f"&sortBy=publishedAt"
                    f"&pageSize=10"
                    f"&apiKey={NEWS_KEY}")
        response = requests.get(url, timeout=15)
        data     = response.json()

        if data.get("status") != "ok":
            return {"signal": "NEUTRAL", "confidence": 0,
                    "reason": "News API failed",
                    "is_breaking": False,
                    "sentiment_score": 0.0}

        articles = data.get("articles", [])
        if not articles:
            return {"signal": "NEUTRAL", "confidence": 0,
                    "reason": "No articles found",
                    "is_breaking": False,
                    "sentiment_score": 0.0}

        # Keyword lists
        strong_positive = [
            "record high", "all time high", "beat expectations",
            "strong earnings", "revenue surge", "massive growth",
            "breakthrough", "partnership", "acquisition",
            "stock split", "buyback", "dividend increase"
        ]
        strong_negative = [
            "crash", "collapse", "bankruptcy", "fraud", "lawsuit",
            "sec investigation", "ceo arrested", "massive loss",
            "recall", "data breach", "hack", "fine", "penalty",
            "layoffs", "miss expectations", "revenue decline",
            "profit warning", "downgrade"
        ]
        positive_words = [
            "up", "rise", "gain", "growth", "profit", "bull",
            "surge", "high", "strong", "beat", "record", "rally",
            "positive", "buy", "upgrade", "boost", "success",
            "innovative", "expand", "revenue"
        ]
        negative_words = [
            "down", "fall", "loss", "drop", "bear", "low",
            "weak", "miss", "decline", "sell", "downgrade",
            "negative", "risk", "fear", "warning", "cut",
            "concern", "struggle", "debt", "volatile"
        ]

        total_score    = 0
        breaking_score = 0
        article_count  = len(articles)

        for article in articles:
            title = (article.get("title") or "").lower()
            desc  = (article.get("description") or "").lower()
            text  = title + " " + desc

            article_score = 0

            # Check strong breaking news keywords
            for phrase in strong_positive:
                if phrase in text:
                    breaking_score += 2
                    article_score  += 2

            for phrase in strong_negative:
                if phrase in text:
                    breaking_score -= 2
                    article_score  -= 2

            # Check normal keywords
            for word in positive_words:
                if word in text:
                    article_score += 1

            for word in negative_words:
                if word in text:
                    article_score -= 1

            total_score += article_score

        # Normalize score between -1 and 1
        max_possible = article_count * (
            len(positive_words) + len(strong_positive) * 2
        )
        if max_possible == 0:
            sentiment = 0.0
        else:
            sentiment = max(
                -1.0, min(1.0, total_score / max_possible)
            )

        # Detect breaking news
        is_breaking        = abs(breaking_score) >= 4
        is_crash_news      = breaking_score <= -4
        is_rally_news      = breaking_score >= 4

        # Generate signal
        if is_crash_news:
            signal     = "SELL"
            confidence = min(95.0, abs(breaking_score) * 10)
            signal_type = "BREAKING NEGATIVE"
        elif is_rally_news:
            signal     = "BUY"
            confidence = min(95.0, breaking_score * 10)
            signal_type = "BREAKING POSITIVE"
        elif sentiment > 0.3:
            signal      = "BUY"
            confidence  = round(sentiment * 100, 2)
            signal_type = "POSITIVE"
        elif sentiment < -0.3:
            signal      = "SELL"
            confidence  = round(abs(sentiment) * 100, 2)
            signal_type = "NEGATIVE"
        else:
            signal      = "NEUTRAL"
            confidence  = 50.0
            signal_type = "NEUTRAL"

        return {
            "signal"         : signal,
            "confidence"     : confidence,
            "sentiment_score": round(sentiment, 4),
            "breaking_score" : breaking_score,
            "is_breaking"    : is_breaking,
            "signal_type"    : signal_type,
            "articles_analyzed": article_count
        }

    except Exception as e:
        return {"signal": "NEUTRAL", "confidence": 0,
                "error": str(e), "is_breaking": False,
                "sentiment_score": 0.0}

# Ensemble Voting
def ensemble_prediction(ticker: str) -> dict:
    finnhub    = finnhub_prediction(ticker)
    polygon    = polygon_prediction(ticker)
    technicals = technicals_prediction(ticker)
    news       = news_sentiment_prediction(ticker)

    is_breaking   = news.get("is_breaking", False)
    breaking_score = news.get("breaking_score", 0)

    # Breaking news override - news overrides everything
    if is_breaking and breaking_score <= -4:
        final          = "SELL"
        avg_confidence = news.get("confidence", 0)
        override       = True
        override_reason = "BREAKING NEGATIVE NEWS OVERRIDE"

    elif is_breaking and breaking_score >= 4:
        final          = "BUY"
        avg_confidence = news.get("confidence", 0)
        override       = True
        override_reason = "BREAKING POSITIVE NEWS OVERRIDE"

    else:
        override        = False
        override_reason = None

        # Normal weighted voting
        # Finnhub counts double (professional analysts)
        signals = [
            finnhub["signal"],
            finnhub["signal"],    # Double weight
            polygon["signal"],
            technicals["signal"],
            news["signal"]
        ]

        confidences = [
            finnhub.get("confidence",    0),
            polygon.get("confidence",    0),
            technicals.get("confidence", 0),
            news.get("confidence",       0)
        ]

        buy_votes     = signals.count("BUY")
        sell_votes    = signals.count("SELL")
        neutral_votes = signals.count("NEUTRAL")

        if buy_votes >= 3:
            final = "BUY"
        elif sell_votes >= 3:
            final = "SELL"
        else:
            final = "NEUTRAL"

        avg_confidence = round(
            sum(confidences) / len(confidences), 2
        )

    # Final vote counts for display
    all_signals   = [finnhub["signal"], polygon["signal"],
                     technicals["signal"], news["signal"]]
    buy_votes     = all_signals.count("BUY")
    sell_votes    = all_signals.count("SELL")
    neutral_votes = all_signals.count("NEUTRAL")

    return {
        "final_signal"     : final,
        "confidence"       : avg_confidence,
        "finnhub_signal"   : finnhub["signal"],
        "polygon_signal"   : polygon["signal"],
        "technicals_signal": technicals["signal"],
        "news_signal"      : news["signal"],
        "news_type"        : news.get("signal_type", "NEUTRAL"),
        "sentiment_score"  : news.get("sentiment_score", 0),
        "is_breaking"      : is_breaking,
        "override"         : override,
        "override_reason"  : override_reason,
        "buy_votes"        : buy_votes,
        "sell_votes"       : sell_votes,
        "neutral_votes"    : neutral_votes,
        "finnhub_data"     : finnhub,
        "polygon_data"     : polygon,
        "technicals_data"  : technicals,
        "news_data"        : news
    }

# Watch stock in real time
def watch_stock(ticker: str, interval_seconds: int = 60):
    print(f"\nWatching {ticker} every {interval_seconds}s")
    print("Press Ctrl+C to stop\n")
    try:
        while True:
            now = datetime.now().strftime("%H:%M:%S")
            e   = ensemble_prediction(ticker)
            t   = e["technicals_data"]
            print(f"[{now}] {ticker} | "
                  f"Price: ${t.get('current_price', 'N/A')} | "
                  f"Signal: {e['final_signal']} | "
                  f"Confidence: {e['confidence']}% | "
                  f"Votes → BUY:{e['buy_votes']} "
                  f"SELL:{e['sell_votes']} "
                  f"NEUTRAL:{e['neutral_votes']}")
            time.sleep(interval_seconds)
    except KeyboardInterrupt:
        print(f"\nStopped watching {ticker}")

# Print full prediction details
def print_full_prediction(ticker: str):
    print(f"\n{'─' * 60}")
    print(f"Stock : {ticker}")
    print(f"Time  : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'─' * 60}")

    # Model 1
    f = finnhub_prediction(ticker)
    print(f"\nModel 1 - Finnhub (Analyst Recommendations):")
    print(f"  Signal      : {f['signal']}")
    print(f"  Confidence  : {f.get('confidence')}%")
    print(f"  Strong Buy  : {f.get('strong_buy',  'N/A')}")
    print(f"  Buy         : {f.get('buy',         'N/A')}")
    print(f"  Neutral     : {f.get('neutral',     'N/A')}")
    print(f"  Sell        : {f.get('sell',        'N/A')}")
    print(f"  Strong Sell : {f.get('strong_sell', 'N/A')}")
    print(f"  Period      : {f.get('period',      'N/A')}")
    if "error" in f:
        print(f"  Error       : {f['error']}")

    # Model 2
    p = polygon_prediction(ticker)
    print(f"\nModel 2 - Polygon.io (Technical Indicators):")
    print(f"  Signal      : {p['signal']}")
    print(f"  Confidence  : {p.get('confidence')}%")
    print(f"  RSI         : {p.get('rsi',         'N/A')}")
    print(f"  MACD        : {p.get('macd',        'N/A')}")
    print(f"  MACD Signal : {p.get('macd_signal', 'N/A')}")
    print(f"  MACD Hist   : {p.get('macd_hist',   'N/A')}")
    if "error" in p:
        print(f"  Error       : {p['error']}")
    if "reason" in p:
        print(f"  Reason      : {p['reason']}")

    # Model 3
    t = technicals_prediction(ticker)
    print(f"\nModel 3 - Technicals (yfinance Rules):")
    print(f"  Signal        : {t['signal']}")
    print(f"  Confidence    : {t.get('confidence')}%")
    print(f"  RSI           : {t.get('rsi',           'N/A')}")
    print(f"  MACD          : {t.get('macd',          'N/A')}")
    print(f"  Stochastic K  : {t.get('stoch_k',       'N/A')}")
    print(f"  Current Price : ${t.get('current_price','N/A')}")
    print(f"  BB Position   : {t.get('bb_position',  'N/A')}")
    print(f"  Above SMA50   : {t.get('above_sma50',  'N/A')}")
    if "error" in t:
        print(f"  Error         : {t['error']}")

# Model 4
    n = news_sentiment_prediction(ticker)
    print(f"\nModel 4 - News Sentiment:")
    print(f"  Signal           : {n['signal']}")
    print(f"  Confidence       : {n.get('confidence')}%")
    print(f"  Sentiment Score  : {n.get('sentiment_score')}")
    print(f"  Signal Type      : {n.get('signal_type', 'N/A')}")
    print(f"  Breaking News    : {n.get('is_breaking')}")
    print(f"  Articles Analyzed: {n.get('articles_analyzed', 'N/A')}")
    if "error" in n:
        print(f"  Error            : {n['error']}")
    
    # Ensemble
    e = ensemble_prediction(ticker)
    print(f"  Finnhub    voted : {e['finnhub_signal']}")
    print(f"  Polygon    voted : {e['polygon_signal']}")
    print(f"  Technicals voted : {e['technicals_signal']}")
    print(f"  News       voted : {e['news_signal']} "
          f"({e.get('news_type', '')})")
    if e.get("override"):
        print(f"  ⚠️  OVERRIDE     : {e['override_reason']}")
    print(f"  BUY    votes     : {e['buy_votes']}/4")
    print(f"  SELL   votes     : {e['sell_votes']}/4")
    print(f"  NEUTRAL votes    : {e['neutral_votes']}/4")
    print(f"  FINAL SIGNAL     : {e['final_signal']} "
          f"({e['confidence']}% confidence)")

# Main interactive loop
if __name__ == "__main__":
    print("=" * 60)
    print("REAL TIME STOCK PREDICTION TESTER")
    print("Models: Finnhub | Polygon.io | Technicals")
    print("=" * 60)
    print("Commands:")
    print("  AAPL        → Full prediction for single stock")
    print("  ALL         → Test all 5 default stocks")
    print("  WATCH AAPL  → Watch stock every 60 seconds")
    print("  QUIT        → Exit")
    print("=" * 60)

    while True:
        ticker = input("\nEnter ticker: ").upper().strip()

        if ticker == "QUIT":
            print("Exiting...")
            break

        elif ticker == "ALL":
            print("\nTesting all default stocks...\n")
            for stock in TEST_STOCKS:
                print(f"Testing {stock}...")
                e = ensemble_prediction(stock)
                t = e["technicals_data"]
                print(f"  Price      : ${t.get('current_price', 'N/A')}")
                print(f"  Finnhub    : {e['finnhub_signal']}")
                print(f"  Polygon    : {e['polygon_signal']}")
                print(f"  Technicals : {e['technicals_signal']}")
                print(f"  FINAL      : {e['final_signal']} "
                      f"({e['confidence']}%)\n")

        elif ticker.startswith("WATCH "):
            parts = ticker.split(" ")
            if len(parts) >= 2:
                watch_stock(parts[1], interval_seconds=60)
            else:
                print("Usage: WATCH AAPL")

        elif ticker == "":
            print("Please enter a ticker symbol")

        else:
            print_full_prediction(ticker)
