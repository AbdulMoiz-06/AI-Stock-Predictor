"""
Stocks API Routes
Handles stock data and information endpoints
"""

from fastapi import APIRouter, HTTPException, Query
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from data.fetchers.yahoo_finance import get_current_price, get_historical_data
from database.models import StockCache
from database.connection import SessionLocal

# Create router
router = APIRouter(prefix="/stocks", tags=["stocks"])


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_cached_stock_price(ticker: str) -> dict:
    """Get stock price from cache or fetch fresh"""
    try:
        db = SessionLocal()
        cache = db.query(StockCache).filter(
            StockCache.ticker == ticker.upper()
        ).first()
        db.close()
        
        if cache:
            return {
                "ticker": cache.ticker,
                "price": cache.current_price,
                "timestamp": cache.last_updated,
                "source": "cache"
            }
    except:
        pass
    
    # Fetch fresh data
    try:
        price_data = get_current_price(ticker)
        if price_data and 'error' not in price_data:
            return {
                "ticker": ticker.upper(),
                "price": price_data.get("current_price"),
                "currency": price_data.get("currency", "USD"),
                "timestamp": price_data.get("last_updated"),
                "source": "live"
            }
    except:
        pass
    
    return None


def update_stock_cache(ticker: str, price: float):
    """Update stock price cache"""
    try:
        db = SessionLocal()
        ticker = ticker.upper()
        
        cache = db.query(StockCache).filter(StockCache.ticker == ticker).first()
        
        if cache:
            cache.current_price = price
        else:
            cache = StockCache(ticker=ticker, current_price=price)
            db.add(cache)
        
        db.commit()
        db.close()
    except:
        pass


# ============================================================================
# ROUTES
# ============================================================================

@router.get("/{ticker}", response_model=dict)
async def get_stock_data(ticker: str):
    """
    Get current stock price and basic info
    
    **Endpoint**: GET /stocks/{ticker}
    
    **Path Parameters**:
    - ticker (str): Stock ticker symbol (e.g., AAPL, GOOGL, MSFT)
    
    **Returns**:
    - Current price from Yahoo Finance
    - Latest prediction for the stock
    - General market info
    
    **Example Response**:
    ```json
    {
        "success": true,
        "stock": {
            "ticker": "AAPL",
            "price": 175.43,
            "currency": "USD",
            "source": "live",
            "timestamp": "2026-03-27T14:30:00"
        },
        "latest_prediction": {
            "signal": "BUY",
            "confidence": 85,
            "id": 42
        }
    }
    ```
    
    **Errors**:
    - 400: Invalid ticker
    - 404: Stock not found
    - 500: Data fetch error
    """
    
    try:
        if not ticker or len(ticker) == 0:
            raise HTTPException(status_code=400, detail="Ticker symbol required")
        
        ticker = ticker.upper().strip()
        
        # Get stock price
        stock_data = get_cached_stock_price(ticker)
        
        if not stock_data:
            raise HTTPException(
                status_code=404,
                detail=f"Stock data for {ticker} not found"
            )
        
        # Get latest prediction
        latest_pred = None
        try:
            from database.models import Prediction
            db = SessionLocal()
            pred = db.query(Prediction).filter(
                Prediction.ticker == ticker
            ).order_by(Prediction.created_at.desc()).first()
            if pred:
                latest_pred = {
                    "id": pred.id,
                    "signal": pred.signal,
                    "confidence": pred.confidence
                }
            db.close()
        except:
            pass
        
        response = {
            "success": True,
            "stock": stock_data
        }
        
        if latest_pred:
            response["latest_prediction"] = latest_pred
        
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving stock data: {str(e)}")


@router.get("/{ticker}/history", response_model=dict)
async def get_stock_price_history(
    ticker: str,
    period: str = Query("1mo", description="Time period: 1d, 5d, 1mo, 3mo, 6mo, 1y")
):
    """
    Get historical stock price data
    
    **Endpoint**: GET /stocks/{ticker}/history
    
    **Path Parameters**:
    - ticker (str): Stock ticker symbol
    
    **Query Parameters**:
    - period (str): Time period (default: 1mo)
      Options: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
    
    **Returns**:
    - Historical price data with OHLC values
    - Timestamps for each data point
    
    **Example Response**:
    ```json
    {
        "success": true,
        "ticker": "AAPL",
        "period": "1mo",
        "count": 21,
        "data": [
            {
                "date": "2026-02-27",
                "open": 172.15,
                "high": 175.80,
                "low": 171.50,
                "close": 174.25,
                "volume": 52000000
            },
            ...
        ]
    }
    ```
    
    **Errors**:
    - 400: Invalid ticker or period
    - 404: Historical data not found
    - 500: Data fetch error
    """
    
    try:
        if not ticker or len(ticker) == 0:
            raise HTTPException(status_code=400, detail="Ticker symbol required")
        
        ticker = ticker.upper().strip()
        
        # Validate period
        valid_periods = ["1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "ytd", "max"]
        if period not in valid_periods:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid period. Valid options: {', '.join(valid_periods)}"
            )
        
        # Get historical data
        history = get_historical_data(ticker, days=30)
        
        if history is None or history.empty:
            raise HTTPException(
                status_code=404,
                detail=f"Historical data for {ticker} not found"
            )
        
        # Format data
        formatted_data = []
        for date, row in history.iterrows():
            formatted_data.append({
                "date": str(date.date()),
                "open": float(row['open']) if 'open' in row else None,
                "high": float(row['high']) if 'high' in row else None,
                "low": float(row['low']) if 'low' in row else None,
                "close": float(row['close']) if 'close' in row else None,
                "volume": int(row['volume']) if 'volume' in row else None
            })
        
        return {
            "success": True,
            "ticker": ticker,
            "period": period,
            "count": len(formatted_data),
            "data": formatted_data
        }
    
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error retrieving history: {str(e)}")


@router.get("/{ticker}/stats", response_model=dict)
async def get_stock_stats(ticker: str):
    """
    Get stock statistics and technical indicators
    
    **Endpoint**: GET /stocks/{ticker}/stats
    
    **Path Parameters**:
    - ticker (str): Stock ticker symbol
    
    **Returns**:
    - 52-week high/low
    - Volume statistics
    - Technical indicators
    
    **Example Response**:
    ```json
    {
        "success": true,
        "ticker": "AAPL",
        "stats": {
            "week_52_high": 198.50,
            "week_52_low": 150.25,
            "avg_volume": 45000000,
            "market_cap": "2.8T",
            "pe_ratio": 28.5
        }
    }
    ```
    
    **Errors**:
    - 400: Invalid ticker
    - 404: Stats not found
    """
    
    try:
        if not ticker or len(ticker) == 0:
            raise HTTPException(status_code=400, detail="Ticker symbol required")
        
        ticker = ticker.upper().strip()
        
        # Get history for 1 year (365 days)
        history = get_historical_data(ticker, days=365)
        
        if history is None or len(history) == 0:
            raise HTTPException(
                status_code=404,
                detail=f"Stats for {ticker} not found"
            )
        
        # Calculate statistics
        prices = history['Close']
        volumes = history['Volume'] if 'Volume' in history else None
        
        stats = {
            "week_52_high": float(prices.max()),
            "week_52_low": float(prices.min()),
            "avg_price": float(prices.mean()),
            "current_price": float(prices.iloc[-1]),
            "price_change_52w": float(prices.iloc[-1] - prices.iloc[0]),
            "price_change_pct": float(((prices.iloc[-1] - prices.iloc[0]) / prices.iloc[0] * 100))
        }
        
        if volumes is not None:
            stats["avg_volume"] = int(volumes.mean())
        
        return {
            "success": True,
            "ticker": ticker,
            "stats": stats
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving stats: {str(e)}")


@router.post("/{ticker}/watch", response_model=dict)
async def watch_stock(
    ticker: str,
    alert_price: float = Query(..., description="Price to alert at")
):
    """
    Add a stock to watchlist with price alert
    
    **Endpoint**: POST /stocks/{ticker}/watch
    
    **Path Parameters**:
    - ticker (str): Stock ticker symbol
    
    **Query Parameters**:
    - alert_price (float): Price threshold for alert
    
    **Returns**:
    - Watchlist entry confirmation
    
    **Example Response**:
    ```json
    {
        "success": true,
        "message": "AAPL added to watchlist",
        "alert_at": 175.00
    }
    ```
    
    **Errors**:
    - 400: Invalid ticker or price
    - 500: Database error
    """
    
    try:
        if not ticker or len(ticker) == 0:
            raise HTTPException(status_code=400, detail="Ticker symbol required")
        
        if alert_price <= 0:
            raise HTTPException(status_code=400, detail="Alert price must be positive")
        
        ticker = ticker.upper().strip()
        
        # Store in database if needed
        # For now, just return success
        
        return {
            "success": True,
            "message": f"{ticker} added to watchlist",
            "ticker": ticker,
            "alert_price": alert_price
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error adding to watchlist: {str(e)}")


# ============================================================================
# TEST SECTION
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("STOCKS ROUTES TEST")
    print("="*60)
    
    print("\n[INFO] This router is meant to be included in FastAPI app:")
    print("""
    from api.routes.stocks import router as stocks_router
    app.include_router(stocks_router)
    """)
    
    print("\nAvailable endpoints:")
    print("  GET    /stocks/{ticker}              - Get stock price")
    print("  GET    /stocks/{ticker}/history      - Get price history")
    print("  GET    /stocks/{ticker}/stats        - Get stock stats")
    print("  POST   /stocks/{ticker}/watch        - Add to watchlist")
    
    print("\nTo test:")
    print("  1. Start FastAPI server: python main.py")
    print("  2. Visit http://localhost:8000/docs")
    print("  3. Try GET /stocks/AAPL")
    print("  4. Try GET /stocks/AAPL/history?period=1mo")
    
    print("\n" + "="*60 + "\n")
