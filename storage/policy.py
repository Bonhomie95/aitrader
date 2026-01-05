import json
from typing import Any, Dict
from storage.database import get_connection


def init_policy_table() -> None:
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS policy (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()


def set_policy(key: str, value: Dict[str, Any]) -> None:
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO policy (key, value) VALUES (?, ?)
        ON CONFLICT(key) DO UPDATE SET
            value = excluded.value,
            updated_at = CURRENT_TIMESTAMP
        """,
        (key, json.dumps(value)),
    )
    conn.commit()


def get_policy(key: str, default: Dict[str, Any]) -> Dict[str, Any]:
    conn = get_connection()
    row = conn.execute(
        "SELECT value FROM policy WHERE key = ?",
        (key,),
    ).fetchone()

    if not row:
        return default

    try:
        parsed = json.loads(row["value"])
        return parsed if isinstance(parsed, dict) else default
    except Exception:
        return default
