import sys
import os
from datetime import datetime
import asyncio

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import CONTRACT_ADDRESS, ALCHEMY_URL
from database.models import Prediction
from blockchain.hash_manager import generate_prediction_hash
from blockchain.web3_connector import Web3Connector

# ============================================================================
# BLOCKCHAIN SERVICE - MAIN OPERATIONS
# ============================================================================

# Global Web3 connector instance
web3_connector = None

def initialize_web3():
    """Initialize Web3 connector on first use"""
    global web3_connector
    if web3_connector is None:
        web3_connector = Web3Connector()
    return web3_connector


async def submit_prediction_to_blockchain(prediction: Prediction) -> dict:
    """Submit a prediction to the blockchain"""
    
    try:
        print(f"\n{'─'*60}")
        print(f"BLOCKCHAIN SUBMISSION FOR {prediction.ticker}")
        print(f"{'─'*60}")
        
        # Step 1: Generate hash
        data_hash = generate_prediction_hash(prediction)
        
        # Step 2: Initialize Web3 and submit
        w3 = initialize_web3()
        
        if not w3.is_connected():
            return {"success": False, "error": "Web3 connection failed"}
        
        # Submit to blockchain (wrapped in to_thread for safety)
        tx_result = await asyncio.to_thread(
            w3.store_prediction_on_chain,
            ticker=prediction.ticker,
            signal=prediction.signal,
            confidence=int(prediction.confidence),
            data_hash=data_hash
        )
        
        if not tx_result["success"]:
            return {"success": False, "error": f"Blockchain submission failed: {tx_result.get('error')}"}
        
        return {
            "success": True,
            "hash": data_hash,
            "tx_hash": tx_result["tx_hash"],
            "contract_address": CONTRACT_ADDRESS,
            "block_number": tx_result.get("block_number"),
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        print(f"❌ Blockchain submission error: {str(e)}")
        return {"success": False, "error": str(e)}


async def verify_prediction_on_blockchain(prediction_id: int, tx_hash: str) -> dict:
    """Verify a prediction is recorded on blockchain"""
    try:
        w3 = initialize_web3()
        if not w3.is_connected(): return {"success": False, "error": "Web3 connection failed"}
        
        # Use existing logic or prediction_id if tx_hash is empty
        if not tx_hash and prediction_id:
            result = await asyncio.to_thread(w3.get_prediction_by_id, prediction_id)
            if result["success"]:
                return {"success": True, "data": result["data"]}
        
        receipt = await asyncio.to_thread(w3.get_transaction_receipt, tx_hash)
        if not receipt: return {"success": False, "verified": False, "message": "Not found"}
        
        return {
            "success": True,
            "verified": receipt.get("status") == 1,
            "prediction_id": prediction_id,
            "tx_hash": tx_hash,
            "status": "Confirmed" if receipt.get("status") == 1 else "Failed"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


async def get_prediction_from_chain(ticker: str) -> dict:
    """Retrieve prediction data from blockchain"""
    try:
        w3 = initialize_web3()
        if not w3.is_connected(): return {"success": False, "error": "Web3 offline"}
        result = await asyncio.to_thread(w3.get_prediction_from_contract, ticker)
        return result
    except Exception as e:
        return {"success": False, "error": str(e)}


async def get_all_chain_predictions(limit: int = 50) -> dict:
    """Get all predictions stored on blockchain"""
    try:
        w3 = initialize_web3()
        if not w3.is_connected(): return {"success": False, "error": "Web3 offline"}
        
        total = await asyncio.to_thread(w3.get_total_predictions)
        predictions = []
        
        if total > 0:
            # Get latest entries up to limit
            start_id = max(1, total - limit + 1)
            for i in range(total, start_id - 1, -1):
                pred = await asyncio.to_thread(w3.get_prediction_by_id, i)
                if pred["success"]:
                    predictions.append(pred["data"])
        
        return {
            "success": True,
            "total_on_chain": total,
            "retrieved": len(predictions),
            "data": predictions
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


async def watch_transaction(tx_hash: str, timeout: int = 120, interval: int = 5) -> dict:
    """Watch a transaction until it's confirmed"""
    try:
        w3 = initialize_web3()
        if not w3.is_connected(): return {"success": False, "error": "Web3 offline"}
        
        elapsed = 0
        while elapsed < timeout:
            receipt = await asyncio.to_thread(w3.get_transaction_receipt, tx_hash)
            if receipt:
                return {
                    "success": True,
                    "data": {
                        "hash": tx_hash,
                        "status": "confirmed" if receipt.get("status") == 1 else "failed",
                        "block_number": receipt.get("blockNumber")
                    }
                }
            await asyncio.sleep(interval)
            elapsed += interval
        
        return {"success": False, "error": "Timeout"}
    except Exception as e:
        return {"success": False, "error": str(e)}
