import os
import httpx
import json
from loguru import logger
from dotenv import load_dotenv

load_dotenv()
OOLAMA_URL = os.getenv("OOLAMA_URL", "http://localhost:11434")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "llama3:latest")

def call_oolama_generate(prompt: str, model: str = None):
    model = model or DEFAULT_MODEL
    payload = {
        "model": model,
        "prompt": prompt,
        "options": {"num_predict": 512, "temperature": 0.2},
        "stream": False
    }
    try:
        with httpx.Client(timeout=120.0) as client:
            r = client.post(f"{OOLAMA_URL}/api/generate", json=payload)
            r.raise_for_status()
            data = r.json()
            return data.get("response", "No response generated.")
    except Exception as e:
        logger.error(f"Oolama call failed: {e}")
        return "LLM generation failed."
