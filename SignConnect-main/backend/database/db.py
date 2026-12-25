
import sqlite3
from pathlib import Path

# Find the main SignConnect project folder
BASE_DIR = Path(__file__).resolve().parents[2]

# Store the database inside backend/database
DATABASE_PATH = BASE_DIR / "backend" / "database" / "signconnect.db"


def get_connection():
    """Create and return a SQLite database connection."""

    connection = sqlite3.connect(DATABASE_PATH)

    # Return database rows in dictionary-like format
    connection.row_factory = sqlite3.Row

    return connection
