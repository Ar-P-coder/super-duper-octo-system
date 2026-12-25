
from db import get_connection


def initialize_database():

    connection = get_connection()
    cursor = connection.cursor()

    # 1. Store verified sign vocabulary
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sign_vocabulary (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            label TEXT NOT NULL,
            language TEXT DEFAULT 'ISL',
            meaning TEXT,
            verified INTEGER DEFAULT 0
        )
    """)

    # 2. Record dataset sources and licences
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dataset_sources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dataset_name TEXT NOT NULL,
            source_url TEXT,
            licence TEXT,
            permission_status TEXT DEFAULT 'pending'
        )
    """)

    # 3. Store references to sign media
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sign_media (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vocabulary_id INTEGER,
            media_path TEXT NOT NULL,
            media_type TEXT,
            FOREIGN KEY (vocabulary_id)
                REFERENCES sign_vocabulary(id)
        )
    """)

    # 4. Store user corrections
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS correction_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original_prediction TEXT NOT NULL,
            corrected_prediction TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 5. Store communication packs
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS context_packs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pack_name TEXT NOT NULL UNIQUE,
            description TEXT
        )
    """)

    connection.commit()
    connection.close()

    print("SignConnect database initialized successfully!")


if __name__ == "__main__":
    initialize_database()
