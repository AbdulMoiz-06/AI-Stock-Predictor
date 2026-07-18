#!/usr/bin/env python3
"""
Quick import validation test - no encoding issues
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("\n=== QUICK IMPORT TEST ===\n")

tests = [
    ("FastAPI", lambda: __import__('fastapi')),
    ("Database Models", lambda: __import__('database.models', fromlist=['Prediction'])),
    ("Config", lambda: __import__('config', fromlist=['FINNHUB_API_KEY'])),
    ("AI Ensemble", lambda: __import__('ai_models.ensemble_model', fromlist=['predict'])),
    ("Yahoo Finance", lambda: __import__('data.fetchers.yahoo_finance', fromlist=['get_current_price'])),
    ("Hash Manager", lambda: __import__('blockchain.hash_manager', fromlist=['generate_prediction_hash'])),
    ("Web3 Connector", lambda: __import__('blockchain.web3_connector', fromlist=['Web3Connector'])),
    ("Prediction Service", lambda: __import__('services.prediction_service', fromlist=['create_prediction'])),
    ("Blockchain Service", lambda: __import__('services.blockchain_service', fromlist=['submit_prediction_to_blockchain'])),
    ("Groq Client", lambda: __import__('chatbot.groq_client', fromlist=['get_groq_client'])),
    ("Chatbot Engine", lambda: __import__('chatbot.engine', fromlist=['get_chatbot_engine'])),
    ("Predictions Routes", lambda: __import__('api.routes.predictions', fromlist=['router'])),
    ("Stocks Routes", lambda: __import__('api.routes.stocks', fromlist=['router'])),
    ("Blockchain Routes", lambda: __import__('api.routes.blockchain', fromlist=['router'])),
    ("Chatbot Routes", lambda: __import__('api.routes.chatbot', fromlist=['router'])),
]

passed = 0
failed = 0

for name, test_func in tests:
    try:
        test_func()
        print(f"[PASS] {name}")
        passed += 1
    except Exception as e:
        print(f"[FAIL] {name}: {str(e)[:60]}")
        failed += 1

print(f"\n=== RESULTS ===")
print(f"Passed: {passed}/{len(tests)}")
print(f"Failed: {failed}/{len(tests)}\n")

if failed == 0:
    print("All imports working! Ready to start server.\n")
    print("To run server: python main.py")
else:
    print(f"Fix {failed} import errors before running server.\n")
