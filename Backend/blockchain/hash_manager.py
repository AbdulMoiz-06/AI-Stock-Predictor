"""
Hash Manager - Generates cryptographic hashes for blockchain recording
Creates SHA-256 hashes of prediction data for immutable blockchain storage
"""

import hashlib
import json
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ============================================================================
# HASH GENERATION FUNCTIONS
# ============================================================================

def generate_prediction_hash(prediction) -> str:
    """
    Generate SHA-256 hash of prediction data
    
    This hash ensures that:
    - Prediction data is immutable (any change invalidates hash)
    - Data integrity can be verified on blockchain
    - Same prediction always generates same hash
    
    Args:
        prediction: Database Prediction object or dict
    
    Returns:
        str: SHA-256 hash in hexadecimal format (64 characters)
    
    Example:
        >>> hash_value = generate_prediction_hash(prediction_object)
        >>> len(hash_value)
        64
        >>> hash_value
        'a1b2c3d4e5f6g7h8i9j0...(64 chars total)...'
    """
    
    try:
        # Handle both dict and Prediction object
        if isinstance(prediction, dict):
            data = {
                "ticker": str(prediction.get("ticker", "")).upper(),
                "signal": str(prediction.get("signal", "")).upper(),
                "confidence": float(prediction.get("confidence", 0)),
                "finnhub_signal": str(prediction.get("finnhub_signal", "")).upper(),
                "polygon_signal": str(prediction.get("polygon_signal", "")).upper(),
                "technicals_signal": str(prediction.get("technicals_signal", "")).upper(),
                "news_signal": str(prediction.get("news_signal", "")).upper(),
                "finnhub_confidence": float(prediction.get("finnhub_confidence", 0) or 0),
                "polygon_confidence": float(prediction.get("polygon_confidence", 0) or 0),
                "technicals_confidence": float(prediction.get("technicals_confidence", 0) or 0),
                "news_confidence": float(prediction.get("news_confidence", 0) or 0),
                "current_price": float(prediction.get("current_price", 0) or 0),
                "sentiment_score": float(prediction.get("sentiment_score", 0) or 0),
                "created_at": prediction.get("created_at", "unknown")
            }
        else:
            # Build data dictionary in sorted order for consistency
            # Important: Same data always produces same hash
            data = {
                "ticker": str(prediction.ticker).upper(),
                "signal": str(prediction.signal).upper(),
                "confidence": float(prediction.confidence),
                "finnhub_signal": str(prediction.finnhub_signal).upper(),
                "polygon_signal": str(prediction.polygon_signal).upper(),
                "technicals_signal": str(prediction.technicals_signal).upper(),
                "news_signal": str(prediction.news_signal).upper(),
                "finnhub_confidence": float(prediction.finnhub_confidence or 0),
                "polygon_confidence": float(prediction.polygon_confidence or 0),
                "technicals_confidence": float(prediction.technicals_confidence or 0),
                "news_confidence": float(prediction.news_confidence or 0),
                "current_price": float(prediction.current_price or 0),
                "sentiment_score": float(prediction.sentiment_score or 0),
                "created_at": prediction.created_at.isoformat() if prediction.created_at else "unknown"
            }
        
        # Convert to JSON string with sorted keys for consistency
        # This ensures that the same data always produces the same hash
        data_string = json.dumps(data, sort_keys=True, separators=(',', ':'))
        
        # Generate SHA-256 hash
        hash_object = hashlib.sha256(data_string.encode('utf-8'))
        hash_hex = hash_object.hexdigest()
        
        return hash_hex
    
    except Exception as e:
        print(f"Error generating hash: {e}")
        return ""


def verify_prediction_hash(prediction, original_hash: str) -> bool:
    """
    Verify that a prediction's hash matches the original hash
    
    This is used to verify:
    - Data integrity (no tampering)
    - Blockchain verification
    - Immutability proof
    
    Args:
        prediction: Database Prediction object
        original_hash (str): Hash to verify against (from blockchain)
    
    Returns:
        bool: True if hash matches (data is intact), False otherwise
    
    Example:
        >>> is_valid = verify_prediction_hash(prediction_obj, blockchain_hash)
        >>> if is_valid:
        ...     print("Data verified on blockchain")
        ... else:
        ...     print("Data tampering detected!")
    """
    
    try:
        current_hash = generate_prediction_hash(prediction)
        matches = current_hash == original_hash
        
        return matches
    
    except Exception as e:
        print(f"Error verifying hash: {e}")
        return False


def hash_string(text: str) -> str:
    """
    Simple SHA-256 hash for arbitrary strings
    
    Args:
        text (str): Text to hash
    
    Returns:
        str: SHA-256 hash in hexadecimal format
    """
    
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def hash_dict(data: dict) -> str:
    """
    Hash a dictionary object
    
    Args:
        data (dict): Dictionary to hash
    
    Returns:
        str: SHA-256 hash in hexadecimal format
    """
    
    try:
        data_string = json.dumps(data, sort_keys=True, separators=(',', ':'))
        return hashlib.sha256(data_string.encode('utf-8')).hexdigest()
    except Exception as e:
        print(f"Error hashing dict: {e}")
        return ""


def generate_block_hash(ticker: str, signal: str, confidence: float, previous_hash: str = "0") -> str:
    """
    Generate hash for a blockchain block
    
    Args:
        ticker (str): Stock ticker
        signal (str): BUY/SELL/NEUTRAL
        confidence (float): Confidence percentage
        previous_hash (str): Hash of previous block
    
    Returns:
        str: Block hash
    """
    
    try:
        block_data = {
            "ticker": ticker,
            "signal": signal,
            "confidence": confidence,
            "previous_hash": previous_hash,
            "timestamp": json.dumps(str(json.JSONDecoder().decode("0") if False else __import__('datetime').datetime.now().isoformat()), sort_keys=True)
        }
        
        data_string = json.dumps(block_data, sort_keys=True, separators=(',', ':'))
        return hashlib.sha256(data_string.encode('utf-8')).hexdigest()
    
    except Exception as e:
        print(f"Error generating block hash: {e}")
        return ""


# ============================================================================
# TEST SECTION
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("TESTING HASH MANAGER")
    print("="*60)
    
    # Test 1: String hashing
    print("\n[TEST 1] Testing string hashing...")
    test_string = "blockchain_ai_predictor"
    hash_result = hash_string(test_string)
    print(f"  Input: {test_string}")
    print(f"  Hash: {hash_result}")
    print(f"  Hash length: {len(hash_result)} (should be 64 for SHA-256)")
    assert len(hash_result) == 64, "SHA-256 hash should be 64 characters"
    assert hash_string(test_string) == hash_result, "Same input should produce same hash"
    print(f"  ✓ String hashing test passed")
    
    # Test 2: Dictionary hashing
    print("\n[TEST 2] Testing dictionary hashing...")
    test_dict = {
        "ticker": "AAPL",
        "signal": "BUY",
        "confidence": 85.5
    }
    hash1 = hash_dict(test_dict)
    hash2 = hash_dict(test_dict)
    print(f"  Input: {test_dict}")
    print(f"  Hash 1: {hash1[:32]}...")
    print(f"  Hash 2: {hash2[:32]}...")
    assert hash1 == hash2, "Same dict should produce same hash"
    assert len(hash1) == 64, "SHA-256 hash should be 64 characters"
    print(f"  ✓ Dictionary hashing test passed")
    
    # Test 3: Hash consistency
    print("\n[TEST 3] Testing hash consistency...")
    test_data = "test_data_for_blockchain"
    hashes = [hash_string(test_data) for _ in range(5)]
    unique_hashes = set(hashes)
    print(f"  Generated 5 hashes for same input")
    print(f"  Unique hashes: {len(unique_hashes)} (should be 1)")
    assert len(unique_hashes) == 1, "Same input must always produce same hash"
    print(f"  ✓ Hash consistency test passed")
    
    # Test 4: Prediction hash with mock data
    print("\n[TEST 4] Testing prediction hash generation...")
    try:
        # Create mock prediction object
        class MockPrediction:
            ticker = "AAPL"
            signal = "BUY"
            confidence = 75.5
            finnhub_signal = "BUY"
            polygon_signal = "SELL"
            technicals_signal = "BUY"
            news_signal = "NEUTRAL"
            finnhub_confidence = 80.0
            polygon_confidence = 70.0
            technicals_confidence = 75.0
            news_confidence = 50.0
            current_price = 150.25
            sentiment_score = 0.25
            created_at = __import__('datetime').datetime.now()
        
        pred = MockPrediction()
        pred_hash = generate_prediction_hash(pred)
        
        print(f"  Prediction: {pred.ticker} - {pred.signal}")
        print(f"  Hash: {pred_hash}")
        print(f"  Hash length: {len(pred_hash)}")
        
        assert len(pred_hash) == 64, "SHA-256 hash should be 64 characters"
        assert pred_hash == generate_prediction_hash(pred), "Same prediction should produce same hash"
        print(f"  ✓ Prediction hash test passed")
    
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    # Test 5: Hash verification
    print("\n[TEST 5] Testing hash verification...")
    try:
        class MockPrediction2:
            ticker = "TSLA"
            signal = "SELL"
            confidence = 65.0
            finnhub_signal = "NEUTRAL"
            polygon_signal = "SELL"
            technicals_signal = "SELL"
            news_signal = "SELL"
            finnhub_confidence = 50.0
            polygon_confidence = 70.0
            technicals_confidence = 65.0
            news_confidence = 80.0
            current_price = 245.50
            sentiment_score = -0.45
            created_at = __import__('datetime').datetime.now()
        
        pred2 = MockPrediction2()
        original_hash = generate_prediction_hash(pred2)
        
        # Verify with same data
        is_valid = verify_prediction_hash(pred2, original_hash)
        print(f"  Generated hash: {original_hash[:32]}...")
        print(f"  Verification result: {is_valid}")
        assert is_valid, "Valid hash should verify successfully"
        
        # Verify with wrong hash
        wrong_hash = "a" * 64
        is_invalid = verify_prediction_hash(pred2, wrong_hash)
        print(f"  Invalid hash verification: {is_invalid}")
        assert not is_invalid, "Invalid hash should fail verification"
        
        print(f"  ✓ Hash verification test passed")
    
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    # Test 6: Block hashing
    print("\n[TEST 6] Testing block hash generation...")
    block_hash = generate_block_hash("GOOGL", "BUY", 88.5, "0")
    print(f"  Block: GOOGL - BUY (88.5%)")
    print(f"  Block hash: {block_hash[:32]}...")
    print(f"  Hash length: {len(block_hash)}")
    assert len(block_hash) == 64, "Block hash should be 64 characters"
    print(f"  ✓ Block hashing test passed")
    
    print("\n" + "="*60)
    print("HASH MANAGER TESTS COMPLETE")
    print("="*60 + "\n")
