
import sqlite3
from pathlib import Path


# Locate the isolated test database.
DATABASE_PATH = Path(__file__).resolve().parent / "test_import.db"

# Remove the previous test database if it exists.
if DATABASE_PATH.exists():
    DATABASE_PATH.unlink()

# Create a fresh test database.
connection = sqlite3.connect(DATABASE_PATH)

connection.execute("PRAGMA foreign_keys = ON")

connection.executescript("""
CREATE TABLE dataset_sources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_name TEXT NOT NULL,
    source_url TEXT,
    licence TEXT,
    permission_status TEXT DEFAULT 'pending'
);

CREATE TABLE sign_vocabulary (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    label TEXT NOT NULL,
    language TEXT DEFAULT 'ISL',
    meaning TEXT,
    verified INTEGER DEFAULT 0
);

CREATE TABLE vocabulary_sources (
    vocabulary_id INTEGER NOT NULL,
    dataset_source_id INTEGER NOT NULL,
    original_label TEXT NOT NULL,
    source_meaning TEXT,

    PRIMARY KEY (
        vocabulary_id,
        dataset_source_id,
        original_label
    ),

    FOREIGN KEY (vocabulary_id)
        REFERENCES sign_vocabulary(id),

    FOREIGN KEY (dataset_source_id)
        REFERENCES dataset_sources(id)


);
CREATE TABLE sign_media (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vocabulary_id INTEGER,
    media_path TEXT NOT NULL,
    media_type TEXT,
    dataset_source_id INTEGER,

    FOREIGN KEY (vocabulary_id)
        REFERENCES sign_vocabulary(id),

    FOREIGN KEY (dataset_source_id)
        REFERENCES dataset_sources(id)
);

""")

# Add an approved dummy source.
connection.execute(
    """
    INSERT INTO dataset_sources
    (dataset_name, permission_status)
    VALUES (?, ?)
    """,
    ("TEST DATASET", "approved")
)

connection.commit()

print("Test database created successfully!")
print("Database location:", DATABASE_PATH)
print(
    "Test source:",
    connection.execute(
        "SELECT * FROM dataset_sources"
    ).fetchall()
)

connection.close()
