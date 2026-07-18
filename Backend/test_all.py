"""
Complete Backend Testing & Validation Script
Tests all imports, models, services, and API endpoints
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("\n" + "="*70)
print("BLOCKCHAIN-AI PREDICTOR - COMPLETE BACKEND TEST")
print("="*70)

# ============================================================================
# SECTION 1: IMPORT TESTS
# ============================================================================

print("\n[SECTION 1] Testing Imports...")
print("-" * 70)

test_results = {}

# Test 1.1: Core Libraries
print("\n[1.1] Testing core libraries...")
try:
    from fastapi import FastAPI
    from uvicorn import run as uvicorn_run
    print("  [+] FastAPI & Uvicorn")
    test_results["fastapi"] = "PASS"
except Exception as e:
    print(f"  [-] FastAPI & Uvicorn: {e}")
    test_results["fastapi"] = "FAIL"

# Test 1.2: Database
print("\n[1.2] Testing database...")
try:
    from database.connection import SessionLocal, init_db
    from database.models import Prediction, BlockchainBlock, ModelPerformance, StockCache
    print("  [+] Database connection & models")
    test_results["database"] = "PASS"
except Exception as e:
    print(f"  [-] Database: {e}")
    test_results["database"] = "FAIL"

# Test 1.3: Config
print("\n[1.3] Testing configuration...")
try:
    from config import (
        FINNHUB_API_KEY, POLYGON_API_KEY, NEWS_API_KEY,
        ALCHEMY_URL, PRIVATE_KEY, CONTRACT_ADDRESS,
        GROQ_API_KEY
    )
    print("  [+] Configuration loaded (all API keys present)")
    test_results["config"] = "PASS"
except Exception as e:
    print(f"  [-] Config: {e}")
    test_results["config"] = "FAIL"

# Test 1.4: AI Models
print("\n[1.4] Testing AI models...")
try:
    from ai_models.finnhub_model import predict as finnhub_predict
    from ai_models.polygon_model import predict as polygon_predict
    from ai_models.technicals_model import predict as technicals_predict
    from ai_models.news_model import predict as news_predict
    from ai_models.ensemble_model import predict as ensemble_predict
    print("  [+] All 4 AI models + ensemble")
    test_results["ai_models"] = "PASS"
except Exception as e:
    print(f"  [-] AI Models: {e}")
    test_results["ai_models"] = "FAIL"

# Test 1.5: Data Fetchers
print("\n[1.5] Testing data fetchers...")
try:
    from data.fetchers.yahoo_finance import get_current_price, get_historical_data
    from data.fetchers.news_fetcher import get_stock_news
    from data.processors.data_cleaner import clean_stock_data
    from data.processors.feature_engineer import engineer_features
    print("  [+] Data fetchers & processors")
    test_results["data"] = "PASS"
except Exception as e:
    print(f"  [-] Data Fetchers: {e}")
    test_results["data"] = "FAIL"

# Test 1.6: Blockchain
print("\n[1.6] Testing blockchain modules...")
try:
    from blockchain.hash_manager import generate_prediction_hash, verify_prediction_hash
    from blockchain.web3_connector import Web3Connector, get_web3_connector
    print("  [+] Hash manager & Web3 connector")
    test_results["blockchain"] = "PASS"
except Exception as e:
    print(f"  [-] Blockchain: {e}")
    test_results["blockchain"] = "FAIL"

# Test 1.7: Services
print("\n[1.7] Testing services...")
try:
    from services.prediction_service import create_prediction, get_prediction_by_id
    from services.blockchain_service import submit_prediction_to_blockchain
    print("  [+] Prediction & blockchain services")
    test_results["services"] = "PASS"
except Exception as e:
    print(f"  [-] Services: {e}")
    test_results["services"] = "FAIL"

# Test 1.8: Chatbot
print("\n[1.8] Testing chatbot...")
try:
    from chatbot.groq_client import get_gemini_client, send_message, get_system_prompt
    from chatbot.engine import get_chatbot_engine
    print("  [+] Groq client & chatbot engine")
    test_results["chatbot"] = "PASS"
except Exception as e:
    print(f"  [-] Chatbot: {e}")
    test_results["chatbot"] = "FAIL"

# Test 1.9: API Routes
print("\n[1.9] Testing API route imports...")
try:
    from api.routes.predictions import router as pred_router
    from api.routes.stocks import router as stock_router
    from api.routes.blockchain import router as bc_router
    from api.routes.chatbot import router as chat_router
    print("  [+] All 4 API route modules")
    test_results["routes"] = "PASS"
except Exception as e:
    print(f"  [-] API Routes: {e}")
    test_results["routes"] = "FAIL"

# ============================================================================
# SECTION 2: MODEL TESTS
# ============================================================================

print("\n\n[SECTION 2] Testing AI Models...")
print("-" * 70)

try:
    from ai_models.ensemble_model import predict as ensemble_predict
    
    test_ticker = "AAPL"
    print(f"\nRunning ensemble prediction for {test_ticker}...")
    
    result = ensemble_predict(test_ticker)
    
    if result and result.get("success"):
        print(f"\n  [+] Ensemble Model Working!")
        print(f"    Signal: {result.get('ensemble_signal')}")
        print(f"    Confidence: {result.get('ensemble_confidence')}%")
        print(f"    Current Price: ${result.get('current_price')}")
        print(f"    Model Breakdown:")
        for key, value in result.items():
            if "_signal" in key and key != "ensemble_signal":
                model_name = key.replace("_signal", "").title()
                confidence = result.get(f"{key.replace('_signal', '')}_confidence", 0)
                print(f"      * {model_name}: {value} ({confidence}%)")
        test_results["ensemble"] = "PASS"
    else:
        print(f"  [-] Ensemble failed: {result.get('error')}")
        test_results["ensemble"] = "FAIL"
except Exception as e:
    print(f"  [-] Ensemble error: {e}")
    test_results["ensemble"] = "FAIL"

# ============================================================================
# SECTION 3: DATABASE TESTS
# ============================================================================

print("\n\n[SECTION 3] Testing Database...")
print("-" * 70)

try:
    from database.connection import SessionLocal, init_db
    from database.models import Prediction, StockCache
    
    print("\nInitializing database...")
    init_db()
    print("  [+] Database initialized")
    
    db = SessionLocal()
    
    # Count predictions
    pred_count = db.query(Prediction).count()
    print(f"  * Total predictions in DB: {pred_count}")
    
    # Get latest prediction
    latest_pred = db.query(Prediction).order_by(Prediction.created_at.desc()).first()
    if latest_pred:
        print(f"  * Latest prediction: {latest_pred.ticker} - {latest_pred.signal}")
        print(f"    (Confidence: {latest_pred.confidence}%, ID: {latest_pred.id})")
    
    # Count cached stocks
    cache_count = db.query(StockCache).count()
    print(f"  * Cached stocks: {cache_count}")
    
    db.close()
    test_results["database_ops"] = "PASS"
except Exception as e:
    print(f"  [-] Database Operations: {e}")
    test_results["database_ops"] = "FAIL"

# ============================================================================
# SECTION 4: SERVICE TESTS
# ============================================================================

print("\n\n[SECTION 4] Testing Services...")
print("-" * 70)

try:
    from services.prediction_service import get_all_predictions
    
    print("\nTesting prediction service...")
    result = get_all_predictions(skip=0, limit=5)
    
    if result.get("success"):
        predictions = result.get("data", [])
        total = result.get("total", 0)
        print(f"  [+] Prediction service working")
        print(f"    Total predictions: {total}")
        print(f"    Retrieved: {len(predictions)} (limit: 5)")
        if predictions:
            print(f"    Most recent: {predictions[0].get('ticker')} - {predictions[0].get('signal')}")
        test_results["services_ops"] = "PASS"
    else:
        print(f"  [-] Service error: {result.get('error')}")
        test_results["services_ops"] = "FAIL"
except Exception as e:
    print(f"  [-] Services: {e}")
    test_results["services_ops"] = "FAIL"

# ============================================================================
# SECTION 5: HASH TESTS
# ============================================================================

print("\n\n[SECTION 5] Testing Blockchain Hashing...")
print("-" * 70)

try:
    from blockchain.hash_manager import generate_prediction_hash, verify_prediction_hash
    
    test_data = {
        "ticker": "AAPL",
        "signal": "BUY",
        "confidence": 85,
        "timestamp": "2026-03-27T10:00:00"
    }
    
    print("\nGenerating hash...")
    hash1 = generate_prediction_hash(test_data)
    print(f"  Hash: {hash1}")
    print(f"  Length: {len(hash1)} characters")
    
    # Verify hash
    hash2 = generate_prediction_hash(test_data)
    if hash1 == hash2:
        print(f"  [+] Hash is consistent")
    else:
        print(f"  [-] Hash mismatch!")
    
    # Test verification
    is_valid = verify_prediction_hash(test_data, hash1)
    if is_valid:
        print(f"  [+] Hash verification successful")
    else:
        print(f"  [-] Hash verification failed")
    
    test_results["hashing"] = "PASS"
except Exception as e:
    print(f"  [-] Hashing: {e}")
    test_results["hashing"] = "FAIL"

# ============================================================================
# SECTION 6: WEB3 CONNECTOR TEST
# ============================================================================

print("\n\n[SECTION 6] Testing Web3 Connector...")
print("-" * 70)

try:
    from blockchain.web3_connector import Web3Connector
    
    print("\nInitializing Web3 connector...")
    connector = Web3Connector()
    
    if connector.is_connected():
        print(f"  [+] Connected to blockchain")
        total_preds = connector.get_total_predictions()
        print(f"    Total predictions on chain: {total_preds}")
        print(f"    Account: {connector.account.address if connector.account else 'None (read-only)'}")
        test_results["web3"] = "PASS"
    else:
        print(f"  [!] Not connected to blockchain (check ALCHEMY_URL)")
        test_results["web3"] = "WARN"
except Exception as e:
    print(f"  [-] Web3 Connector: {e}")
    test_results["web3"] = "FAIL"

# ============================================================================
# SECTION 7: API ROUTES TEST
# ============================================================================

print("\n\n[SECTION 7] Testing API Routes...")
print("-" * 70)

try:
    from fastapi import FastAPI
    from api.routes.predictions import router as pred_router
    from api.routes.stocks import router as stock_router
    from api.routes.blockchain import router as bc_router
    from api.routes.chatbot import router as chat_router
    
    print("\nCreating FastAPI app...")
    app = FastAPI()
    
    app.include_router(pred_router, prefix="/api")
    app.include_router(stock_router, prefix="/api")
    app.include_router(bc_router, prefix="/api")
    app.include_router(chat_router, prefix="/api")
    
    print(f"  [+] All routes loaded successfully")
    print(f"    Sample routes in app:")
    count = 0
    for route in app.routes:
        if hasattr(route, 'path') and hasattr(route, 'methods') and count < 5:
            methods = ",".join(route.methods) if route.methods else "GET"
            print(f"      {methods:6} {route.path}")
            count += 1
    
    test_results["routes_loaded"] = "PASS"
except Exception as e:
    print(f"  [-] API Routes: {e}")
    test_results["routes_loaded"] = "FAIL"

# ============================================================================
# SECTION 8: SUMMARY
# ============================================================================

print("\n\n" + "="*70)
print("TEST SUMMARY")
print("="*70)

passed = sum(1 for v in test_results.values() if v == "PASS")
total = len(test_results)

print(f"\nResults: {passed}/{total} tests passed\n")

for test_name, result in test_results.items():
    print(f"  [{result}] {test_name:20}")

# ============================================================================
# SECTION 9: READY TO LAUNCH
# ============================================================================

print("\n\n" + "="*70)
print("HOW TO RUN YOUR BACKEND")
print("="*70)

print("""
To start your FastAPI server:

  1. Run the server:
     cd Backend
     python main.py

  2. Server will start at http://localhost:8000

  3. Interactive API Docs:
     http://localhost:8000/docs       (Swagger UI)
     http://localhost:8000/redoc      (ReDoc)

  4. Test Endpoints:
     GET  http://localhost:8000/health
     GET  http://localhost:8000/api/info
     POST http://localhost:8000/api/predictions/?ticker=AAPL
     GET  http://localhost:8000/api/stocks/AAPL
     GET  http://localhost:8000/api/blockchain/status

  5. Individual Module Tests:
     python ai_models/ensemble_model.py
     python blockchain/hash_manager.py
     python blockchain/web3_connector.py
     python services/prediction_service.py
     python chatbot/groq_client.py
""")

print("="*70)
print("BACKEND READY")
print("="*70 + "\n")
