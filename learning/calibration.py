from __future__ import annotations
from typing import Dict
from storage.database import get_connection


def _avg_reward_last_n(n: int = 200) -> float:
    conn = get_connection()
    row = conn.execute(
        "SELECT AVG(reward) AS avg_reward FROM performance ORDER BY id DESC LIMIT ?",
        (n,),
    ).fetchone()
    val = row["avg_reward"] if row else None
    return float(val) if isinstance(val, (int, float)) and val is not None else 0.0


def _action_score_map() -> Dict[str, float]:
    """
    Returns normalized action scores in [-1, +1] based on cumulative performance.
    """
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS action_stats (
            action TEXT PRIMARY KEY,
            total INTEGER,
            score REAL
        )
    """)
    rows = conn.execute("SELECT action, total, score FROM action_stats").fetchall()

    out: Dict[str, float] = {}
    for r in rows:
        total = int(r["total"] or 0)
        score = float(r["score"] or 0.0)
        if total <= 0:
            continue
        avg = score / total
        # clamp roughly
        if avg < -1: avg = -1.0
        if avg > 1: avg = 1.0
        out[str(r["action"]).upper()] = float(avg)
    return out


def compute_dynamic_threshold(
    base: float,
    min_t: float = 0.65,
    max_t: float = 0.85,
    lookback: int = 200,
) -> float:
    """
    If avg reward is negative -> raise threshold (more conservative)
    If avg reward is positive -> lower threshold a bit (more aggressive)
    """
    avg_reward = _avg_reward_last_n(lookback)

    # gentle adjustment
    adj = 0.0
    if avg_reward < 0:
        adj = min(0.08, abs(avg_reward) * 0.20)   # increase threshold
        t = base + adj
    else:
        adj = min(0.05, avg_reward * 0.15)       # decrease threshold
        t = base - adj

    if t < min_t: t = min_t
    if t > max_t: t = max_t
    return float(round(t, 4))


def apply_action_weighting(confidence: float, action: str) -> float:
    """
    Uses action_stats to scale confidence slightly.
    """
    scores = _action_score_map()
    s = scores.get(action.upper(), 0.0)

    # scale factor in [0.90, 1.10]
    factor = 1.0 + (0.10 * s)
    c = confidence * factor

    if c < 0.0: c = 0.0
    if c > 1.0: c = 1.0
    return float(round(c, 4))


def apply_regime_scaling(confidence: float, action: str, regime: str) -> float:
    """
    regime: bull|bear|sideways|unknown
    """
    regime = (regime or "unknown").lower()
    action = action.upper()

    # conservative defaults
    factor = 1.0

    if regime == "bull":
        if action == "BUY": factor = 1.05
        elif action == "SELL": factor = 0.93
    elif regime == "bear":
        if action == "SELL": factor = 1.05
        elif action == "BUY": factor = 0.93
    elif regime == "sideways":
        if action in ("BUY", "SELL"): factor = 0.92
        elif action == "HOLD": factor = 1.03

    c = confidence * factor
    if c < 0.0: c = 0.0
    if c > 1.0: c = 1.0
    return float(round(c, 4))
