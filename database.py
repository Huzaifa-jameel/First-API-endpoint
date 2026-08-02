import sqlite3

DB_NAME = "tasks.db"


def get_db_connection():
    """Connects to tasks.db and configures row access by column name."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """
    Creates tasks.db and the tasks table if missing.
    Seeds 3 example tasks only if the table is completely empty.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # Create tasks table schema
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0
            )
        """)

        # Count rows to prevent duplicate seeding on server restarts
        cursor.execute("SELECT COUNT(*) FROM tasks")
        row_count = cursor.fetchone()[0]

        if row_count == 0:
            seed_tasks = [
                ("Learn SQLite basics", 1),
                ("Connect FastAPI CRUD to SQLite database", 0),
                ("Explore DB Browser for SQLite", 0)
            ]
            cursor.executemany(
                "INSERT INTO tasks (title, done) VALUES (?, ?)", 
                seed_tasks
            )
            conn.commit()


def format_task(row: sqlite3.Row) -> dict:
    """Helper function to transform SQLite Row objects into standard API dicts."""
    return {
        "id": row["id"],
        "title": row["title"],
        "done": bool(row["done"])
    }