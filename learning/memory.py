from storage.database import get_connection

def update_action_stats(action: str, reward: float):
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS action_stats (
            action TEXT PRIMARY KEY,
            total INTEGER,
            score REAL
        )
    """)
    conn.execute("""
        INSERT INTO action_stats (action, total, score)
        VALUES (?, 1, ?)
        ON CONFLICT(action) DO UPDATE SET
            total = total + 1,
            score = score + excluded.score
    """, (action, reward))
    conn.commit()
