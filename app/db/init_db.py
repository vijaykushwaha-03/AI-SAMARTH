from pathlib import Path
import sqlite3

from app.config import DB_PATH, PROJECT_ROOT


def run_sql_script(connection: sqlite3.Connection, sql_path: Path) -> None:
    with sql_path.open("r", encoding="utf-8") as f:
        sql = f.read()
    connection.executescript(sql)


def initialize_database() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    schema_path = PROJECT_ROOT / "app" / "db" / "schema.sql"
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        run_sql_script(conn, schema_path)
        conn.execute("VACUUM;")
        conn.execute("ANALYZE;")


if __name__ == "__main__":
    initialize_database()
    print(f"Initialized SQLite database at: {DB_PATH}")
