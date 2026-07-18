

import sys
import os
from datetime import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Minimal user interaction CLI for prediction + chatbot

def prompt(msg):
    return input(f"{msg}").strip()


def print_header(msg):
    print("\n" + "="*72)
    print(msg)
    print("="*72 + "\n")


def safe_import(module_name, attr=None):
    try:
        if attr:
            mod = __import__(module_name, fromlist=[attr])
            return getattr(mod, attr)
        return __import__(module_name, fromlist=["*"])
    except Exception as e:
        print(f"[Error] Could not import {module_name}: {e}")
        return None


def init_database():
    try:
        from database.connection import init_db
        init_db()
        print("Database initialized successfully.")
    except Exception as e:
        print(f"Database init failed: {e}")


def run_prediction_flow():
    from services.prediction_service import create_prediction, get_all_predictions

    ticker = prompt("Enter stock ticker for prediction (e.g., AAPL): ").upper()
    if not ticker:
        print("Ticker cannot be empty.")
        return

    print(f"Running prediction pipeline for {ticker}...")
    result = create_prediction(ticker)

    if not result.get("success"):
        print(f"Prediction failed: {result.get('error')}")
        return

    print("--- Prediction Result ---")
    print(f"ID: {result.get('prediction_id')}")
    print(f"Ticker: {result.get('ticker')}")
    print(f"Signal: {result.get('signal')}")
    print(f"Confidence: {result.get('confidence')}")
    print(f"Current Price: {result.get('price')}")
    sentiment = result.get('models', {}).get('news', {}).get('sentiment_score')
    print(f"Sentiment Score: {sentiment}")
    print(f"Blockchain Hash: {result.get('blockchain', {}).get('hash')}")

    print("\nShowing recent predictions (up to 5):")
    all_preds = get_all_predictions(limit=5)
    if all_preds.get("success"):
        for idx, p in enumerate(all_preds.get("predictions", []), start=1):
            print(f"  {idx}. {p['ticker']} - {p['signal']} ({p['confidence']}%) @ {p['timestamp']}")


import asyncio


def run_chatbot_flow():
    from chatbot.engine import chat

    print("Chatbot ready. Type 'exit' to return to main menu.")

    while True:
        user_msg = prompt("You: ")
        if user_msg.lower() in ["exit", "quit", "q"]:
            break

        ticker = prompt("Ticker context (optional, e.g., AAPL) or press Enter to skip: ").upper()
        try:
            response = asyncio.run(chat(user_msg, ticker=ticker if ticker else None))
        except Exception as e:
            print(f"Chatbot error: {e}")
            continue

        if isinstance(response, dict) and response.get("success"):
            print("--- Bot Response ---")
            print(response.get("response"))
            print("--------------------\n")
        else:
            print("--- Bot Error ---")
            print(response.get("error") if isinstance(response, dict) else response)
            print("-----------------")


def run_stock_analysis_flow():
    from data.fetchers.yahoo_finance import get_current_price, get_historical_data
    from data.fetchers.news_fetcher import get_stock_news

    ticker = prompt("Enter stock ticker (e.g., AAPL): ").upper()
    if not ticker:
        print("Ticker cannot be empty.")
        return

    print(f"Fetching stock data for {ticker}...")
    price = get_current_price(ticker)
    print(f"Current Price: {price}")

    hist = get_historical_data(ticker, 5)
    print(f"Historical data points (5 days): {len(hist) if hist is not None else 'N/A'}")

    news = get_stock_news(ticker)
    print(f"News articles fetched: {len(news)}")
    if news:
        print(f"Latest headline: {news[0].get('title')}")


def main():
    init_database()

    while True:
        print_header("Blockchain-AI Predictor - CLI")
        print("Select an option:")
        print("1. Run prediction pipeline (AI + DB + blockchain submit)")
        print("2. Run stock data analysis (price + history + news)")
        print("3. Use chatbot assistant")
        print("4. Exit")

        choice = prompt("Choice [1-4]: ")
        if choice == "1":
            run_prediction_flow()
        elif choice == "2":
            run_stock_analysis_flow()
        elif choice == "3":
            run_chatbot_flow()
        elif choice == "4":
            print("Exiting CLI. Thank you!")
            break
        else:
            print("Invalid option. Please choose 1-4.")


if __name__ == "__main__":
    main()
