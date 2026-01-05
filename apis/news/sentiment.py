import json
from typing import Dict, Any, List
from ai.ollama.client import OllamaClient
from ai.ollama.parser import parse_decision  # reuse JSON extractor
from pathlib import Path

PROMPT_PATH = Path("ai/ollama/prompts/sentiment.txt")

DEFAULT_NEWS_IMPACT = {
    "sentiment": 0.0,
    "risk": 0.0,
    "signals": [],
    "confidence_adjust": 0.0,
}

def analyze_news(items: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not items:
        return DEFAULT_NEWS_IMPACT

    prompt_tmpl = PROMPT_PATH.read_text(encoding="utf-8")
    payload = json.dumps(items, ensure_ascii=False)
    prompt = prompt_tmpl.replace("{{NEWS_JSON}}", payload)

    llm = OllamaClient()
    raw = llm.generate(prompt, temperature=0.1)

    parsed = parse_decision(raw)
    # parse_decision returns action schema on failure; detect that
    if "sentiment" not in parsed:
        return DEFAULT_NEWS_IMPACT

    # clamp + sanitize
    sentiment = float(parsed.get("sentiment", 0.0))
    risk = float(parsed.get("risk", 0.0))
    adj = float(parsed.get("confidence_adjust", 0.0))

    sentiment = max(-1.0, min(1.0, sentiment))
    risk = max(0.0, min(1.0, risk))
    adj = max(-0.05, min(0.05, adj))

    signals = parsed.get("signals", [])
    if not isinstance(signals, list):
        signals = []

    return {
        "sentiment": round(sentiment, 3),
        "risk": round(risk, 3),
        "signals": [str(s)[:120] for s in signals[:5]],
        "confidence_adjust": round(adj, 4),
    }
