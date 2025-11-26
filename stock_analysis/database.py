import sqlite3
from contextlib import contextmanager
from typing import Iterator

from stock_analysis.config import DB_PATH, DATA_DIR

# Guarantee data directory is present for database files.
DATA_DIR.mkdir(parents=True, exist_ok=True)


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """
    Context manager that yields a SQLite connection.
    """
    conn = sqlite3.connect(DB_PATH)
    try:
        yield conn
    finally:
        conn.close()
