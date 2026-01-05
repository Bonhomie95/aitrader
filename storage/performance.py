from storage.database import get_connection

def init_performance_table():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS performance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prediction_id INTEGER,
            symbol TEXT,
            action TEXT,
            confidence REAL,
            outcome REAL,
            reward REAL,
            evaluated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
