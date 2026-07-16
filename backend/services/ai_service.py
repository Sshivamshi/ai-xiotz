"""AI runners (Gemini / Ollama) without Streamlit."""
from __future__ import annotations

import subprocess
from functools import lru_cache

import google.generativeai as genai
from google.api_core.exceptions import ResourceExhausted
from ollama import Client

from backend.config_bridge import (
    CLOUD_MODEL_MAP,
    GENIE_MODEL,
    LOCAL_MODEL_MAP,
    OLLAMA_CLOUD_HOST,
)
from backend.secrets_loader import get_api_keys
from utils.gemini_key_manager import GeminiKeyManager


@lru_cache(maxsize=1)
def get_gemini_manager() -> GeminiKeyManager:
    keys = get_api_keys()
    return GeminiKeyManager(
        primary_key=keys.get("GEMINI_API_AI_Summary", ""),
        key_pool=keys.get("GEMINI_API_POOL", []) or [],
    )


@lru_cache(maxsize=1)
def get_ollama_client() -> Client | None:
    keys = get_api_keys()
    api_key = keys.get("OLLAMA_API_KEY", "")
    if not api_key:
        return None
    return Client(host=OLLAMA_CLOUD_HOST, headers={"Authorization": f"Bearer {api_key}"})


def call_gemini_with_rotation(prompt: str, model_name: str | None = None) -> str:
    model_name = model_name or GENIE_MODEL
    manager = get_gemini_manager()
    last_error = None
    for _ in range(max(len(manager.keys), 1)):
        key = manager.get_next_key()
        try:
            genai.configure(api_key=key)
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            return getattr(response, "text", None) or str(response)
        except Exception as exc:
            last_error = exc
            if isinstance(exc, ResourceExhausted) or manager._should_retry(exc):
                manager.mark_failed(key)
                continue
            raise
    raise RuntimeError(f"All Gemini keys failed. Last error: {last_error}")


def normalize_ai_choice(ai_choice: str | None) -> str:
    """Fix Streamlit config/UI mismatch: Gemini (Paid API) vs Gemini (API key)."""
    if not ai_choice:
        return "Ollama Cloud - gpt-oss:120b"
    if ai_choice in ("Gemini (Paid API)", "Gemini (API key)"):
        return "Gemini (API key)"
    return ai_choice


def run_ai(prompt: str, ai_choice: str | None = None) -> str:
    ai_choice = normalize_ai_choice(ai_choice)
    if ai_choice == "Gemini (API key)":
        return call_gemini_with_rotation(prompt, GENIE_MODEL)

    if ai_choice in LOCAL_MODEL_MAP:
        mdl = LOCAL_MODEL_MAP[ai_choice]
        result = subprocess.run(
            ["ollama", "run", mdl],
            input=prompt.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True,
        )
        return result.stdout.decode("utf-8", errors="replace")

    if ai_choice in CLOUD_MODEL_MAP:
        client = get_ollama_client()
        if client is None:
            raise RuntimeError("OLLAMA_API_KEY is not configured.")
        mdl = CLOUD_MODEL_MAP[ai_choice]
        response = client.chat(model=mdl, messages=[{"role": "user", "content": prompt}])
        return response["message"]["content"]

    raise ValueError(f"Unknown AI engine: {ai_choice}")


def run_prediction_ai(prompt: str) -> str:
    try:
        return call_gemini_with_rotation(prompt, GENIE_MODEL)
    except Exception as exc:
        return f"Prediction Error: {exc}"
