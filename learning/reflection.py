import json
from typing import Any, Dict, List
from storage.database import get_connection
from storage.policy import set_policy
from ai.ollama.client import OllamaClient
from ai.ollama.parser import parse_decision  # reuse extractor for JSON block


def _last_performance(n: int = 120) -> List[Dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT symbol, action, confidence, reward, evaluated_at
        FROM performance
        ORDER BY id DESC
        LIMIT ?
        """,
        (n,),
    ).fetchall()

    out: List[Dict[str, Any]] = []
    for r in rows:
        out.append({
            "symbol": r["symbol"],
            "action": r["action"],
            "confidence": float(r["confidence"] or 0.0),
            "reward": float(r["reward"] or 0.0),
            "evaluated_at": r["evaluated_at"],
        })
    return out


def _action_stats() -> Dict[str, Any]:
    conn = get_connection()
    rows = conn.execute("SELECT action, total, score FROM action_stats").fetchall()
    summary: Dict[str, Any] = {}
    for r in rows:
        a = str(r["action"]).upper()
        total = int(r["total"] or 0)
        score = float(r["score"] or 0.0)
        summary[a] = {"total": total, "score": score, "avg": (score / total) if total else 0.0}
    return summary


def run_reflection(model_temperature: float = 0.1) -> Dict[str, Any]:
    from pathlib import Path
    prompt_path = Path("ai/ollama/prompts/reflection.txt")
    template = prompt_path.read_text(encoding="utf-8")

    payload = {
        "recent_performance": _last_performance(120),
        "action_stats": _action_stats(),
    }

    prompt = template.replace("{{REFLECTION_INPUT_JSON}}", json.dumps(payload, ensure_ascii=False))
    llm = OllamaClient()
    raw = llm.generate(prompt, temperature=model_temperature)

    # We only need JSON extraction; parse_decision extracts {...} reliably.
    parsed = parse_decision(raw)

    # parse_decision returns BUY/SELL/HOLD schema if it can't parse properly.
    # Detect that and fallback.
    if "threshold_delta" not in parsed:
        policy = {
            "threshold_delta": 0.0,
            "action_adjust": {"BUY": 0.0, "SELL": 0.0, "HOLD": 0.0},
            "regime_adjust": {},
            "notes": ["reflection_parse_failed"],
        }
    else:
        policy = parsed

    set_policy("reflection_policy", policy)
    return policy
