# ai/decision_engine.py
import json
from pathlib import Path
from typing import Any, Dict

from ai.ollama.client import OllamaClient
from ai.ollama.parser import parse_decision
from config.settings import settings

PROMPT_PATH = Path("ai/ollama/prompts/decision.txt")

class DecisionEngine:
    def __init__(self):
        self.llm = OllamaClient()

    def decide(self, symbol: str, features: Dict[str, Any]) -> Dict[str, Any]:
        prompt_template = PROMPT_PATH.read_text(encoding="utf-8")
        features_json = json.dumps(
            {"symbol": symbol, **features},
            ensure_ascii=False
        )

        prompt = prompt_template.replace("{{FEATURES_JSON}}", features_json)

        raw = self.llm.generate(prompt=prompt, temperature=0.1)
        parsed = parse_decision(raw)

        passed = parsed["confidence"] >= settings.CONFIDENCE_THRESHOLD

        return {
            "symbol": symbol,
            "action": parsed["action"],
            "confidence": round(parsed["confidence"], 4),
            "passed_gate": passed,
            "reasons": parsed["reasons"],
        }
