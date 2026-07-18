from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean
from sqlalchemy.sql import func
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.connection import Base

# Predictions Table 
class Prediction(Base):
    __tablename__ = "predictions"

    id                = Column(Integer, primary_key=True, index=True)
    ticker            = Column(String, index=True)        # e.g. AAPL
    signal            = Column(String)                    # BUY / SELL / NEUTRAL
    confidence        = Column(Float)                     # e.g. 0.82
    finnhub_signal    = Column(String)                    # Finnhub analyst predictions
    polygon_signal    = Column(String)                    # Polygon API technical
    technicals_signal = Column(String)                    # Local technical analysis
    news_signal       = Column(String)                    # News sentiment analysis
    finnhub_confidence    = Column(Float)                 # Individual model confidences
    polygon_confidence    = Column(Float)
    technicals_confidence = Column(Float)
    news_confidence       = Column(Float)
    current_price     = Column(Float)                     # Stock price at prediction time
    sentiment_score   = Column(Float)                     # News sentiment score
    blockchain_hash   = Column(String, nullable=True)     # SHA-256 hash for blockchain
    tx_hash           = Column(String, nullable=True)     # Ethereum transaction hash
    contract_address  = Column(String, nullable=True)     # Smart contract address
    created_at        = Column(DateTime, default=func.now())  # Prediction timestamp
# Blockchain Blocks Table
class BlockchainBlock(Base):
    __tablename__ = "blockchain_blocks"

    id            = Column(Integer, primary_key=True, index=True)
    block_index   = Column(Integer, unique=True)          # Block number in chain
    ticker        = Column(String)                        # Stock ticker
    signal        = Column(String)                        # BUY / SELL / NEUTRAL
    confidence    = Column(Float)                         # Confidence score
    data_hash     = Column(String)                        # SHA-256 hash
    previous_hash = Column(String)                        # Previous block hash
    timestamp     = Column(DateTime, default=func.now())
    is_valid      = Column(Boolean, default=True)         # Chain validity flag

# model performance table
class ModelPerformance(Base):
    __tablename__ = "model_performance"

    id          = Column(Integer, primary_key=True, index=True)
    model_name  = Column(String)                          # LSTM / XGBoost / RandomForest
    ticker      = Column(String)                          # Which stock was tested
    accuracy    = Column(Float)                           # Overall accuracy score
    precision   = Column(Float)                           # Precision score
    recall      = Column(Float)                           # Recall score
    f1_score    = Column(Float)                           # F1 score
    total_predictions = Column(Integer)                   # How many predictions made
    correct_predictions = Column(Integer)                 # How many were correct
    evaluated_at = Column(DateTime, default=func.now())

# stock cache table
class StockCache(Base):
    __tablename__ = "stock_cache"

    id           = Column(Integer, primary_key=True, index=True)
    ticker       = Column(String, unique=True, index=True)
    current_price = Column(Float)                         # Latest price
    open_price   = Column(Float)                          # Opening price
    high_price   = Column(Float)                          # Day high
    low_price    = Column(Float)                          # Day low
    volume       = Column(Integer)                        # Trading volume
    last_updated = Column(DateTime, default=func.now())   # When cache was last refreshed