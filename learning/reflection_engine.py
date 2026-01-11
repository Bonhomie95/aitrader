from __future__ import annotations

from collections import Counter
from statistics import mean

from ai.ollama.client import OllamaClient
from storage.database import get_connection
from storage.policy import get_policy, set_policy
from learning.reflection_memory import store_reflection
from utils.logger import setup_logger

log = setup_logger("reflection")

MIN_SAMPLES = 25
MAX_DELTA = 0.02  # absolute cap per reflection


def _fetch_recent_performance(limit: int = 200) -> list[dict]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT symbol, action, confidence, outcome, regime
        FROM performance
        ORDER BY id DESC
        LIMIT ?
        """,
        (int(limit),),
    ).fetchall()
    return [dict(r) for r in rows]


def run_reflection() -> None:
    rows = _fetch_recent_performance()
    if len(rows) < MIN_SAMPLES:
        log.info("⏳ Not enough samples for reflection")
        return

    llm = OllamaClient()

    # -----------------------------
    # Aggregate signals
    # -----------------------------
    win_rate = sum(1 for r in rows if r["outcome"] > 0) / len(rows)
    avg_conf = mean(r["confidence"] for r in rows)

    by_action = Counter(r["action"] for r in rows if r["outcome"] <= 0)
    by_regime = Counter(r["regime"] for r in rows if r["outcome"] <= 0)

    prompt = f"""
You are analyzing a trading system's recent decisions.

Summary:
- Total trades: {len(rows)}
- Win rate: {win_rate:.2f}
- Average confidence: {avg_conf:.2f}

Loss concentration:
- Actions: {dict(by_action)}
- Regimes: {dict(by_regime)}

Task:
1. Identify if confidence is miscalibrated.
2. Identify actions that need stricter filtering.
3. Identify regimes where the system struggles.
4. Suggest SMALL adjustments only.

Respond in bullet points, concise, no numbers.
"""

    reflection_text = llm.generate(prompt=prompt, temperature=0.2)

    # -----------------------------
    # Store reflection memory
    # -----------------------------
    store_reflection(
        context="recent_performance",
        summary=reflection_text,
        actions=list(by_action.keys()),
        regimes=list(by_regime.keys()),
    )

    # -----------------------------
    # Translate reflection → policy nudges
    # -----------------------------
    reflection_policy = get_policy("reflection_policy", {})
    delta = float(reflection_policy.get("threshold_delta", 0.0))

    # heuristic interpretation layer (safe)
    if win_rate < 0.48 and avg_conf > 0.6:
        delta += 0.01
    elif win_rate > 0.6 and avg_conf < 0.7:
        delta -= 0.01

    delta = max(-MAX_DELTA, min(MAX_DELTA, delta))
    reflection_policy["threshold_delta"] = round(delta, 4)

    reflection_policy.setdefault("notes", []).append(reflection_text.strip()[:300])

    set_policy("reflection_policy", reflection_policy)

    log.info(
        f"🧠 Reflection stored | win_rate={win_rate:.2f} "
        f"| avg_conf={avg_conf:.2f} | delta={delta:.3f}"
    )
