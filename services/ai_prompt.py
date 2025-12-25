"""
AI prompt helpers using Google Gemini API.

Provides abstraction to call Gemini API or return deterministic mock data
when no API key is configured. Includes error logging and retry logic.
"""

import json
import logging
import os
from typing import Any, Dict

import httpx


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Gemini API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

# Validate API key on import
if GEMINI_API_KEY:
    logger.info(f"✅ Gemini API configured with model: {GEMINI_MODEL}")
else:
    logger.warning("⚠️  GEMINI_API_KEY not found - using mock data fallback")


def _call_gemini(prompt: str, retry_count: int = 0) -> str:
    """
    Call the Google Gemini API and return raw content.
    Includes retry logic with exponential backoff.
    """
    api_url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    
    headers = {
        "Content-Type": "application/json",
    }
    
    body = {
        "contents": [
            {
                "parts": [
                    {
                        "text": f"You are an API that returns ONLY strict JSON without additional text or markdown formatting. {prompt}"
                    }
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.2,
            "topK": 40,
            "topP": 0.95,
            "maxOutputTokens": 2048,
        }
    }
    
    try:
        with httpx.Client(timeout=30) as client:
            resp = client.post(api_url, headers=headers, json=body)
            resp.raise_for_status()
            data = resp.json()
            
            # Extract text from Gemini response structure
            content = data["candidates"][0]["content"]["parts"][0]["text"]
            
            # Clean up potential markdown formatting
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()
            
            return content
            
    except httpx.HTTPStatusError as e:
        logger.error(f"❌ Gemini API HTTP error: {e.response.status_code} - {e.response.text}")
        
        # Retry logic for rate limits or temporary errors
        if retry_count < 2 and e.response.status_code in [429, 500, 503]:
            import time
            wait_time = (2 ** retry_count) * 1  # 1s, 2s, 4s
            logger.info(f"🔄 Retrying in {wait_time}s... (attempt {retry_count + 1}/2)")
            time.sleep(wait_time)
            return _call_gemini(prompt, retry_count + 1)
        
        raise
    except Exception as e:
        logger.error(f"❌ Gemini API error: {type(e).__name__}: {str(e)}")
        raise


def generate_ai_json(prompt: str, mock_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate JSON via Gemini AI when available; otherwise return provided mock.
    
    Args:
        prompt: The prompt to send to Gemini
        mock_data: Fallback data if AI is unavailable
        
    Returns:
        Dict containing AI-generated or mock data
    """
    if not GEMINI_API_KEY:
        logger.debug("Using mock data (no API key)")
        return mock_data

    try:
        logger.info("🤖 Calling Gemini API...")
        content = _call_gemini(prompt)
        result = json.loads(content)
        logger.info("✅ Gemini API call successful")
        return result
        
    except json.JSONDecodeError as e:
        logger.error(f"❌ Failed to parse Gemini response as JSON: {e}")
        logger.debug(f"Raw response: {content[:200]}...")
        return mock_data
        
    except Exception as e:
        logger.error(f"❌ Gemini API call failed: {type(e).__name__}: {str(e)}")
        logger.info("⚡ Falling back to mock data")
        return mock_data


