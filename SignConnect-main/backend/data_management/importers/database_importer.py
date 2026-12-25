
import sqlite3
from pathlib import Path
from .common import (
    validate_vocabulary_record,
    validate_media_record
)


# Locate the SignConnect database.
PROJECT_ROOT = Path(__file__).resolve().parents[2].parent

DATABASE_PATH = (
    PROJECT_ROOT / "backend" / "database" / "signconnect.db"
)


def import_vocabulary_record(record, dataset_source_id, database_path=None):
    """
    Validate and import one vocabulary record.

    Only sources with approved permission status can be imported.
    Existing vocabulary entries are reused when their label
    and language match exactly.

    A custom database path can be supplied for isolated testing.
    """

    is_valid, errors = validate_vocabulary_record(record)

    if not is_valid:
        return False, errors

    # Use the supplied database path for testing,
    # otherwise use the actual SignConnect database.
    target_database = database_path or DATABASE_PATH

    connection = sqlite3.connect(target_database)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        # Confirm that the dataset source exists and is approved.
        source = connection.execute(
            """
            SELECT permission_status
            FROM dataset_sources
            WHERE id = ?
            """,
            (dataset_source_id,)
        ).fetchone()

        if source is None:
            return False, ["Dataset source does not exist."]

        if source[0] != "approved":
            return False, [
                "Dataset permission is not approved. Import blocked."
            ]

        label = record["label"].strip()
        language = record.get("language", "ISL").strip()
        original_label = record["original_label"].strip()
        meaning = record.get("meaning")

        # Look for an exact existing vocabulary entry.
        vocabulary = connection.execute(
            """
            SELECT id
            FROM sign_vocabulary
            WHERE label = ? AND language = ?
            """,
            (label, language)
        ).fetchone()

        if vocabulary:
            vocabulary_id = vocabulary[0]
            vocabulary_created = False

        else:
            cursor = connection.execute(
                """
                INSERT INTO sign_vocabulary
                (label, language, meaning, verified)
                VALUES (?, ?, ?, 0)
                """,
                (label, language, meaning)
            )

            vocabulary_id = cursor.lastrowid
            vocabulary_created = True

        # Preserve the original label and source association.
        connection.execute(
            """
            INSERT OR IGNORE INTO vocabulary_sources
            (vocabulary_id, dataset_source_id,
             original_label, source_meaning)
            VALUES (?, ?, ?, ?)
            """,
            (
                vocabulary_id,
                dataset_source_id,
                original_label,
                meaning
            )
        )

        connection.commit()

        if vocabulary_created:
            return True, [
                f"New vocabulary entry created: {vocabulary_id}"
            ]

        return True, [
            f"Existing vocabulary entry reused: {vocabulary_id}"
        ]

    except sqlite3.Error as error:
        connection.rollback()
        return False, [f"Database error: {error}"]

    finally:
        connection.close()


def import_media_record(
    record,
    vocabulary_id,
    dataset_source_id,
    database_path=None
):
    """
    Validate and import one media record.

    Media can only be imported from approved dataset sources
    and must be linked to an existing vocabulary entry.

    Duplicate media records are reused.
    """

    is_valid, errors = validate_media_record(record)

    if not is_valid:
        return False, errors

    target_database = database_path or DATABASE_PATH

    connection = sqlite3.connect(target_database)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        # Check whether the dataset source exists and is approved.
        source = connection.execute(
            """
            SELECT permission_status
            FROM dataset_sources
            WHERE id = ?
            """,
            (dataset_source_id,)
        ).fetchone()

        if source is None:
            return False, ["Dataset source does not exist."]

        if source[0] != "approved":
            return False, [
                "Dataset permission is not approved. Import blocked."
            ]

        # Check whether the vocabulary entry exists.
        vocabulary = connection.execute(
            """
            SELECT id
            FROM sign_vocabulary
            WHERE id = ?
            """,
            (vocabulary_id,)
        ).fetchone()

        if vocabulary is None:
            return False, ["Vocabulary entry does not exist."]

        # Check whether this media record already exists.
        existing_media = connection.execute(
            """
            SELECT id
            FROM sign_media
            WHERE vocabulary_id = ?
              AND media_path = ?
              AND media_type = ?
              AND dataset_source_id = ?
            """,
            (
                vocabulary_id,
                record["media_path"].strip(),
                record["media_type"],
                dataset_source_id
            )
        ).fetchone()

        if existing_media:
            return True, [
                f"Existing media record reused: {existing_media[0]}"
            ]

        # Insert the new media record.
        connection.execute(
            """
            INSERT INTO sign_media
            (vocabulary_id, media_path, media_type, dataset_source_id)
            VALUES (?, ?, ?, ?)
            """,
            (
                vocabulary_id,
                record["media_path"].strip(),
                record["media_type"],
                dataset_source_id
            )
        )

        connection.commit()

        return True, ["Media record imported successfully."]

    except sqlite3.Error as error:
        connection.rollback()
        return False, [f"Database error: {error}"]

    finally:
        connection.close()
