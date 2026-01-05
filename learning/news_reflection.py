import json
from typing import Dict, Any, List
from pathlib import Path

from storage.database import get_connection
from storage.policy import set_policy
from ai.ollama.client import OllamaClient
from ai.ollama.parser import parse_decision

PROMPT_PATH = Path("ai/ollama/prompts/news_reflection.txt")

DEFAULT_NEWS_POLICY = {
    "news_confidence_scale": 1.0,
    "high_risk_dampening": 0.95,
    "ignore_news_when": [],
    "notes": [],
}


def _recent_news_performance(limit: int = 120) -> List[Dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT
            p.symbol,
            p.action,
            p.confidence,
            p.news_sentiment,
            p.news_risk,
            p.news_adjust,
            f.reward
        FROM predictions p
        JOIN performance f ON f.prediction_id = p.id
        WHERE p.news_sentiment IS NOT NULL
        ORDER BY f.evaluated_at DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()

    out = []
    for r in rows:
        out.append(
            {
                "symbol": r["symbol"],
                "action": r["action"],
                "confidence": float(r["confidence"]),
                "news_sentiment": float(r["news_sentiment"]),
                "news_risk": float(r["news_risk"]),
                "news_adjust": float(r["news_adjust"]),
                "reward": float(r["reward"]),
            }
        )
    return out


def run_news_reflection() -> Dict[str, Any]:
    data = _recent_news_performance()
    if not data:
        return DEFAULT_NEWS_POLICY

    prompt_template = PROMPT_PATH.read_text(encoding="utf-8")
    prompt = prompt_template.replace(
        "{{NEWS_PERFORMANCE_JSON}}",
        json.dumps(data, ensure_ascii=False),
    )

    llm = OllamaClient()
    raw = llm.generate(prompt, temperature=0.1)
    parsed = parse_decision(raw)

    if "news_confidence_scale" not in parsed:
        policy = DEFAULT_NEWS_POLICY
    else:
        policy = {
            "news_confidence_scale": float(parsed.get("news_confidence_scale", 1.0)),
            "high_risk_dampening": float(parsed.get("high_risk_dampening", 0.95)),
            "ignore_news_when": parsed.get("ignore_news_when", []),
            "notes": parsed.get("notes", []),
        }

    # clamp
    policy["news_confidence_scale"] = max(
        0.9, min(1.1, policy["news_confidence_scale"])
    )
    policy["high_risk_dampening"] = max(0.8, min(1.0, policy["high_risk_dampening"]))

    set_policy("news_policy", policy)
    return policy
