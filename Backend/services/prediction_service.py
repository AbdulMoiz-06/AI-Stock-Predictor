import sys
import os
import asyncio
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_models.ensemble_model import predict as ensemble_predict
from database.connection import SessionLocal
from database.models import Prediction
from config import SUPPORTED_TICKERS

# ============================================================================
# PREDICTION SERVICE
# ============================================================================

async def create_prediction(ticker: str) -> dict:
    """Complete prediction pipeline (Async)"""
    try:
        if ticker not in SUPPORTED_TICKERS:
            return {"success": False, "error": f"Ticker '{ticker}' not supported."}
        
        # Run ensemble model (wrapped in thread since it's sync)
        print(f"[1/3] Running ensemble model for {ticker}...")
        ensemble_result = await asyncio.to_thread(ensemble_predict, ticker)
        
        if "error" in ensemble_result:
            return {"success": False, "error": ensemble_result["error"]}
        
        # Save to database
        db = SessionLocal()
        try:
            prediction = Prediction(
                ticker=ticker,
                signal=ensemble_result["final_signal"],
                confidence=ensemble_result["confidence"],
                finnhub_signal=ensemble_result["finnhub_signal"],
                polygon_signal=ensemble_result["polygon_signal"],
                technicals_signal=ensemble_result["technicals_signal"],
                news_signal=ensemble_result["news_signal"],
                finnhub_confidence=ensemble_result["finnhub_data"].get("confidence", 0),
                polygon_confidence=ensemble_result["polygon_data"].get("confidence", 0),
                technicals_confidence=ensemble_result["technicals_data"].get("confidence", 0),
                news_confidence=ensemble_result["news_data"].get("confidence", 0),
                current_price=ensemble_result.get("current_price", 0),
                sentiment_score=ensemble_result.get("sentiment_score", 0)
            )
            db.add(prediction)
            db.commit()
            db.refresh(prediction)
            
            # Submit to blockchain (now async)
            from services.blockchain_service import submit_prediction_to_blockchain
            blockchain_result = await submit_prediction_to_blockchain(prediction)
            
            if blockchain_result.get("success"):
                prediction.blockchain_hash = blockchain_result.get("hash")
                prediction.tx_hash = blockchain_result.get("tx_hash")
                prediction.contract_address = blockchain_result.get("contract_address")
                db.commit()
            
            return {
                "success": True,
                "data": {
                    "id": prediction.id,
                    "ticker": ticker,
                    "signal": prediction.signal,
                    "confidence": prediction.confidence,
                    "price": prediction.current_price,
                    "blockchain": {
                        "submitted": prediction.blockchain_hash is not None,
                        "tx_hash": prediction.tx_hash
                    }
                }
            }
        finally:
            db.close()
            
    except Exception as e:
        return {"success": False, "error": str(e)}


async def get_prediction_by_id(prediction_id: int) -> dict:
    """Retrieve prediction by ID (Async)"""
    try:
        db = SessionLocal()
        prediction = db.query(Prediction).filter(Prediction.id == prediction_id).first()
        db.close()
        
        if not prediction: return {"success": False, "error": "Not found"}
        
        return {
            "success": True,
            "data": {
                "id": prediction.id,
                "ticker": prediction.ticker,
                "signal": prediction.signal,
                "confidence": prediction.confidence,
                "timestamp": prediction.created_at.isoformat() if prediction.created_at else None
            }
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


async def get_predictions_by_ticker(ticker: str, limit: int = 10) -> dict:
    """Get history for ticker (Async)"""
    try:
        db = SessionLocal()
        predictions = db.query(Prediction).filter(Prediction.ticker == ticker).order_by(Prediction.created_at.desc()).limit(limit).all()
        db.close()
        
        return {
            "success": True,
            "data": [
                {"id": p.id, "signal": p.signal, "confidence": p.confidence, "timestamp": p.created_at.isoformat()}
                for p in predictions
            ]
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


async def get_all_predictions(skip: int = 0, limit: int = 20) -> dict:
    """Get all predictions (Async)"""
    try:
        db = SessionLocal()
        predictions = db.query(Prediction).order_by(Prediction.created_at.desc()).offset(skip).limit(limit).all()
        total = db.query(Prediction).count()
        db.close()
        
        return {
            "success": True,
            "total": total,
            "data": [
                {"id": p.id, "ticker": p.ticker, "signal": p.signal, "confidence": p.confidence, "timestamp": p.created_at.isoformat()}
                for p in predictions
            ]
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
