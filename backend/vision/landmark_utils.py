
from datetime import datetime, timezone
import json
from pathlib import Path


def create_landmark_record(detected_hands, label="UNLABELLED_TEST"):
    """
    Convert detected hand landmarks into a structured data record.
    """

    hands_data = []

    for hand in detected_hands:
        hands_data.append({
            "hand_label": hand["label"],
            "detection_confidence": hand["confidence"],
            "landmarks": hand["landmarks"]
        })

    record = {
        "label": label,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "number_of_hands": len(hands_data),
        "hands": hands_data
    }

    return record


def save_landmark_record(record, filename="sample_landmarks.json"):
    """
    Save a landmark record inside backend/data/landmarks.
    """

    project_root = Path(__file__).resolve().parents[2]

    output_folder = (
        project_root / "backend" / "data" / "landmarks"
    )

    output_folder.mkdir(parents=True, exist_ok=True)

    output_path = output_folder / filename

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(record, file, indent=4)

    return output_path
