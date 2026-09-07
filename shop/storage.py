"""Opens the database and creates its tables."""
import sqlite3

from shop.config import DATABASE_FILE

TABLES = """
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, price REAL NOT NULL, stock INTEGER NOT NULL
);
"""


def connect(path: str = DATABASE_FILE) -> sqlite3.Connection:
    """Open the database, ready to use."""
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(TABLES)
    return db
