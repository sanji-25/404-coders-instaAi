import os
import aiohttp
import logging
import asyncio
from typing import Dict, List, Optional

class HuggingFaceIntentGuard:
    """
    Hugging Face Cloud Intent Guard.
    Uses Zero-Shot Classification to identify lead intent before expensive LLM analysis.
    """
    
    API_URL = "https://router.huggingface.co/v1/chat/completions"
    MODEL = "meta-llama/Llama-3.1-70B-Instruct"
    
    CANDIDATE_LABELS = [
        "business/brand", 
        "individual creator", 
        "ecommerce shop", 
        "personal profile", 
        "fan page/community"
    ]

    def __init__(self):
        self.api_key = os.environ.get("HUGGINGFACE_API_KEY", "").strip()
        self.enabled = bool(self.api_key)
        if not self.enabled:
            logging.warning("Hugging Face API Key not found. Intent Guard is DISABLED.")

    async def classify_intent(self, text: str) -> Optional[Dict]:
        """
        Classify the intent using high-speed Moonshot Kimi on the HFR Router.
        """
        if not self.enabled or not text or len(text) < 10:
            return None

        headers = {"Authorization": f"Bearer {self.api_key}"}
        
        # We'll use a chat completion instead of raw inference
        payload = {
            "model": self.MODEL,
            "messages": [
                {"role": "system", "content": f"You are a lead qualification specialist. Classify the user into exactly one of these categories: {', '.join(self.CANDIDATE_LABELS)}. Respond with valid JSON only."},
                {"role": "user", "content": f"Profile Bio: {text}"}
            ],
            "response_format": {"type": "json_object"}
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(self.API_URL, headers=headers, json=payload, timeout=10) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        raw_json = json.loads(data['choices'][0]['message']['content'])
                        
                        top_label = raw_json.get("category", "unknown")
                        top_score = 1.0 # Simple classification
                        
                        logging.info(f"✨ [HF Intent Guard] Identified Intent: {top_label}")
                        return {
                            "top_label": top_label,
                            "top_score": top_score,
                            "all_scores": {top_label: top_score}
                        }
                    else:
                        err_text = await resp.text()
                        logging.warning(f"Hugging Face API error ({resp.status}): {err_text}")
                        return None
        except Exception as e:
            logging.error(f"Hugging Face classification failed: {e}")
            return None

    def should_bypass_llm(self, classification: Dict) -> bool:
        """
        Decision logic: Bypass LLM if it's clearly a personal or fan page.
        Threshold: >70% confidence in a 'Low Intent' category.
        """
        if not classification:
            return False
            
        low_intent_labels = ["personal profile", "fan page/community"]
        top_label = classification.get("top_label")
        top_score = classification.get("top_score", 0)
        
        if top_label in low_intent_labels and top_score > 0.75:
            logging.info(f"🚫 [HF Filter] Low intent detected for {top_label}. Bypassing expensive LLM calls.")
            return True
        return False
