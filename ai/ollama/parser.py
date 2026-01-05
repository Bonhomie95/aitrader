# ai/ollama/parser.py
import json
import re
from typing import Any, Dict

_ALLOWED_ACTIONS = {"BUY", "SELL", "HOLD"}

def _extract_json_object(text: str) -> str | None:
    """
    Extract first {...} block. Works even if model adds stray text.
    """
    if not text:
        return None

    m = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not m:
        return None
    return m.group(0)

def parse_decision(text: str) -> Dict[str, Any]:
    raw = _extract_json_object(text)
    if not raw:
        return {"action": "HOLD", "confidence": 0.0, "reasons": ["no_json_returned"]}

    try:
        obj = json.loads(raw)
    except Exception:
        return {"action": "HOLD", "confidence": 0.0, "reasons": ["json_parse_failed"]}

    action = str(obj.get("action", "HOLD")).upper()
    confidence = obj.get("confidence", 0.0)
    reasons = obj.get("reasons", [])

    if action not in _ALLOWED_ACTIONS:
        action = "HOLD"

    try:
        confidence = float(confidence)
    except Exception:
        confidence = 0.0

    # clamp
    if confidence < 0.0: confidence = 0.0
    if confidence > 1.0: confidence = 1.0

    if not isinstance(reasons, list):
        reasons = ["reasons_not_list"]

    # keep reasons short & safe
    reasons = [str(r)[:120] for r in reasons[:5]] or ["no_reasons"]

    return {"action": action, "confidence": confidence, "reasons": reasons}
