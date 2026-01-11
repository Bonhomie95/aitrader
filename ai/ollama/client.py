import os
import requests
from typing import Any, Dict

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")


class OllamaClient:
    def __init__(self, host: str = OLLAMA_HOST, model: str = OLLAMA_MODEL):
        self.host = host.rstrip("/")
        self.model = model

    def generate(self, prompt: str, temperature: float = 0.1) -> str:
        url = f"{self.host}/api/generate"

        payload: Dict[str, Any] = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": temperature},
        }

        r = requests.post(url, json=payload, timeout=60)
        r.raise_for_status()

        data: dict = r.json()
        response = data.get("response")

        if not isinstance(response, str):
            raise RuntimeError("Ollama returned invalid response")

        return response.strip()
