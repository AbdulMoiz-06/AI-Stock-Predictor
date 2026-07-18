"""
Blockchain API Routes
Handles blockchain verification and ledger endpoints
"""

from fastapi import APIRouter, HTTPException, Query
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from services.blockchain_service import (
    submit_prediction_to_blockchain,
    verify_prediction_on_blockchain,
    get_prediction_from_chain,
    get_all_chain_predictions,
    watch_transaction
)
from blockchain.web3_connector import get_web3_connector

# Create router
router = APIRouter(prefix="/blockchain", tags=["blockchain"])


# ============================================================================
# ROUTES
# ============================================================================

@router.get("/status", response_model=dict)
async def blockchain_status():
    """
    Get blockchain connection status
    
    **Endpoint**: GET /blockchain/status
    
    **Returns**:
    - Connected status
    - Network information
    - Contract details
    
    **Example Response**:
    ```json
    {
        "success": true,
        "blockchain": {
            "connected": true,
            "network": "Ethereum Sepolia",
            "chain_id": 11155111,
            "contract_address": "0x123abc...",
            "total_predictions": 42
        }
    }
    ```
    """
    
    try:
        connector = get_web3_connector()
        
        return {
            "success": True,
            "blockchain": {
                "connected": connector.is_connected(),
                "total_predictions": connector.get_total_predictions() if connector.is_connected() else 0,
                "contract_address": os.environ.get("CONTRACT_ADDRESS", "Not configured"),
                "has_account": connector.account is not None
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error checking blockchain status: {str(e)}")


@router.post("/submit", response_model=dict)
async def submit_to_blockchain(
    prediction_id: int = Query(..., description="Prediction ID to submit")
):
    """
    Submit a prediction to blockchain
    
    **Endpoint**: POST /blockchain/submit
    
    **Query Parameters**:
    - prediction_id (int): ID of the prediction to submit
    
    **Returns**:
    - Transaction hash
    - Block number (if confirmed)
    - Submission status
    
    **Example Response**:
    ```json
    {
        "success": true,
        "blockchain": {
            "tx_hash": "0x123abc...",
            "status": "confirmed",
            "block_number": 5123456,
            "gas_used": 95000
        }
    }
    ```
    
    **Errors**:
    - 400: Invalid prediction ID
    - 404: Prediction not found
    - 500: Blockchain submission failed
    """
    
    try:
        if prediction_id <= 0:
            raise HTTPException(status_code=400, detail="Invalid prediction ID")
        
        # Get prediction from database
        from database.models import Prediction
        from database.connection import SessionLocal
        
        db = SessionLocal()
        pred = db.query(Prediction).filter(Prediction.id == prediction_id).first()
        db.close()
        
        if not pred:
            raise HTTPException(status_code=404, detail=f"Prediction {prediction_id} not found")
        
        # Submit to blockchain
        result = await submit_prediction_to_blockchain({
            "id": pred.id,
            "ticker": pred.ticker,
            "signal": pred.signal,
            "confidence": pred.confidence,
            "hash": pred.blockchain_hash or ""
        })
        
        if not result.get("success"):
            raise HTTPException(
                status_code=500,
                detail=result.get("error", "Failed to submit to blockchain")
            )
        
        return {
            "success": True,
            "blockchain": result.get("data", {})
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error submitting to blockchain: {str(e)}")


@router.get("/predictions/{prediction_id}", response_model=dict)
async def get_blockchain_prediction(prediction_id: int):
    """
    Get a prediction from blockchain with verification
    
    **Endpoint**: GET /blockchain/predictions/{prediction_id}
    
    **Path Parameters**:
    - prediction_id (int): Prediction ID on blockchain
    
    **Returns**:
    - Full prediction data from chain
    - Submitter address
    - Block information
    - Hash verification status
    
    **Example Response**:
    ```json
    {
        "success": true,
        "prediction": {
            "id": 1,
            "ticker": "AAPL",
            "signal": "BUY",
            "confidence": 85,
            "hash": "0xabc123...",
            "timestamp": 1711500600,
            "submitter": "0xUser123...",
            "verified": true
        }
    }
    ```
    
    **Errors**:
    - 400: Invalid ID
    - 404: Not found on blockchain
    - 500: Verification failed
    """
    
    try:
        if prediction_id <= 0:
            raise HTTPException(status_code=400, detail="Invalid prediction ID")
        
        result = await verify_prediction_on_blockchain(prediction_id, "")
        
        if not result.get("success"):
            raise HTTPException(
                status_code=404,
                detail=result.get("error", f"Prediction {prediction_id} not found on blockchain")
            )
        
        return {
            "success": True,
            "prediction": result.get("data", {})
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving blockchain prediction: {str(e)}")


@router.get("/predictions/ticker/{ticker}", response_model=dict)
async def get_blockchain_ticker_prediction(ticker: str):
    """
    Get the latest prediction for a ticker from blockchain
    
    **Endpoint**: GET /blockchain/predictions/ticker/{ticker}
    
    **Path Parameters**:
    - ticker (str): Stock ticker symbol
    
    **Returns**:
    - Latest on-chain prediction for the ticker
    - All associated data
    
    **Example Response**:
    ```json
    {
        "success": true,
        "ticker": "AAPL",
        "prediction": {
            "id": 42,
            "signal": "BUY",
            "confidence": 85,
            "hash": "0xabc...",
            "block_number": 5123456
        }
    }
    ```
    
    **Errors**:
    - 400: Invalid ticker
    - 404: No predictions for ticker on chain
    """
    
    try:
        if not ticker or len(ticker) == 0:
            raise HTTPException(status_code=400, detail="Ticker symbol required")
        
        ticker = ticker.upper().strip()
        
        result = await get_prediction_from_chain(ticker)
        
        if not result.get("success"):
            raise HTTPException(
                status_code=404,
                detail=f"No predictions found for {ticker} on blockchain"
            )
        
        return {
            "success": True,
            "ticker": ticker,
            "prediction": result.get("data", {})
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving blockchain ticker prediction: {str(e)}")


@router.get("/predictions", response_model=dict)
async def get_all_blockchain_predictions(
    limit: int = Query(50, ge=1, le=100, description="Max results")
):
    """
    Get all predictions from blockchain
    
    **Endpoint**: GET /blockchain/predictions
    
    **Query Parameters**:
    - limit (int): Maximum number of predictions (default: 50, max: 100)
    
    **Returns**:
    - List of all on-chain predictions
    - Total count
    
    **Example Response**:
    ```json
    {
        "success": true,
        "total": 42,
        "count": 42,
        "predictions": [
            {
                "id": 1,
                "ticker": "AAPL",
                "signal": "BUY",
                "confidence": 85
            },
            ...
        ]
    }
    ```
    """
    
    try:
        result = await get_all_chain_predictions(limit)
        
        if not result.get("success"):
            raise HTTPException(
                status_code=500,
                detail=result.get("error", "Failed to retrieve blockchain predictions")
            )
        
        predictions = result.get("data", [])
        
        return {
            "success": True,
            "total": len(predictions),
            "count": len(predictions),
            "limit": limit,
            "predictions": predictions
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving blockchain predictions: {str(e)}")


@router.get("/transaction/{tx_hash}", response_model=dict)
async def get_transaction_status(tx_hash: str):
    """
    Get status of a blockchain transaction
    
    **Endpoint**: GET /blockchain/transaction/{tx_hash}
    
    **Path Parameters**:
    - tx_hash (str): Transaction hash (with or without 0x prefix)
    
    **Returns**:
    - Transaction status (pending/confirmed/failed)
    - Block number
    - Gas used
    - Confirmation details
    
    **Example Response**:
    ```json
    {
        "success": true,
        "transaction": {
            "hash": "0x123abc...",
            "status": "confirmed",
            "block_number": 5123456,
            "gas_used": 95000,
            "from": "0xUser...",
            "to": "0xContract..."
        }
    }
    ```
    
    **Errors**:
    - 400: Invalid hash format
    - 404: Transaction not found
    """
    
    try:
        if not tx_hash or len(tx_hash) == 0:
            raise HTTPException(status_code=400, detail="Transaction hash required")
        
        # Normalize hash
        if not tx_hash.startswith("0x"):
            tx_hash = "0x" + tx_hash
        
        connector = get_web3_connector()
        
        if not connector.is_connected():
            raise HTTPException(status_code=500, detail="Blockchain not connected")
        
        receipt = connector.get_transaction_receipt(tx_hash)
        
        if not receipt:
            raise HTTPException(status_code=404, detail="Transaction not found")
        
        status_str = "confirmed" if receipt['status'] == 1 else "failed"
        
        return {
            "success": True,
            "transaction": {
                "hash": tx_hash,
                "status": status_str,
                "block_number": receipt.get('blockNumber'),
                "gas_used": receipt.get('gasUsed'),
                "from": receipt.get('from'),
                "to": receipt.get('to')
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving transaction: {str(e)}")


@router.post("/watch/{tx_hash}", response_model=dict)
async def watch_blockchain_transaction(
    tx_hash: str,
    timeout: int = Query(120, ge=10, le=600, description="Timeout in seconds")
):
    """
    Watch a transaction and wait for confirmation
    
    **Endpoint**: POST /blockchain/watch/{tx_hash}
    
    **Path Parameters**:
    - tx_hash (str): Transaction hash
    
    **Query Parameters**:
    - timeout (int): How long to wait in seconds (default: 120, max: 600)
    
    **Returns**:
    - Final transaction status
    - Confirmation time
    
    **Example Response**:
    ```json
    {
        "success": true,
        "transaction": {
            "hash": "0x123abc...",
            "status": "confirmed",
            "block_number": 5123456,
            "wait_time_seconds": 45
        }
    }
    ```
    
    **Errors**:
    - 400: Invalid hash format
    - 408: Timeout waiting for confirmation
    """
    
    try:
        if not tx_hash or len(tx_hash) == 0:
            raise HTTPException(status_code=400, detail="Transaction hash required")
        
        # Normalize hash
        if not tx_hash.startswith("0x"):
            tx_hash = "0x" + tx_hash
        
        result = await watch_transaction(tx_hash, timeout, interval=5)
        
        if not result.get("success"):
            if "timeout" in result.get("error", "").lower():
                raise HTTPException(status_code=408, detail=result.get("error"))
            else:
                raise HTTPException(status_code=500, detail=result.get("error"))
        
        return {
            "success": True,
            "transaction": result.get("data", {})
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error watching transaction: {str(e)}")


@router.get("/ledger", response_model=dict)
async def get_blockchain_ledger(
    limit: int = Query(100, ge=1, le=500, description="Max entries")
):
    """
    Get complete blockchain ledger of predictions
    
    **Endpoint**: GET /blockchain/ledger
    
    **Query Parameters**:
    - limit (int): Maximum number of ledger entries (default: 100, max: 500)
    
    **Returns**:
    - Complete ledger with all predictions
    - Timestamps and addresses
    - Verification status
    
    **Example Response**:
    ```json
    {
        "success": true,
        "ledger": {
            "total_entries": 42,
            "network": "Ethereum Sepolia",
            "contract_address": "0x123abc...",
            "entries": [
                {
                    "id": 1,
                    "ticker": "AAPL",
                    "signal": "BUY",
                    "confidence": 85,
                    "submitted_by": "0xUser...",
                    "block_number": 5123400,
                    "timestamp": 1711500600
                },
                ...
            ]
        }
    }
    ```
    """
    
    try:
        result = await get_all_chain_predictions(min(limit, 500))
        
        if not result.get("success"):
            raise HTTPException(
                status_code=500,
                detail=result.get("error")
            )
        
        return {
            "success": True,
            "ledger": {
                "total_entries": len(result.get("data", [])),
                "entries": result.get("data", []),
                "limit": limit
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving ledger: {str(e)}")


# ============================================================================
# TEST SECTION
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("BLOCKCHAIN ROUTES TEST")
    print("="*60)
    
    print("\n[INFO] This router is meant to be included in FastAPI app:")
    print("""
    from api.routes.blockchain import router as blockchain_router
    app.include_router(blockchain_router)
    """)
    
    print("\nAvailable endpoints:")
    print("  GET    /blockchain/status               - Check blockchain status")
    print("  POST   /blockchain/submit               - Submit prediction to chain")
    print("  GET    /blockchain/predictions/{id}     - Get prediction from chain")
    print("  GET    /blockchain/predictions/ticker/{ticker} - Get latest by ticker")
    print("  GET    /blockchain/predictions          - Get all on-chain predictions")
    print("  GET    /blockchain/transaction/{hash}   - Check TX status")
    print("  POST   /blockchain/watch/{hash}         - Watch for confirmation")
    print("  GET    /blockchain/ledger               - Get complete ledger")
    
    print("\nTo test:")
    print("  1. Start FastAPI server: python main.py")
    print("  2. Visit http://localhost:8000/docs")
    print("  3. Try GET /blockchain/status")
    print("  4. Try GET /blockchain/predictions")
    
    print("\n" + "="*60 + "\n")
