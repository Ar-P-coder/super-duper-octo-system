
import json
import sqlite3

from .database_importer import (
    DATABASE_PATH,
    import_vocabulary_record,
    import_media_record
)


def inspect_metadata_record(record):
    """
    Inspect one Bridgeconn metadata record.

    This function does not download, import,
    or modify any dataset.
    """

    if not isinstance(record, dict):
        raise TypeError("Metadata record must be a dictionary.")

    print("\nBRIDGECONN METADATA INSPECTION")
    print("------------------------------")

    print("Top-level fields:")

    for key, value in record.items():
        print(f"\nField: {key}")
        print("Data type:", type(value).__name__)

        if isinstance(value, dict):
            print("Nested fields:", list(value.keys()))

        elif isinstance(value, list):
            print("Number of items:", len(value))

            if value:
                print("First item type:", type(value[0]).__name__)

        elif isinstance(value, str):
            print("Value:", value[:150])

        else:
            print("Value:", value)


def convert_bridgeconn_record(record):
    """
    Convert Bridgeconn metadata into SignConnect format.

    The English transcript identifies one isolated sign.
    This function does not insert anything into SQLite.
    """

    if not isinstance(record, dict):
        raise TypeError("Record must be a dictionary.")

    transcript = record.get("transcript")

    if not isinstance(transcript, dict):
        raise ValueError("Transcript must be a dictionary.")

    original_label = transcript.get("text")

    if original_label is None:
        return None

    if not isinstance(original_label, str):
        raise ValueError("Transcript text must be a string.")

    original_label = original_label.strip()

    if not original_label:
        return None

    return {
        "original_label": original_label,
        "label": original_label,
        "meaning": None,
        "language": "ISL"
    }

def import_bridgeconn_record(
    record,
    dataset_source_id=1,
    database_path=None
):
    """
    Convert Bridgeconn metadata and pass it
    to the safe SignConnect database importer.
    """

    converted_record = convert_bridgeconn_record(record)

    if converted_record is None:
        return False, ["Bridgeconn record has no valid label."]

    return import_vocabulary_record(
    converted_record,
    dataset_source_id,
    database_path
)


def import_bridgeconn_batch(records, dataset_source_id=1):
    """
    Process multiple Bridgeconn metadata records.

    Each record passes through the existing adapter
    and permission-protected database importer.

    Individual results are recorded so that one failed
    record does not stop the remaining batch.
    """

    if not isinstance(records, (list, tuple)):
        raise TypeError(
            "Batch records must be a list or tuple."
        )

    summary = {
        "total": 0,
        "successful": 0,
        "skipped": 0,
        "failed": 0,
        "results": []
    }

    for index, record in enumerate(records, start=1):

        summary["total"] += 1

        try:
            success, messages = import_bridgeconn_record(
                record,
                dataset_source_id
            )

            if isinstance(messages, str):
                messages = [messages]
            elif not messages:
                messages = ["No details returned by importer."]

            message_text = " ".join(
                str(message) for message in messages
            )

            if success:
                status = "successful"
                summary["successful"] += 1

            elif "no valid label" in message_text.lower():
                status = "skipped"
                summary["skipped"] += 1

            else:
                status = "failed"
                summary["failed"] += 1

        except (TypeError, ValueError) as error:
            status = "skipped"
            messages = [str(error)]
            summary["skipped"] += 1

        except Exception as error:
            status = "failed"
            messages = [f"Unexpected error: {error}"]
            summary["failed"] += 1

        summary["results"].append({
            "record_number": index,
            "status": status,
            "messages": messages
        })

    return summary


def import_bridgeconn_media_batch(
    records,
    dataset_source_id=1,
    database_path=None
):
    """
    Import Bridgeconn vocabulary and corresponding video metadata.

    Vocabulary entries are imported first. Their database IDs
    are then used to associate the corresponding video records.

    The actual video files are not downloaded or copied.
    """

    if not isinstance(records, (list, tuple)):
        raise TypeError(
            "Batch records must be a list or tuple."
        )

    target_database = database_path or DATABASE_PATH

    summary = {
        "total": 0,
        "successful": 0,
        "skipped": 0,
        "failed": 0,
        "results": []
    }

    for index, record in enumerate(records, start=1):

        summary["total"] += 1

        try:
            # Step 1: Validate the Bridgeconn record.
            converted_record = convert_bridgeconn_record(record)

            if converted_record is None:
                status = "skipped"
                messages = ["Bridgeconn record has no valid label."]

            else:
                # Step 2: Check the video filename.
                filename = record.get("filename")

                if not isinstance(filename, str) or not filename.strip():
                    status = "skipped"
                    messages = ["Video filename is missing or invalid."]

                else:
                    # Step 3: Import or reuse the vocabulary entry.
                    success, messages = import_bridgeconn_record(
                        record,
                        dataset_source_id,
                        target_database
                    )

                    if not success:
                        status = "failed"

                    else:
                        # Step 4: Find the corresponding vocabulary ID.
                        connection = sqlite3.connect(target_database)

                        try:
                            vocabulary = connection.execute(
                                """
                                SELECT id
                                FROM sign_vocabulary
                                WHERE label = ? AND language = ?
                                """,
                                (
                                    converted_record["label"],
                                    converted_record["language"]
                                )
                            ).fetchone()

                        finally:
                            connection.close()

                        if vocabulary is None:
                            status = "failed"
                            messages = [
                                "Vocabulary entry could not be found."
                            ]

                        else:
                            vocabulary_id = vocabulary[0]

                            # Step 5: Import the corresponding video metadata.
                            media_record = {
                                "media_path": filename.strip(),
                                "media_type": "video"
                            }

                            media_success, media_messages = import_media_record(
                                media_record,
                                vocabulary_id,
                                dataset_source_id,
                                target_database
                            )

                            messages = list(messages) + list(media_messages)

                            if media_success:
                                status = "successful"
                            else:
                                status = "failed"

            # Step 6: Update the batch summary.
            summary[status] += 1

        except (TypeError, ValueError) as error:
            status = "skipped"
            messages = [str(error)]
            summary["skipped"] += 1

        except Exception as error:
            status = "failed"
            messages = [f"Unexpected error: {error}"]
            summary["failed"] += 1

        summary["results"].append({
            "record_number": index,
            "status": status,
            "messages": messages
        })

    return summary



if __name__ == "__main__":

    # TEST 1: Valid Bridgeconn metadata
    valid_record = {
        "filename": "example_video.mp4",
        "transcript": {
            "text": "rehoboam"
        }
    }

    print("TEST 1 - Valid metadata")

    result = convert_bridgeconn_record(valid_record)
    print(result)

    # TEST 2: Missing transcript text
    missing_text_record = {
        "filename": "example_video.mp4",
        "transcript": {}
    }

    print("\nTEST 2 - Missing transcript text")

    result = convert_bridgeconn_record(missing_text_record)
    print(result)

    # TEST 3: Invalid transcript format
    invalid_record = {
        "filename": "example_video.mp4",
        "transcript": "rehoboam"
    }

    print("\nTEST 3 - Invalid transcript format")

    try:
        result = convert_bridgeconn_record(invalid_record)
        print(result)
    except ValueError as error:
        print("Error:", error)

    # TEST 4: Empty transcript text
    empty_text_record = {
        "filename": "empty_video.mp4",
        "transcript": {
            "text": "   "
        }
    }

    print("\nTEST 4 - Empty transcript text")

    result = convert_bridgeconn_record(empty_text_record)
    print(result)

        # TEST 5: Database import with pending permission
    print("\nTEST 5 - Database import with pending permission")

    result = import_bridgeconn_record(
        valid_record,
        dataset_source_id=1
    )

    print("Import successful:", result[0])
    print("Message:", result[1])

    # TEST 6: Batch import with pending permission
    batch_records = [
        {
            "filename": "example1.mp4",
            "transcript": {"text": "rehoboam"}
        },
        {
            "filename": "example2.mp4",
            "transcript": {"text": ""}
        },
        {
            "filename": "example3.mp4",
            "transcript": {"text": "example"}
        }
    ]

    print("\nTEST 6 - Batch import with pending permission")

    summary = import_bridgeconn_batch(
        batch_records,
        dataset_source_id=1
    )

    print(summary)


    # TEST 7: Detailed batch import results

    batch_records = [
        {
            "filename": "example1.mp4",
            "transcript": {"text": "HELLO"}
        },
        {
            "filename": "example2.mp4",
            "transcript": {"text": ""}
        },
        {
            "filename": "example3.mp4",
            "transcript": {"text": "THANK YOU"}
        },
        {
            "filename": "example4.mp4",
            "transcript": None
        },
        {
            "filename": "example5.mp4",
            "transcript": {"text": "GOOD MORNING"}
        },
    ]

    print("\nTEST 7 - Detailed batch import results")

    summary = import_bridgeconn_batch(
        batch_records,
        dataset_source_id=1
    )

    print("Batch summary:")

    for key, value in summary.items():
        print(f"{key}: {value}")
