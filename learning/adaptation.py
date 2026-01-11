from __future__ import annotations

from typing import Dict, Any
from statistics import mean

from storage.database import get_connection
from storage.policy import get_policy, set_policy
from utils.logger import setup_logger

log = setup_logger("adaptation")

MIN_SAMPLES = 20
MAX_DELTA = 0.03  # max threshold shift per run


def _fetch_recent_performance(limit: int = 200) -> list[dict]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT action, confidence, outcome, reward, regime
        FROM performance
        ORDER BY id DESC
        LIMIT ?
        """,
        (int(limit),),
    ).fetchall()
    return [dict(r) for r in rows]


def adapt_policies() -> None:
    rows = _fetch_recent_performance()
    if len(rows) < MIN_SAMPLES:
        log.info("⏳ Not enough samples for adaptation")
        return

    # -----------------------------
    # Aggregate stats
    # -----------------------------
    wins = [r for r in rows if r["outcome"] > 0]
    losses = [r for r in rows if r["outcome"] <= 0]

    win_rate = len(wins) / max(len(rows), 1)
    avg_conf = mean(r["confidence"] for r in rows)

    # -----------------------------
    # Threshold delta adaptation
    # -----------------------------
    reflection = get_policy("reflection_policy", {})
    delta = float(reflection.get("threshold_delta", 0.0))

    if win_rate < 0.48 and avg_conf > 0.6:
        delta += 0.01
    elif win_rate > 0.58 and avg_conf < 0.7:
        delta -= 0.01

    delta = max(-MAX_DELTA, min(MAX_DELTA, delta))

    reflection["threshold_delta"] = round(delta, 4)
    reflection.setdefault("notes", []).append(
        f"Auto-adapt: win_rate={win_rate:.2f}, avg_conf={avg_conf:.2f}"
    )

    set_policy("reflection_policy", reflection)

    # -----------------------------
    # Action floors per regime
    # -----------------------------
    floors = get_policy("action_floors_by_regime", {})

    for regime in floors:
        for action in floors[regime]:
            subset = [
                r for r in rows if r["regime"] == regime and r["action"] == action
            ]

            if len(subset) < 10:
                continue

            action_wr = sum(1 for r in subset if r["outcome"] > 0) / len(subset)

            if action_wr < 0.45:
                floors[regime][action] += 0.01
            elif action_wr > 0.60:
                floors[regime][action] -= 0.005

            floors[regime][action] = round(
                max(0.5, min(0.9, floors[regime][action])), 4
            )

    set_policy("action_floors_by_regime", floors)

    log.info(
        f"🧠 Adapted policies | win_rate={win_rate:.2f} "
        f"| avg_conf={avg_conf:.2f} | delta={delta:.3f}"
    )
