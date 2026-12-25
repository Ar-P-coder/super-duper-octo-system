
def validate_vocabulary_record(record):
    """
    Check whether a vocabulary record has the required structure.

    This function validates data only.
    It does not insert anything into the database.
    """

    errors = []

    # Check that the record is a dictionary.
    if not isinstance(record, dict):
        return False, ["Record must be a dictionary."]

    # Check the required original label.
    original_label = record.get("original_label")

    if not isinstance(original_label, str) or not original_label.strip():
        errors.append("Original label is missing or invalid.")

    # Check the standard SignConnect label.
    label = record.get("label")

    if not isinstance(label, str) or not label.strip():
        errors.append("SignConnect label is missing or invalid.")

    # Check the meaning, if provided.
    meaning = record.get("meaning")

    if meaning is not None and not isinstance(meaning, str):
        errors.append("Meaning must be text or None.")

    # Check the language.
    language = record.get("language", "ISL")

    if not isinstance(language, str) or not language.strip():
        errors.append("Language is missing or invalid.")

    if errors:
        return False, errors

    return True, []

def validate_media_record(record):
    """
    Validate media information before database insertion.
    """

    errors = []

    if not isinstance(record, dict):
        return False, ["Media record must be a dictionary."]

    media_path = record.get("media_path")

    if not isinstance(media_path, str) or not media_path.strip():
        errors.append("Media path is missing or invalid.")

    media_type = record.get("media_type")

    if media_type not in ("video", "image"):
        errors.append("Media type must be video or image.")

    if errors:
        return False, errors

    return True, []

if __name__ == "__main__":

    # Test 1: Valid record
    valid_record = {
        "original_label": "example_label",
        "label": "EXAMPLE",
        "meaning": "Example meaning",
        "language": "ISL"
    }

    is_valid, errors = validate_vocabulary_record(valid_record)

    print("TEST 1 - Valid record")
    print("Valid:", is_valid)
    print("Errors:", errors)

    # Test 2: Missing original label
    invalid_record = {
        "original_label": "",
        "label": "EXAMPLE",
        "meaning": "Example meaning",
        "language": "ISL"
    }

    is_valid, errors = validate_vocabulary_record(invalid_record)

    print("\nTEST 2 - Missing original label")
    print("Valid:", is_valid)
    print("Errors:", errors)

    # Test 3: Incorrect meaning type
    invalid_record = {
        "original_label": "example_label",
        "label": "EXAMPLE",
        "meaning": 123,
        "language": "ISL"
    }

    is_valid, errors = validate_vocabulary_record(invalid_record)

    print("\nTEST 3 - Incorrect meaning type")
    print("Valid:", is_valid)
    print("Errors:", errors)

    # TEST 4: Valid video record
    valid_media = {
        "media_path": "videos/hello.mp4",
        "media_type": "video"
    }

    is_valid, errors = validate_media_record(valid_media)

    print("\nTEST 4 - Valid video record")
    print("Valid:", is_valid)
    print("Errors:", errors)

    # TEST 5: Missing media path
    invalid_media = {
        "media_path": "",
        "media_type": "video"
    }

    is_valid, errors = validate_media_record(invalid_media)

    print("\nTEST 5 - Missing media path")
    print("Valid:", is_valid)
    print("Errors:", errors)

    # TEST 6: Invalid media type
    invalid_media = {
        "media_path": "videos/hello.mp4",
        "media_type": "audio"
    }

    is_valid, errors = validate_media_record(invalid_media)

    print("\nTEST 6 - Invalid media type")
    print("Valid:", is_valid)
    print("Errors:", errors)

    # TEST 7: Non-dictionary input
    is_valid, errors = validate_media_record(None)

    print("\nTEST 7 - Invalid record format")
    print("Valid:", is_valid)
    print("Errors:", errors)
