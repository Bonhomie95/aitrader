from storage.database import get_connection


def migrate():
    conn = get_connection()

    # check existing columns
    cols = conn.execute("PRAGMA table_info(performance)").fetchall()
    col_names = {c["name"] for c in cols}

    if "win" not in col_names:
        print("➕ Adding 'win' column to performance table")
        conn.execute("ALTER TABLE performance ADD COLUMN win INTEGER DEFAULT 0")
    else:
        print("✅ 'win' column already exists")

    conn.commit()


if __name__ == "__main__":
    migrate()
