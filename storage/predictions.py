# storage/predictions.py
import json
from storage.database import get_connection


def init_predictions_table() -> None:
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            action TEXT NOT NULL,
            confidence REAL NOT NULL,
            features TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()


def save_prediction(
    symbol: str,
    action: str,
    confidence: float,
    features: dict,
) -> int:
    conn = get_connection()
    cur = conn.execute(
        """
        INSERT INTO predictions (symbol, action, confidence, features)
        VALUES (?, ?, ?, ?)
        """,
        (symbol, action, confidence, json.dumps(features)),
    )
    conn.commit()

    prediction_id = cur.lastrowid
    if prediction_id is None:
        raise RuntimeError("Failed to persist prediction (no row id)")

    return int(prediction_id)
