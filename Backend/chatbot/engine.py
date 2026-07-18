"""
Chatbot Engine - Orchestrates conversational context with predictions and market data
"""

import sys
import os
from typing import Optional, List, Dict
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from chatbot.groq_client import send_message as groq_send_message
from database.models import Prediction, StockCache
from database.connection import SessionLocal


# ============================================================================
# CHATBOT ENGINE
# ============================================================================

class ChatbotEngine:
    """
    Orchestrates chatbot interactions with:
    - Groq AI for conversation
    - Database for prediction context
    - Market data for live information
    """
    
    def __init__(self):
        """Initialize chatbot engine"""
        self.conversation_history = []
        self.typing_indicator = True  # Can show typing status
        self.max_history = 10  # Keep last 10 messages
    
    def add_to_history(self, role: str, message: str):
        """Add message to conversation history"""
        self.conversation_history.append({
            "role": role,
            "content": message,
            "timestamp": datetime.now()
        })
        
        # Keep only last N messages
        if len(self.conversation_history) > self.max_history:
            self.conversation_history = self.conversation_history[-self.max_history:]
    
    def get_recent_history(self, limit: int = 5) -> List[Dict]:
        """Get recent conversation history"""
        return [
            {
                "role": msg["role"],
                "content": msg["content"]
            }
            for msg in self.conversation_history[-limit:]
        ]
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_ticker_context(self, ticker: str) -> Dict:
        """Get prediction and market context for a ticker"""
        try:
            db = SessionLocal()
            
            # Get latest prediction
            latest_pred = db.query(Prediction).filter(
                Prediction.ticker == ticker
            ).order_by(Prediction.created_at.desc()).first()
            
            # Get stock cache
            stock_cache = db.query(StockCache).filter(
                StockCache.ticker == ticker
            ).first()
            
            db.close()
            
            context = {
                "ticker": ticker,
                "prediction": None,
                "price": None
            }
            
            if latest_pred:
                context["prediction"] = {
                    "signal": latest_pred.signal,
                    "confidence": latest_pred.confidence,
                    "timestamp": latest_pred.created_at.isoformat() if hasattr(latest_pred.created_at, 'isoformat') else str(latest_pred.created_at)
                }
            
            if stock_cache:
                context["price"] = {
                    "current": stock_cache.current_price,
                    "timestamp": stock_cache.last_updated.isoformat() if hasattr(stock_cache.last_updated, 'isoformat') else str(stock_cache.last_updated)
                }
            
            return context
        
        except Exception as e:
            print(f"Error getting ticker context: {e}")
            return {"ticker": ticker}
    
    def enhance_message_with_data(self, message: str, ticker: Optional[str] = None) -> str:
        """Enhance user message with relevant data"""
        enhanced = message
        
        if ticker:
            ticker = ticker.upper().strip()
            context = self.get_ticker_context(ticker)
            
            if context.get("prediction"):
                pred = context["prediction"]
                enhanced += f"\n[Current prediction for {ticker}: {pred['signal']} ({pred['confidence']}% confidence)]"
            
            if context.get("price"):
                price = context["price"]
                enhanced += f"\n[Current price: ${price['current']}]"
        
        return enhanced
    
    async def process_message(
        self,
        user_message: str,
        ticker: Optional[str] = None,
        use_history: bool = True
    ) -> Dict:
        """
        Process user message and generate response
        
        Args:
            user_message (str): User's message
            ticker (str): Optional stock ticker context
            use_history (bool): Whether to use conversation history
        
        Returns:
            dict: Chatbot response
        """
        
        try:
            # Add user message to history
            self.add_to_history("user", user_message)
            
            # Enhance message with data context
            enhanced_message = self.enhance_message_with_data(user_message, ticker)
            
            # Get conversation history
            history = self.get_recent_history() if use_history else []
            
            # Send to Groq
            response = await groq_send_message(
                enhanced_message,
                ticker,
                history
            )
            
            if response.get("success"):
                # Add assistant response to history
                self.add_to_history("assistant", response.get("message", ""))
                
                return {
                    "success": True,
                    "response": response.get("message"),
                    "ticker": ticker,
                    "sources": response.get("sources", [])
                }
            else:
                return {
                    "success": False,
                    "error": response.get("error", "Unknown error"),
                    "response": "I'm having trouble processing that request."
                }
        
        except Exception as e:
            print(f"Error processing message: {e}")
            return {
                "success": False,
                "error": str(e),
                "response": "An error occurred while processing your request."
            }
    
    def get_quick_summary(self, ticker: str) -> str:
        """Get quick one-liner summary for a ticker"""
        try:
            context = self.get_ticker_context(ticker)
            
            if context.get("prediction"):
                pred = context["prediction"]
                return f"{ticker}: {pred['signal']} ({pred['confidence']}% confidence)"
            
            return f"{ticker}: No prediction data available"
        
        except:
            return f"{ticker}: Unable to retrieve data"


# ============================================================================
# GLOBAL ENGINE INSTANCE
# ============================================================================

_engine = None

def get_chatbot_engine() -> ChatbotEngine:
    """Get or create global chatbot engine instance"""
    global _engine
    if _engine is None:
        _engine = ChatbotEngine()
    return _engine


# ============================================================================
# PUBLIC API
# ============================================================================

async def chat(
    message: str,
    ticker: Optional[str] = None,
    use_history: bool = True
) -> Dict:
    """
    Send a message to the chatbot
    
    Args:
        message (str): User message
        ticker (str): Optional stock ticker
        use_history (bool): Use conversation history
    
    Returns:
        dict: Chatbot response
    """
    
    engine = get_chatbot_engine()
    return await engine.process_message(message, ticker, use_history)


def get_context(ticker: str) -> Dict:
    """Get market context for a ticker"""
    engine = get_chatbot_engine()
    return engine.get_ticker_context(ticker)


def get_summary(ticker: str) -> str:
    """Get quick summary for a ticker"""
    engine = get_chatbot_engine()
    return engine.get_quick_summary(ticker)


def start_conversation() -> ChatbotEngine:
    """Start a new conversation"""
    engine = get_chatbot_engine()
    engine.clear_history()
    return engine


def get_history() -> List[Dict]:
    """Get current conversation history"""
    engine = get_chatbot_engine()
    return engine.get_recent_history()


# ============================================================================
# TEST SECTION
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("CHATBOT ENGINE TEST")
    print("="*60)
    
    # Test 1: Initialize engine
    print("\n[TEST 1] Initializing chatbot engine...")
    try:
        engine = get_chatbot_engine()
        print(f"  ✓ Engine initialized")
    except Exception as e:
        print(f"  ❌ Error: {e}")
    
    # Test 2: Get ticker context
    print("\n[TEST 2] Getting ticker context...")
    try:
        engine = get_chatbot_engine()
        context = engine.get_ticker_context("AAPL")
        print(f"  Ticker: {context.get('ticker')}")
        if context.get('prediction'):
            print(f"  Latest prediction: {context['prediction']}")
        print(f"  ✓ Context retrieved")
    except Exception as e:
        print(f"  ❌ Error: {e}")
    
    # Test 3: History management
    print("\n[TEST 3] Testing history management...")
    try:
        engine = get_chatbot_engine()
        engine.clear_history()
        engine.add_to_history("user", "Test message")
        engine.add_to_history("assistant", "Test response")
        history = engine.get_recent_history()
        print(f"  Messages in history: {len(history)}")
        print(f"  ✓ History working")
    except Exception as e:
        print(f"  ❌ Error: {e}")
    
    # Test 4: Message enhancement
    print("\n[TEST 4] Testing message enhancement...")
    try:
        engine = get_chatbot_engine()
        original = "What is the outlook?"
        enhanced = engine.enhance_message_with_data(original, "AAPL")
        if enhanced != original:
            print(f"  Original: {original}")
            print(f"  Enhanced: {enhanced[:80]}...")
            print(f"  ✓ Enhancement working")
        else:
            print(f"  ℹ️  No data available for enhancement")
    except Exception as e:
        print(f"  ❌ Error: {e}")
    
    # Test 5: Quick summary
    print("\n[TEST 5] Getting quick summary...")
    try:
        engine = get_chatbot_engine()
        summary = engine.get_quick_summary("AAPL")
        print(f"  Summary: {summary}")
        print(f"  ✓ Summary generated")
    except Exception as e:
        print(f"  ❌ Error: {e}")
    
    print("\n" + "="*60)
    print("CHATBOT ENGINE TESTS COMPLETE")
    print("="*60 + "\n")
