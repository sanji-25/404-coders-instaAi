import json
import logging
import os
from typing import Optional
from openai import AsyncOpenAI

class UserMessage:
    def __init__(self, text: str):
        self.text = text

class LlmChat:
    """
    Production-grade LLM connector for the Hugging Face Router API.
    Replaces the previous mock implementation with real AI capabilities.
    """
    def __init__(self, api_key: Optional[str] = None, session_id: Optional[str] = None, system_message: Optional[str] = None):
        # Use provided key or fall back to HF_TOKEN from environment
        self.api_key = api_key or os.environ.get("HF_TOKEN")
        self.session_id = session_id
        self.system_message = system_message or "You are a business intelligence analyst. Respond with valid JSON only."
        self.provider = "openai"
        self.model = "moonshotai/Kimi-K2-Instruct-0905:groq"

        if not self.api_key:
            logging.warning("⚠️ No HF_TOKEN or API Key provided for LlmChat. Real AI calls will fail.")
            self.client = None
        else:
            self.client = AsyncOpenAI(
                base_url="https://router.huggingface.co/v1",
                api_key=self.api_key
            )

    def with_model(self, provider: str, model: str):
        """Allows switching models (e.g. from Kimi to Llama)."""
        self.provider = provider
        self.model = model
        return self

    async def send_message(self, user_message: UserMessage):
        """
        Sends a message to the Hugging Face Router API and returns the completion.
        """
        if not self.client:
            raise ValueError("LlmChat client not initialized. Missing API Key.")

        logging.info(f"🚀 [HFR Router] Calling model: {self.model}")
        
        try:
            messages = [
                {"role": "system", "content": self.system_message},
                {"role": "user", "content": user_message.text}
            ]
            
            completion = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                response_format={"type": "json_object"}
            )
            
            return completion.choices[0].message
            
        except Exception as e:
            logging.error(f"❌ HFR Router API Error: {e}")
            raise
