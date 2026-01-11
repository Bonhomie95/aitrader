import json
from typing import Any, Dict
from storage.database import get_connection


def init_performance_table() -> None:
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS performance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prediction_id INTEGER NOT NULL,
            symbol TEXT NOT NULL,
            action TEXT NOT NULL,
            confidence REAL NOT NULL,
            regime TEXT NOT NULL,

            entry_price REAL NOT NULL,
            exit_price REAL NOT NULL,
            pnl REAL NOT NULL,
            win INTEGER NOT NULL,

            meta TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()


def record_performance(
    prediction_id: int,
    symbol: str,
    action: str,
    confidence: float,
    regime: str,
    entry_price: float,
    exit_price: float,
    pnl: float,
    win: int,
    meta: Dict[str, Any] | None = None,
) -> None:
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO performance
        (prediction_id, symbol, action, confidence, regime, entry_price, exit_price, pnl, win, meta)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            int(prediction_id),
            str(symbol),
            str(action).upper(),
            float(confidence),
            str(regime),
            float(entry_price),
            float(exit_price),
            float(pnl),
            int(win),
            json.dumps(meta or {}),
        ),
    )
    conn.commit()
