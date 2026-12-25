
import sys
from pathlib import Path
import sqlite3

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.data_management.importers.database_importer import (
    import_vocabulary_record,
    import_media_record
)

from backend.data_management.importers.bridgeconn_adapter import (
    import_bridgeconn_media_batch
)

DATABASE_PATH = (
    Path(__file__).resolve().parent / "test_import.db"
)


record = {
    "original_label": "HELLO",
    "label": "HELLO",
    "meaning": "A greeting",
    "language": "ISL"
}


# TEST 1: First dataset import.
print("TEST 1 - First dataset import")

success, messages = import_vocabulary_record(
    record,
    dataset_source_id=1,
    database_path=DATABASE_PATH
)

print("Import successful:", success)
print("Message:", messages)


# TEST 2: Same dataset duplicate import.
print("\nTEST 2 - Duplicate import")

success, messages = import_vocabulary_record(
    record,
    dataset_source_id=1,
    database_path=DATABASE_PATH
)

print("Import successful:", success)
print("Message:", messages)


# Register a second dummy dataset source.
connection = sqlite3.connect(DATABASE_PATH)

connection.execute(
    """
    INSERT INTO dataset_sources
    (dataset_name, permission_status)
    VALUES (?, ?)
    """,
    ("SECOND TEST DATASET", "approved")
)

connection.commit()
connection.close()


# TEST 3: Same vocabulary from another dataset.
print("\nTEST 3 - Second dataset import")

success, messages = import_vocabulary_record(
    record,
    dataset_source_id=2,
    database_path=DATABASE_PATH
)

print("Import successful:", success)
print("Message:", messages)


# TEST 4: Verify database records.
connection = sqlite3.connect(DATABASE_PATH)

print(
    "\nTotal vocabulary entries:",
    connection.execute(
        "SELECT COUNT(*) FROM sign_vocabulary"
    ).fetchone()[0]
)

print(
    "Total source associations:",
    connection.execute(
        "SELECT COUNT(*) FROM vocabulary_sources"
    ).fetchone()[0]
)

print(
    "All source associations:",
    connection.execute(
        "SELECT * FROM vocabulary_sources"
    ).fetchall()
)

# TEST 5: Same label with a different language.
print("\nTEST 5 - Same label, different language")

hindi_record = {
    "original_label": "HELLO",
    "label": "HELLO",
    "meaning": "A greeting",
    "language": "Hindi"
}

success, messages = import_vocabulary_record(
    hindi_record,
    dataset_source_id=1,
    database_path=DATABASE_PATH
)

print("Import successful:", success)
print("Message:", messages)


# Verify vocabulary count.
connection = sqlite3.connect(DATABASE_PATH)

print(
    "Total vocabulary entries after language test:",
    connection.execute(
        "SELECT COUNT(*) FROM sign_vocabulary"
    ).fetchone()[0]
)

print(
    "All vocabulary entries:",
    connection.execute(
        "SELECT id, label, language FROM sign_vocabulary"
    ).fetchall()
)

connection.close()

# TEST 6: Transaction rollback after database error.
print("\nTEST 6 - Transaction rollback")

# Create a trigger that deliberately blocks source associations.
connection = sqlite3.connect(DATABASE_PATH)

connection.execute(
    """
    CREATE TRIGGER block_test_source_insert
    BEFORE INSERT ON vocabulary_sources
    BEGIN
        SELECT RAISE(ABORT, 'Simulated database failure');
    END;
    """
)

connection.commit()
connection.close()


rollback_record = {
    "original_label": "ROLLBACK_TEST",
    "label": "ROLLBACK_TEST",
    "meaning": "Testing transaction safety",
    "language": "ISL"
}

success, messages = import_vocabulary_record(
    rollback_record,
    dataset_source_id=1,
    database_path=DATABASE_PATH
)

print("Import successful:", success)
print("Message:", messages)


# Remove the test trigger.
connection = sqlite3.connect(DATABASE_PATH)

connection.execute(
    "DROP TRIGGER block_test_source_insert"
)

connection.commit()


# Verify that neither database record remains.
vocabulary_count = connection.execute(
    """
    SELECT COUNT(*)
    FROM sign_vocabulary
    WHERE label = 'ROLLBACK_TEST'
    """
).fetchone()[0]

association_count = connection.execute(
    """
    SELECT COUNT(*)
    FROM vocabulary_sources
    WHERE original_label = 'ROLLBACK_TEST'
    """
).fetchone()[0]

print("Rollback test vocabulary count:", vocabulary_count)
print("Rollback test association count:", association_count)

connection.close()

# TEST 7: Import media for an existing vocabulary entry.
print("\nTEST 7 - Media import")

media_record = {
    "media_path": "videos/hello.mp4",
    "media_type": "video"
}

success, messages = import_media_record(
    media_record,
    vocabulary_id=1,
    dataset_source_id=1,
    database_path=DATABASE_PATH
)

print("Media import successful:", success)
print("Message:", messages)

# Verify the media record.
connection = sqlite3.connect(DATABASE_PATH)

print(
    "Saved media:",
    connection.execute(
        "SELECT * FROM sign_media"
    ).fetchall()
)

connection.close()

# TEST 8: Reject invalid media record.
print("\nTEST 8 - Invalid media record")

invalid_media = {
    "media_path": "",
    "media_type": "video"
}

success, messages = import_media_record(
    invalid_media,
    vocabulary_id=1,
    dataset_source_id=1,
    database_path=DATABASE_PATH
)

print("Media import successful:", success)
print("Message:", messages)

# TEST 9: Duplicate media import.
print("\nTEST 9 - Duplicate media import")

success, messages = import_media_record(
    media_record,
    vocabulary_id=1,
    dataset_source_id=1,
    database_path=DATABASE_PATH
)

print("Media import successful:", success)
print("Message:", messages)

# Verify duplicate media was not inserted.
connection = sqlite3.connect(DATABASE_PATH)

media_count = connection.execute(
    """
    SELECT COUNT(*)
    FROM sign_media
    WHERE vocabulary_id = 1
      AND media_path = 'videos/hello.mp4'
      AND media_type = 'video'
      AND dataset_source_id = 1
    """
).fetchone()[0]

print("Matching media records:", media_count)

connection.close()


# TEST 10: Bridgeconn batch vocabulary and media import.
print("\nTEST 10 - Bridgeconn batch media import")

bridgeconn_records = [
    {
        "filename": "videos/hello_batch.mp4",
        "transcript": {
            "text": "HELLO"
        }
    },
    {
        "filename": "videos/thank_you.mp4",
        "transcript": {
            "text": "THANK YOU"
        }
    }
]

summary = import_bridgeconn_media_batch(
    bridgeconn_records,
    dataset_source_id=1,
    database_path=DATABASE_PATH
)

print("Batch summary:")

for key, value in summary.items():
    print(f"{key}: {value}")


# Verify vocabulary and media relationships.
connection = sqlite3.connect(DATABASE_PATH)

print("\nVocabulary and media relationships:")

relationships = connection.execute(
    """
    SELECT
        sign_vocabulary.label,
        sign_vocabulary.id,
        sign_media.media_path
    FROM sign_vocabulary
    JOIN sign_media
        ON sign_vocabulary.id = sign_media.vocabulary_id
    WHERE sign_media.dataset_source_id = 1
    ORDER BY sign_vocabulary.id
    """
).fetchall()

for relationship in relationships:
    print(relationship)

connection.close()
