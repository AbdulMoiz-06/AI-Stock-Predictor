from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# Prediction Schemas 

class PredictionRequest(BaseModel):
    ticker: str                          # Stock ticker user wants to predict

class IndividualModelResult(BaseModel):
    model_name: str                      # LSTM / XGBoost / RandomForest
    signal: str                          # BUY / SELL / NEUTRAL
    confidence: float                    # Individual model confidence

class PredictionResponse(BaseModel):
    ticker: str
    final_signal: str                    # Final ensemble signal
    confidence: float                    # Final confidence percentage
    current_price: float                 # Stock price right now
    sentiment_score: float               # News sentiment score
    lstm_signal: str                     # LSTM individual vote
    xgboost_signal: str                  # XGBoost individual vote
    rf_signal: str                       # Random Forest individual vote
    blockchain_hash: str                 # Hash stored on blockchain
    block_index: int                     # Block number in chain
    tx_hash: str                         # Ethereum transaction hash
    contract_address: str                # Deployed contract address
    created_at: datetime                 # When prediction was made
    model_results: List[IndividualModelResult]  # All model details

    class Config:
        from_attributes = True

# Stock Schemas 

class StockRequest(BaseModel):
    ticker: str                          # Stock ticker to fetch

class StockPriceResponse(BaseModel):
    ticker: str
    current_price: float
    open_price: float
    high_price: float
    low_price: float
    volume: int
    last_updated: datetime

    class Config:
        from_attributes = True

class StockHistoryResponse(BaseModel):
    ticker: str
    dates: List[str]                     # List of dates
    open: List[float]                    # Opening prices
    close: List[float]                   # Closing prices
    high: List[float]                    # Daily highs
    low: List[float]                     # Daily lows
    volume: List[int]                    # Daily volumes

# Blockchain Schemas 

class BlockResponse(BaseModel):
    block_index: int
    ticker: str
    signal: str
    confidence: float
    data_hash: str
    previous_hash: str
    timestamp: datetime
    is_valid: bool

    class Config:
        from_attributes = True

class ChainValidityResponse(BaseModel):
    is_valid: bool                       # True = chain intact, False = tampered
    total_blocks: int                    # Total blocks in chain
    message: str                         # Human readable status message

class HashVerifyRequest(BaseModel):
    block_index: int                     # Which block to verify
    hash_to_verify: str                  # Hash string to check

class HashVerifyResponse(BaseModel):
    block_index: int
    is_valid: bool                       # True = original, False = tampered
    message: str                         # Human readable result

# Chatbot Schemas 

class ChatRequest(BaseModel):
    message: str                         # User's question
    ticker: Optional[str] = None         # Optional stock context

class ChatResponse(BaseModel):
    response: str                        # AI generated answer
    ticker: Optional[str] = None         # Stock context if any

# Model Performance Schemas 

class ModelPerformanceResponse(BaseModel):
    model_name: str
    ticker: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    total_predictions: int
    correct_predictions: int
    evaluated_at: datetime

    class Config:
        from_attributes = True

class AllModelsPerformanceResponse(BaseModel):
    ticker: str
    models: List[ModelPerformanceResponse]  # All three models comparison