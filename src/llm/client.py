"""
LLM Client handling multi-provider routing and graceful fallback.
Providers supported: Local 7B/8B Open-Source Models, Google Gemini, OpenRouter, Pollinations.
"""

import json
import urllib.parse
from typing import Optional, Any, Dict
import requests
from config.settings import settings
from src.utils.logger import logger


class LLMClient:
    """Multi-provider LLM client with local open-source support and automatic failover."""

    def __init__(self, use_local: Optional[bool] = None):
        self.use_local = settings.USE_LOCAL_LLM if use_local is None else use_local
        self._local_engine = None
        self._gemini_configured = False

        if self.use_local:
            self._init_local_engine()
        else:
            self._init_gemini()

    def _init_local_engine(self) -> None:
        """Initializes local open-source model engine."""
        try:
            from src.llm.local_llm import LocalLLMEngine
            self._local_engine = LocalLLMEngine()
            logger.info("Local open-source LLM engine ready.")
        except Exception as e:
            logger.warning(f"Could not load local LLM engine: {e}. Falling back to cloud APIs.")
            self.use_local = False
            self._init_gemini()

    def _init_gemini(self) -> None:
        """Initialize Google Gemini SDK lazily if API key is provided."""
        if settings.GOOGLE_API_KEY:
            try:
                import google.generativeai as genai
                genai.configure(api_key=settings.GOOGLE_API_KEY)
                self.gemini_model = genai.GenerativeModel(settings.DEFAULT_GEMINI_MODEL)
                self._gemini_configured = True
                logger.info(f"Gemini LLM initialized with model {settings.DEFAULT_GEMINI_MODEL}.")
            except Exception as e:
                logger.warning(f"Failed to configure Gemini: {e}")
                self._gemini_configured = False

    def generate(self, prompt: str) -> Optional[str]:
        """
        Executes generation with fallback strategy:
        1. Local 7B/8B Open-Source LLM (if enabled)
        2. Google Gemini
        3. OpenRouter API
        4. Pollinations API (Free tier fallback)
        """
        # 1. Try Local Model if enabled
        if self.use_local and self._local_engine:
            try:
                logger.debug("Generating response using Local open-source LLM...")
                res = self._local_engine.generate(prompt)
                if res and len(res) > 5:
                    return res
            except Exception as e:
                logger.warning(f"Local LLM generation failed: {e}. Falling back to Cloud LLM.")

        # 2. Try Gemini
        if self._gemini_configured:
            try:
                logger.debug("Generating response with Google Gemini...")
                response = self.gemini_model.generate_content(prompt)
                if response and response.text:
                    return response.text.strip()
            except Exception as e:
                logger.warning(f"Gemini API request failed: {e}. Falling back to secondary provider.")

        # 3. Try OpenRouter
        if settings.OPENROUTER_API_KEY:
            try:
                logger.debug("Attempting OpenRouter API call...")
                res = self._call_openrouter(prompt)
                if res:
                    return res
            except Exception as e:
                logger.warning(f"OpenRouter API request failed: {e}. Falling back to Pollinations.")

        # 4. Try Pollinations
        return self._call_pollinations(prompt)

    def _call_openrouter(self, prompt: str) -> Optional[str]:
        """Calls OpenRouter Chat Completions API."""
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": settings.DEFAULT_OPENROUTER_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
            "max_tokens": 1000
        }
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        if resp.status_code == 200:
            data = resp.json()
            return data["choices"][0]["message"]["content"].strip()
        return None

    def _call_pollinations(self, prompt: str) -> Optional[str]:
        """Calls Pollinations public text endpoint as zero-config fallback."""
        encoded = urllib.parse.quote(prompt)
        url = f"https://text.pollinations.ai/{encoded}?model=openai"
        try:
            resp = requests.get(url, timeout=25)
            if resp.status_code == 200:
                return resp.text.strip()
        except Exception as e:
            logger.error(f"All LLM providers failed. Pollinations error: {e}")
        return None

    @staticmethod
    def extract_json(raw_text: str) -> Optional[Dict[str, Any]]:
        """Safely parses JSON payload from LLM markdown / conversational output."""
        if not raw_text:
            return None
        try:
            start = raw_text.find("{")
            end = raw_text.rfind("}") + 1
            if start != -1 and end != 0:
                json_str = raw_text[start:end]
                return json.loads(json_str)
        except Exception as e:
            logger.warning(f"Failed to extract JSON from response: {e}")
        return None
