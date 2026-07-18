import sys
import os
from typing import Optional, List, Dict
import asyncio
from groq import Groq
import httpx

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import Groq API Key from config
from config import GROQ_API_KEY

# ============================================================================
# SYSTEM PROMPT
# ============================================================================

SYSTEM_PROMPT = """You are an expert financial analyst and trading advisor. 
Your goal is to provide deep insights into stock market trends, technical analysis, and prediction verification.
Always be professional, data-driven, and transparent about risks.
You have access to real-time predictions verified on the blockchain."""

# ============================================================================
# GROQ CLIENT WRAPPER
# ============================================================================

class GroqChatClient:
    """Wrapper for Groq API client"""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize Groq client"""
        self.api_key = api_key or GROQ_API_KEY
        self.model_name = "llama-3.3-70b-versatile"
        
        # Unset proxy environment variables that can cause issues with Groq client initialization
        os.environ.pop('HTTP_PROXY', None)
        os.environ.pop('HTTPS_PROXY', None)
        os.environ.pop('http_proxy', None)
        os.environ.pop('https_proxy', None)
        
        if self.api_key:
            try:
                # Use a clean httpx client to avoid automatic proxy injection which causes errors
                http_client = httpx.Client()
                self.client = Groq(api_key=self.api_key, http_client=http_client)
                print(f"✓ Groq client initialized with model: {self.model_name}")
            except Exception as e:
                print(f"⚠️  Warning: Could not initialize Groq: {e}")
                self.client = None
        else:
            self.client = None
            print("⚠️  Warning: GROQ_API_KEY not set")

    def send_message(
        self,
        user_message: str,
        ticker: Optional[str] = None,
        conversation_history: Optional[List[Dict]] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> Dict:
        """Send a message to Groq and get a response"""
        
        try:
            if not self.client:
                return {"success": False, "error": "Groq client not initialized", "message": "AI service unavailable"}
            
            if not user_message or len(user_message.strip()) == 0:
                return {"success": False, "error": "Empty message", "message": ""}

            # Build messages list
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            
            if conversation_history:
                for msg in conversation_history:
                    messages.append({
                        "role": msg.get("role", "user"),
                        "content": msg.get("content", "")
                    })

            # Add current user message and ticker context
            current_message = user_message
            if ticker and ticker.upper() not in user_message.upper():
                current_message += f"\n[Context: Analyzing {ticker.upper()}]"
            
            messages.append({"role": "user", "content": current_message})

            # Call Groq API
            chat_completion = self.client.chat.completions.create(
                messages=messages,
                model=self.model_name,
                temperature=temperature,
                max_tokens=max_tokens,
                top_p=1,
                stream=False,
            )
            
            return {
                "success": True,
                "message": chat_completion.choices[0].message.content,
                "ticker": ticker,
                "model": self.model_name
            }

        except Exception as e:
            error_msg = str(e)
            print(f"[Groq Error] {error_msg}")
            return {"success": False, "error": error_msg, "message": "Encountered a neural signal interruption."}

# ============================================================================
# GLOBAL INSTANCE & PUBLIC FUNCTIONS
# ============================================================================

_groq_client = None

def get_groq_client() -> GroqChatClient:
    global _groq_client
    if _groq_client is None:
        _groq_client = GroqChatClient()
    return _groq_client

async def send_message(message: str, ticker: Optional[str] = None, history: Optional[List[Dict]] = None) -> Dict:
    client = get_groq_client()
    # Groq client is synchronous but we wrap it in a thread for async safety if needed
    return await asyncio.to_thread(client.send_message, message, ticker, history)

def get_system_prompt() -> str:
    """Return the system prompt used by the chatbot."""
    return SYSTEM_PROMPT