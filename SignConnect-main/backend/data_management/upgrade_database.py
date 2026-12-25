
import sqlite3
from pathlib import Path

# Locate the project and database.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT / "backend" / "database" / "signconnect.db"
)


def upgrade_database():

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        # Check whether the media source column already exists.
        columns = connection.execute(
            "PRAGMA table_info(sign_media)"
        ).fetchall()

        column_names = [column[1] for column in columns]

        if "dataset_source_id" not in column_names:
            connection.execute("""
                ALTER TABLE sign_media
                ADD COLUMN dataset_source_id INTEGER
                REFERENCES dataset_sources(id)
            """)

            print("Added dataset_source_id to sign_media.")

        else:
            print("Media source column already exists.")

        # Link vocabulary entries with their original datasets.
        connection.execute("""
            CREATE TABLE IF NOT EXISTS vocabulary_sources (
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
            )
        """)

        # Improve source lookup performance.
        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_sign_media_dataset_source
            ON sign_media(dataset_source_id)
        """)

        connection.commit()

        print("Database upgrade completed successfully!")

    except sqlite3.Error as error:
        connection.rollback()
        print("Database upgrade failed:", error)
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    upgrade_database()
