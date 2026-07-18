import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY          = os.getenv("GROQ_API_KEY")
NEWS_API_KEY          = os.getenv("NEWS_API_KEY")
FINNHUB_API_KEY       = os.getenv("FINNHUB_API_KEY")
POLYGON_API_KEY       = os.getenv("POLYGON_API_KEY")
GEMINI_API_KEY        = os.getenv("GEMINI_API_KEY")
ALCHEMY_URL           = os.getenv("ALCHEMY_URL")
PRIVATE_KEY           = os.getenv("PRIVATE_KEY")
CONTRACT_ADDRESS      = os.getenv("CONTRACT_ADDRESS")

DATABASE_URL = "sqlite:///./stock_predictions.db"

# AI Model Settings
SUPPORTED_TICKERS = [
    # stocks
    "AAPL",    # Apple
    "TSLA",    # Tesla
    "GOOGL",   # Google
    "MSFT",    # Microsoft
    "AMZN",    # Amazon
    "META",    # Meta (Facebook)
    "NFLX",    # Netflix
    "NVDA",    # Nvidia
    "INTC",    # Intel
    "AMD",     # AMD
    "UBER",    # Uber
    "SPOT",    # Spotify
    "DIS",     # Disney
    "NKE",     # Nike
    "SSNLF",   # Samsung

    # cryptocurrencies
  #  "BTC-USD",    # Bitcoin
  # "ETH-USD",    # Ethereum
  #  "DOGE-USD",   # Dogecoin
  #  "BNB-USD",    # Binance Coin
  #  "SOL-USD",    # Solana
  #  "ADA-USD",    # Cardano
  #  "XRP-USD",    # XRP
  #  "DOT-USD",    # Polkadot
  #  "MATIC-USD",  # Polygon
  #  "LTC-USD",    # Litecoin
  #  "AVAX-USD",   # Avalanche
  #  "LINK-USD",   # Chainlink
  #  "SHIB-USD",   # Shiba Inu
]

PREDICTION_LABELS = ["BUY", "SELL", "NEUTRAL"]
LOOKBACK_DAYS = 600        # days for historical lookback
SEQUENCE_LENGTH = 100      # days for ltsm

# Blockchain Settings
BLOCKCHAIN_FILE = "./blockchain_data.json"

# News Settings
NEWS_ARTICLES_LIMIT = 5   # news fetch per ticker

# Server Settings
BACKEND_HOST = "0.0.0.0"
BACKEND_PORT = 8000
FRONTEND_URL = "http://localhost:5173"

# Validation - Check all required API keys
API_KEYS_REQUIRED = {
    "GROQ_API_KEY": GROQ_API_KEY,
    "GEMINI_API_KEY": GEMINI_API_KEY,
    "NEWS_API_KEY": NEWS_API_KEY,
    "FINNHUB_API_KEY": FINNHUB_API_KEY,
    "POLYGON_API_KEY": POLYGON_API_KEY,
    "ALCHEMY_URL": ALCHEMY_URL,
    "PRIVATE_KEY": PRIVATE_KEY,
    "CONTRACT_ADDRESS": CONTRACT_ADDRESS,
}

print("\n" + "="*50)
print("API KEY VALIDATION")
print("="*50)

for key_name, key_value in API_KEYS_REQUIRED.items():
    if not key_value:
        print(f"[!] WARNING: {key_name} not found in .env file")
    else:
        print(f"[OK] {key_name} loaded")

print("="*50 + "\n")