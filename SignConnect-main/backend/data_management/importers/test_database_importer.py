
import sqlite3
from pathlib import Path

from database_importer import import_vocabulary_record, DATABASE_PATH


def get_vocabulary_count():
    connection = sqlite3.connect(DATABASE_PATH)
    count = connection.execute(
        "SELECT COUNT(*) FROM sign_vocabulary"
    ).fetchone()[0]
    connection.close()
    return count


print("SIGNCONNECT IMPORTER SAFETY TEST")
print("--------------------------------")

# Record the database count before testing.
before_count = get_vocabulary_count()

# TEST 1: Invalid record
invalid_record = {
    "original_label": "",
    "label": "TEST",
    "meaning": "Test meaning",
    "language": "ISL"
}

success, messages = import_vocabulary_record(
    invalid_record, 1
)

print("\nTEST 1 - Invalid record")
print("Success:", success)
print("Message:", messages)

# TEST 2: Valid record, but source permission is pending.
valid_record = {
    "original_label": "TEST_LABEL",
    "label": "TEST_LABEL",
    "meaning": "Temporary test record",
    "language": "ISL"
}

success, messages = import_vocabulary_record(
    valid_record, 1
)

print("\nTEST 2 - Pending dataset permission")
print("Success:", success)
print("Message:", messages)

# Check that neither test inserted vocabulary.
after_count = get_vocabulary_count()

print("\nDATABASE CHECK")
print("Before:", before_count)
print("After:", after_count)
print("Database unchanged:", before_count == after_count)
