import sys
sys.stdout.reconfigure(encoding='utf-8')

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Import database initialization
from database.connection import init_db

# Create FastAPI app
app = FastAPI(
    title="Blockchain-AI Stock Predictor",
    description="ML-powered stock prediction system with blockchain verification",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",      # Vite dev server
        "http://localhost:3000",      # Alternative frontend
        "http://localhost:8000"       # Backend self
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database tables
print("Initializing database...")
init_db()

# Import and include routers (Phase 2.4-2.7)
print("Loading API routes...")
try:
    from api.routes.predictions import router as predictions_router
    from api.routes.stocks import router as stocks_router
    from api.routes.blockchain import router as blockchain_router
    from api.routes.chatbot import router as chat_router
    
    # Include routers with /api prefix
    app.include_router(predictions_router, prefix="/api")
    app.include_router(stocks_router, prefix="/api")
    app.include_router(blockchain_router, prefix="/api")
    app.include_router(chat_router, prefix="/api")
    
    print("[OK] All API routes loaded successfully")
except Exception as e:
    print(f"[WARNING] Could not load all routes: {e}")
    print("   Some endpoints may not be available")

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "ok",
        "message": "Server is running",
        "version": "1.0.0",
        "database": "connected"
    }

@app.get("/")
def root():
    """Root endpoint - provides API information"""
    return {
        "name": "Blockchain-AI Predictor API",
        "version": "1.0.0",
        "description": "ML-powered stock prediction system with blockchain verification",
        "docs": "http://localhost:8000/docs",
        "status": "running",
        "endpoints": {
            "predictions": "/api/predictions",
            "stocks": "/api/stocks",
            "blockchain": "/api/blockchain",
            "chatbot": "/api/chat"
        }
    }

@app.get("/api/info")
def api_info():
    """Get API information and available endpoints"""
    return {
        "api": "Blockchain-AI Predictor",
        "version": "1.0.0",
        "routes": {
            "predictions": {
                "description": "Stock prediction operations",
                "endpoints": [
                    "POST /api/predictions/ - Create new prediction",
                    "GET /api/predictions/{prediction_id} - Get prediction by ID",
                    "GET /api/predictions/ticker/{ticker} - Get ticker history",
                    "GET /api/predictions/ - Get all predictions"
                ]
            },
            "stocks": {
                "description": "Stock data and information",
                "endpoints": [
                    "GET /api/stocks/{ticker} - Get stock price",
                    "GET /api/stocks/{ticker}/history - Get price history",
                    "GET /api/stocks/{ticker}/stats - Get stock statistics",
                    "POST /api/stocks/{ticker}/watch - Add to watchlist"
                ]
            },
            "blockchain": {
                "description": "Blockchain verification and ledger",
                "endpoints": [
                    "GET /api/blockchain/status - Check blockchain status",
                    "POST /api/blockchain/submit - Submit prediction to chain",
                    "GET /api/blockchain/predictions/{id} - Get prediction from chain",
                    "GET /api/blockchain/predictions/ticker/{ticker} - Get prediction by ticker",
                    "GET /api/blockchain/predictions - Get all on-chain predictions",
                    "GET /api/blockchain/transaction/{hash} - Check TX status",
                    "POST /api/blockchain/watch/{hash} - Watch TX confirmation",
                    "GET /api/blockchain/ledger - Get complete ledger"
                ]
            },
            "chatbot": {
                "description": "AI-powered trading analysis",
                "endpoints": [
                    "POST /api/chat/ - Send chat message",
                    "POST /api/chat/market-analysis - Get market analysis",
                    "GET /api/chat/system-prompt - Get system prompt",
                    "POST /api/chat/prediction-query - Query predictions",
                    "POST /api/chat/news-summary - Get news summary"
                ]
            }
        },
        "docs": {
            "swagger": "http://localhost:8000/docs",
            "redoc": "http://localhost:8000/redoc"
        }
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True  
    )
