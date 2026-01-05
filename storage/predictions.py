import json
from datetime import datetime, timedelta
from typing import Any
from storage.database import get_connection


def utc_now() -> str:
    return datetime.utcnow().isoformat()


def init_predictions_table() -> None:
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            action TEXT NOT NULL,
            confidence REAL NOT NULL,
            threshold REAL NOT NULL,
            regime TEXT NOT NULL,
            entry_price REAL NOT NULL,
            horizon_minutes INTEGER NOT NULL,
            entry_ts TEXT NOT NULL,
            due_at TEXT NOT NULL,
            evaluated INTEGER NOT NULL DEFAULT 0,

            -- Phase 6.1
            news_sentiment REAL,
            news_risk REAL,
            news_adjust REAL,

            features TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()


def save_prediction(
    *,
    symbol: str,
    action: str,
    confidence: float,
    threshold: float,
    regime: str,
    entry_price: float,
    horizon_minutes: int,
    features: dict,
    news_sentiment: float,
    news_risk: float,
    news_adjust: float,
) -> int:
    entry_ts = utc_now()
    due_at = (datetime.utcnow() + timedelta(minutes=int(horizon_minutes))).isoformat()

    conn = get_connection()
    cur = conn.execute(
        """
        INSERT INTO predictions (
            symbol,
            action,
            confidence,
            threshold,
            regime,
            entry_price,
            horizon_minutes,
            entry_ts,
            due_at,
            features,
            news_sentiment,
            news_risk,
            news_adjust
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            symbol,
            action,
            float(confidence),
            float(threshold),
            regime,
            float(entry_price),
            int(horizon_minutes),
            entry_ts,
            due_at,
            json.dumps(features, ensure_ascii=False),
            float(news_sentiment),
            float(news_risk),
            float(news_adjust),
        ),
    )
    conn.commit()

    prediction_id = cur.lastrowid
    if prediction_id is None:
        raise RuntimeError("Failed to persist prediction (no row id)")

    return int(prediction_id)


def fetch_due_predictions(limit: int = 50) -> list[dict]:
    conn = get_connection()
    now_iso = datetime.utcnow().isoformat()

    rows = conn.execute(
        """
        SELECT
            id,
            symbol,
            action,
            confidence,
            regime,
            entry_price,
            entry_ts,
            due_at
        FROM predictions
        WHERE evaluated = 0 AND due_at <= ?
        ORDER BY due_at ASC
        LIMIT ?
        """,
        (now_iso, int(limit)),
    ).fetchall()

    return [dict(r) for r in rows]


def mark_evaluated(prediction_id: int) -> None:
    conn = get_connection()
    conn.execute(
        "UPDATE predictions SET evaluated = 1 WHERE id = ?",
        (int(prediction_id),),
    )
    conn.commit()
