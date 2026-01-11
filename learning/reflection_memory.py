from storage.database import get_connection
from datetime import datetime


def init_reflection_table() -> None:
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS reflection_memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            context TEXT NOT NULL,
            summary TEXT NOT NULL,
            actions TEXT,
            regimes TEXT
        )
        """
    )
    conn.commit()


def store_reflection(
    *,
    context: str,
    summary: str,
    actions: list[str],
    regimes: list[str],
) -> None:
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO reflection_memory
        (created_at, context, summary, actions, regimes)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            datetime.utcnow().isoformat(),
            context,
            summary,
            ",".join(actions),
            ",".join(regimes),
        ),
    )
    conn.commit()
