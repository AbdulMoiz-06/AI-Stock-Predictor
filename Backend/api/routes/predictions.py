"""
Predictions API Routes
Handles all prediction-related endpoints
"""

from fastapi import APIRouter, HTTPException, Query
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from services.prediction_service import (
    create_prediction,
    get_prediction_by_id,
    get_predictions_by_ticker,
    get_all_predictions
)

# Create router
router = APIRouter(prefix="/predictions", tags=["predictions"])


# ============================================================================
# RESPONSE MODELS
# ============================================================================

class PredictionResponse:
    """Response model for prediction"""
    def __init__(self, data: dict):
        self.success = True
        self.data = data


# ============================================================================
# ROUTES
# ============================================================================

@router.post("/", response_model=dict)
async def create_new_prediction(ticker: str = Query(..., description="Stock ticker symbol")):
    """
    Create a new prediction for a stock
    
    **Endpoint**: POST /predictions/
    
    **Query Parameters**:
    - ticker (str): Stock ticker symbol (e.g., AAPL, GOOGL)
    
    **Returns**:
    - id: Prediction ID in database
    - ticker: Stock symbol
    - signal: BUY/SELL/NEUTRAL
    - confidence: Overall confidence (0-100)
    - model_breakdown: Individual model signals
    - blockchain_status: Blockchain submission status
    
    **Example Response**:
    ```json
    {
        "success": true,
        "prediction": {
            "id": 1,
            "ticker": "AAPL",
            "signal": "BUY",
            "confidence": 85,
            "model_breakdown": {
                "finnhub_signal": "BUY",
                "polygon_signal": "SELL",
                "technicals_signal": "BUY",
                "news_signal": "NEUTRAL"
            },
            "blockchain": {
                "submitted": true,
                "tx_hash": "0x123abc...",
                "status": "confirmed"
            }
        }
    }
    ```
    
    **Errors**:
    - 400: Invalid ticker
    - 500: Prediction creation failed
    """
    
    try:
        if not ticker or len(ticker) == 0:
            raise HTTPException(status_code=400, detail="Ticker symbol required")
        
        ticker = ticker.upper().strip()
        
        result = await create_prediction(ticker)
        
        if not result.get("success"):
            raise HTTPException(
                status_code=500,
                detail=result.get("error", "Failed to create prediction")
            )
        
        return {
            "success": True,
            "prediction": result.get("data")
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating prediction: {str(e)}")


@router.get("/{prediction_id}", response_model=dict)
async def get_prediction(prediction_id: int):
    """
    Get a specific prediction by ID
    
    **Endpoint**: GET /predictions/{prediction_id}
    
    **Path Parameters**:
    - prediction_id (int): ID of the prediction
    
    **Returns**:
    - Prediction details with model breakdown and blockchain info
    
    **Example Response**:
    ```json
    {
        "success": true,
        "prediction": {
            "id": 1,
            "ticker": "AAPL",
            "signal": "BUY",
            "confidence": 85,
            "timestamp": "2026-03-27T10:30:00"
        }
    }
    ```
    
    **Errors**:
    - 404: Prediction not found
    - 400: Invalid ID
    """
    
    try:
        if prediction_id <= 0:
            raise HTTPException(status_code=400, detail="Invalid prediction ID")
        
        result = await get_prediction_by_id(prediction_id)
        
        if not result.get("success"):
            raise HTTPException(
                status_code=404,
                detail=f"Prediction {prediction_id} not found"
            )
        
        return {
            "success": True,
            "prediction": result.get("data")
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving prediction: {str(e)}")


@router.get("/ticker/{ticker}", response_model=dict)
async def get_ticker_history(
    ticker: str,
    limit: int = Query(10, ge=1, le=100, description="Max number of predictions to return")
):
    """
    Get prediction history for a specific ticker
    
    **Endpoint**: GET /predictions/ticker/{ticker}
    
    **Path Parameters**:
    - ticker (str): Stock ticker symbol
    
    **Query Parameters**:
    - limit (int): Maximum number of predictions (default: 10, max: 100)
    
    **Returns**:
    - List of predictions for the ticker, ordered by most recent first
    
    **Example Response**:
    ```json
    {
        "success": true,
        "ticker": "AAPL",
        "count": 5,
        "predictions": [
            {
                "id": 5,
                "ticker": "AAPL",
                "signal": "BUY",
                "confidence": 85,
                "timestamp": "2026-03-27T10:30:00"
            },
            {
                "id": 4,
                "ticker": "AAPL",
                "signal": "SELL",
                "confidence": 72,
                "timestamp": "2026-03-26T15:45:00"
            }
        ]
    }
    ```
    
    **Errors**:
    - 400: Invalid ticker
    - 404: No predictions found for ticker
    """
    
    try:
        if not ticker or len(ticker) == 0:
            raise HTTPException(status_code=400, detail="Ticker symbol required")
        
        ticker = ticker.upper().strip()
        
        result = await get_predictions_by_ticker(ticker, limit)
        
        if not result.get("success"):
            raise HTTPException(
                status_code=404,
                detail=f"No predictions found for {ticker}"
            )
        
        predictions = result.get("data", [])
        
        return {
            "success": True,
            "ticker": ticker,
            "count": len(predictions),
            "predictions": predictions
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving ticker history: {str(e)}")


@router.get("/", response_model=dict)
async def get_all_predictions_endpoint(
    skip: int = Query(0, ge=0, description="Number of predictions to skip"),
    limit: int = Query(20, ge=1, le=100, description="Max number of predictions to return")
):
    """
    Get all predictions with pagination
    
    **Endpoint**: GET /predictions/
    
    **Query Parameters**:
    - skip (int): Number of predictions to skip (default: 0)
    - limit (int): Maximum number of predictions (default: 20, max: 100)
    
    **Returns**:
    - List of predictions with pagination info
    
    **Example Response**:
    ```json
    {
        "success": true,
        "count": 20,
        "total": 150,
        "skip": 0,
        "limit": 20,
        "predictions": [...]
    }
    ```
    
    **Errors**:
    - 500: Database error
    """
    
    try:
        result = await get_all_predictions(skip, limit)
        
        if not result.get("success"):
            raise HTTPException(
                status_code=500,
                detail="Failed to retrieve predictions"
            )
        
        return {
            "success": True,
            "count": len(result.get("data", [])),
            "total": result.get("total", 0),
            "skip": skip,
            "limit": limit,
            "predictions": result.get("data", [])
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving predictions: {str(e)}")


# ============================================================================
# TEST SECTION
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("PREDICTIONS ROUTES TEST")
    print("="*60)
    
    print("\n[INFO] This router is meant to be included in FastAPI app:")
    print("""
    from api.routes.predictions import router as predictions_router
    app.include_router(predictions_router)
    """)
    
    print("\nAvailable endpoints:")
    print("  POST   /predictions/                 - Create new prediction")
    print("  GET    /predictions/{prediction_id}  - Get prediction by ID")
    print("  GET    /predictions/ticker/{ticker}  - Get ticker history")
    print("  GET    /predictions/                 - Get all predictions")
    
    print("\nTo test:")
    print("  1. Start FastAPI server: python main.py")
    print("  2. Visit http://localhost:8000/docs")
    print("  3. Try POST /predictions/?ticker=AAPL")
    
    print("\n" + "="*60 + "\n")
