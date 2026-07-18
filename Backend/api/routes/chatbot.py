"""
Chatbot API Routes
Handles conversational AI endpoints for trading insights
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from pydantic import BaseModel
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from chatbot.groq_client import send_message, get_system_prompt

# Create router
router = APIRouter(prefix="/chat", tags=["chatbot"])


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class Message(BaseModel):
    """Single chat message"""
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    """Chat request model"""
    message: str
    ticker: Optional[str] = None  # Optional stock ticker for context
    history: Optional[List[Message]] = None  # Previous messages for context


class ChatResponse(BaseModel):
    """Chat response model"""
    success: bool
    response: str
    ticker: Optional[str] = None
    sources: Optional[List[str]] = None


# ============================================================================
# ROUTES
# ============================================================================

@router.post("/", response_model=dict)
async def send_chat_message(request: ChatRequest):
    """
    Send a message to the trading chatbot
    
    **Endpoint**: POST /chat/
    
    **Request Body**:
    ```json
    {
        "message": "What's the outlook for AAPL?",
        "ticker": "AAPL",
        "history": [
            {"role": "user", "content": "Previous question"},
            {"role": "assistant", "content": "Previous answer"}
        ]
    }
    ```
    
    **Parameters**:
    - message (str, required): User question or message
    - ticker (str, optional): Stock ticker for context
    - history (list, optional): Previous conversation messages
    
    **Returns**:
    - AI response with trading insights
    - Source information if available
    - Related predictions
    
    **Example Response**:
    ```json
    {
        "success": true,
        "response": "Based on recent predictions and market data, AAPL shows strong buying signals...",
        "ticker": "AAPL",
        "sources": [
            "Latest predictions: BUY (85% confidence)",
            "Technical analysis: Bullish trend",
            "News sentiment: Positive"
        ]
    }
    ```
    
    **Errors**:
    - 400: Invalid request (missing message)
    - 500: AI service error
    """
    
    try:
        # Validate request
        if not request.message or len(request.message.strip()) == 0:
            raise HTTPException(status_code=400, detail="Message cannot be empty")
        
        if len(request.message) > 2000:
            raise HTTPException(status_code=400, detail="Message too long (max 2000 chars)")
        
        message = request.message.strip()
        
        # Build context
        context = ""
        if request.ticker:
            context = f"\n\n[Context: Stock ticker - {request.ticker.upper()}]"
        
        # Build conversation history for context
        history = []
        if request.history:
            for msg in request.history[-5:]:  # Limit to last 5 messages for context
                history.append({
                    "role": msg.role,
                    "content": msg.content
                })
        
        # Add current message
        history.append({
            "role": "user",
            "content": message + context
        })
        
        # Get response from Groq
        response = await send_message(message, request.ticker, history)
        
        if not response.get("success"):
            raise HTTPException(
                status_code=500,
                detail=response.get("error", "Failed to get AI response")
            )
        
        return {
            "success": True,
            "response": response.get("message", ""),
            "ticker": request.ticker,
            "sources": response.get("sources", [])
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat: {str(e)}")


@router.post("/market-analysis", response_model=dict)
async def market_analysis(
    ticker: str = Query(..., description="Stock ticker"),
    analysis_type: str = Query("general", description="Type: general, technical, sentiment, forecast")
):
    """
    Get AI-powered market analysis for a stock
    
    **Endpoint**: POST /chat/market-analysis
    
    **Query Parameters**:
    - ticker (str, required): Stock symbol
    - analysis_type (str): Type of analysis
      - general: Overall market view
      - technical: Technical indicators
      - sentiment: News sentiment
      - forecast: Price forecast
    
    **Returns**:
    - Detailed AI analysis
    - Confidence level
    - Recommendations
    
    **Example Response**:
    ```json
    {
        "success": true,
        "ticker": "AAPL",
        "analysis_type": "technical",
        "analysis": "AAPL shows strong technical strength with...",
        "confidence": 85,
        "recommendation": "BUY",
        "key_points": [
            "RSI above 60 indicates bullish momentum",
            "Price above 50-day MA suggests uptrend",
            "Volume increasing on up days"
        ]
    }
    ```
    
    **Errors**:
    - 400: Invalid ticker or analysis type
    - 500: Analysis failed
    """
    
    try:
        if not ticker or len(ticker) == 0:
            raise HTTPException(status_code=400, detail="Ticker required")
        
        ticker = ticker.upper().strip()
        
        valid_types = ["general", "technical", "sentiment", "forecast"]
        if analysis_type not in valid_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid analysis type. Valid options: {', '.join(valid_types)}"
            )
        
        # Create analysis prompt
        prompts = {
            "general": f"Provide a general market analysis for {ticker} considering all available data.",
            "technical": f"Analyze the technical indicators and chart patterns for {ticker}.",
            "sentiment": f"Analyze the news sentiment and market sentiment for {ticker}.",
            "forecast": f"Provide a price forecast and future outlook for {ticker}."
        }
        
        prompt = prompts[analysis_type]
        
        response = await send_message(prompt, ticker, [])
        
        if not response.get("success"):
            raise HTTPException(status_code=500, detail=response.get("error"))
        
        return {
            "success": True,
            "ticker": ticker,
            "analysis_type": analysis_type,
            "analysis": response.get("message", ""),
            "sources": response.get("sources", [])
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing market: {str(e)}")


@router.get("/system-prompt", response_model=dict)
async def get_chatbot_system_prompt():
    """
    Get the system prompt used by the chatbot
    
    **Endpoint**: GET /chat/system-prompt
    
    **Returns**:
    - System prompt text
    - Instructions for the AI
    
    **Example Response**:
    ```json
    {
        "success": true,
        "prompt": "You are an expert trading analysis AI..."
    }
    ```
    """
    
    try:
        prompt = get_system_prompt()
        
        return {
            "success": True,
            "prompt": prompt
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving prompt: {str(e)}")


@router.post("/prediction-query", response_model=dict)
async def query_prediction(
    ticker: str = Query(..., description="Stock ticker"),
    query_type: str = Query("latest", description="Type: latest, all, comparison")
):
    """
    Query the chatbot about predictions for a stock
    
    **Endpoint**: POST /chat/prediction-query
    
    **Query Parameters**:
    - ticker (str, required): Stock symbol
    - query_type (str): Type of query
      - latest: Get latest prediction
      - all: Get all predictions
      - comparison: Compare multiple predictions
    
    **Returns**:
    - AI interpretation of predictions
    - Confidence analysis
    - Trading insights
    
    **Example Response**:
    ```json
    {
        "success": true,
        "ticker": "AAPL",
        "query_type": "latest",
        "interpretation": "The latest ensemble prediction for AAPL is BUY with 85% confidence...",
        "details": {
            "signal": "BUY",
            "confidence": 85,
            "model_breakdown": {
                "finnhub": "BUY",
                "polygon": "SELL",
                "technicals": "BUY",
                "news": "NEUTRAL"
            }
        }
    }
    ```
    
    **Errors**:
    - 400: Invalid ticker or query type
    - 404: No predictions found
    """
    
    try:
        if not ticker or len(ticker) == 0:
            raise HTTPException(status_code=400, detail="Ticker required")
        
        ticker = ticker.upper().strip()
        
        valid_types = ["latest", "all", "comparison"]
        if query_type not in valid_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid query type. Valid options: {', '.join(valid_types)}"
            )
        
        # Get prediction data
        from database.models import Prediction
        from database.connection import SessionLocal
        
        db = SessionLocal()
        
        if query_type == "latest":
            pred = db.query(Prediction).filter(
                Prediction.ticker == ticker
            ).order_by(Prediction.created_at.desc()).first()
            
            if not pred:
                db.close()
                raise HTTPException(status_code=404, detail=f"No predictions for {ticker}")
            
            prompt = f"Interpret this prediction for {ticker}: Signal={pred.signal}, Confidence={pred.confidence}%. What does this mean for traders?"
            
            response = await send_message(prompt, ticker, [])
            
            db.close()
            
            if not response.get("success"):
                raise HTTPException(status_code=500, detail=response.get("error"))
            
            return {
                "success": True,
                "ticker": ticker,
                "query_type": query_type,
                "interpretation": response.get("message", ""),
                "prediction": {
                    "signal": pred.signal,
                    "confidence": pred.confidence,
                    "timestamp": pred.created_at.isoformat() if hasattr(pred.created_at, 'isoformat') else str(pred.created_at)
                }
            }
        
        elif query_type == "all":
            preds = db.query(Prediction).filter(
                Prediction.ticker == ticker
            ).order_by(Prediction.created_at.desc()).limit(10).all()
            
            if not preds:
                db.close()
                raise HTTPException(status_code=404, detail=f"No predictions for {ticker}")
            
            pred_summary = f"Got {len(preds)} predictions for {ticker} showing: "
            signals = [f"{p.signal}({p.confidence}%)" for p in preds[:5]]
            pred_summary += ", ".join(signals)
            
            prompt = f"Analyze this prediction trend for {ticker}: {pred_summary}. What pattern do you see?"
            
            response = await send_message(prompt, ticker, [])
            
            db.close()
            
            if not response.get("success"):
                raise HTTPException(status_code=500, detail=response.get("error"))
            
            return {
                "success": True,
                "ticker": ticker,
                "query_type": query_type,
                "interpretation": response.get("message", ""),
                "prediction_count": len(preds)
            }
        
        else:  # comparison
            preds = db.query(Prediction).filter(
                Prediction.ticker == ticker
            ).order_by(Prediction.created_at.desc()).limit(3).all()
            
            if not preds:
                db.close()
                raise HTTPException(status_code=404, detail=f"No predictions for {ticker}")
            
            prompt = f"Compare these 3 recent predictions for {ticker}: "
            for i, p in enumerate(preds, 1):
                prompt += f"Pred{i}: {p.signal}({p.confidence}%) "
            prompt += "Are they consistent? What's the trend?"
            
            response = await send_message(prompt, ticker, [])
            
            db.close()
            
            if not response.get("success"):
                raise HTTPException(status_code=500, detail=response.get("error"))
            
            return {
                "success": True,
                "ticker": ticker,
                "query_type": query_type,
                "interpretation": response.get("message", ""),
                "predictions_compared": len(preds)
            }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error querying prediction: {str(e)}")


@router.post("/news-summary", response_model=dict)
async def get_news_summary(ticker: str = Query(..., description="Stock ticker")):
    """
    Get AI summary of recent news for a stock
    
    **Endpoint**: POST /chat/news-summary
    
    **Query Parameters**:
    - ticker (str, required): Stock symbol
    
    **Returns**:
    - Summary of recent news
    - Sentiment analysis
    - Impact assessment
    
    **Example Response**:
    ```json
    {
        "success": true,
        "ticker": "AAPL",
        "summary": "Recent news is predominantly positive, focusing on...",
        "sentiment": "POSITIVE",
        "confidence": 75
    }
    ```
    
    **Errors**:
    - 400: Invalid ticker
    - 404: No news found
    - 500: Analysis error
    """
    
    try:
        if not ticker or len(ticker) == 0:
            raise HTTPException(status_code=400, detail="Ticker required")
        
        ticker = ticker.upper().strip()
        
        prompt = f"Summarize recent news about {ticker}. What's the overall sentiment and potential market impact?"
        
        response = await send_message(prompt, ticker, [])
        
        if not response.get("success"):
            raise HTTPException(status_code=500, detail=response.get("error"))
        
        return {
            "success": True,
            "ticker": ticker,
            "summary": response.get("message", ""),
            "sources": response.get("sources", [])
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error summarizing news: {str(e)}")


# ============================================================================
# TEST SECTION
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("CHATBOT ROUTES TEST")
    print("="*60)
    
    print("\n[INFO] This router is meant to be included in FastAPI app:")
    print("""
    from api.routes.chatbot import router as chat_router
    app.include_router(chat_router)
    """)
    
    print("\nAvailable endpoints:")
    print("  POST   /chat/                       - Send chat message")
    print("  POST   /chat/market-analysis        - Get market analysis")
    print("  GET    /chat/system-prompt          - Get system prompt")
    print("  POST   /chat/prediction-query       - Query predictions")
    print("  POST   /chat/news-summary           - Get news summary")
    
    print("\nTo test:")
    print("  1. Start FastAPI server: python main.py")
    print("  2. Visit http://localhost:8000/docs")
    print("  3. Try POST /chat/?message=What is the outlook for AAPL?")
    print("  4. Try POST /chat/market-analysis?ticker=AAPL&analysis_type=technical")
    
    print("\n" + "="*60 + "\n")
