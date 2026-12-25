
import json
from pathlib import Path

from vision.preprocessing import normalize_hand_landmarks


def preprocess_sequence(input_path, output_path):
    """
    Load a recorded sequence, normalize every detected
    hand in every frame, and save the processed sequence.
    """

    # Load the original sequence
    with open(input_path, "r", encoding="utf-8") as file:
        sequence = json.load(file)

    processed_frames = []

    # Process each frame
    for frame in sequence["frames"]:

        processed_hands = []

        # Process each detected hand
        for hand in frame["hands"]:

            normalized_landmarks = normalize_hand_landmarks(
                hand["landmarks"]
            )

            processed_hands.append({
                "hand_label": hand["hand_label"],
                "detection_confidence": hand["detection_confidence"],
                "landmarks": normalized_landmarks
            })

        # Preserve frame information
        processed_frames.append({
            "frame_number": frame["frame_number"],
            "timestamp": frame["timestamp"],
            "number_of_hands": len(processed_hands),
            "hands": processed_hands
        })

    # Create the processed sequence
    processed_sequence = {
        "label": sequence["label"],
        "recording_started": sequence["recording_started"],
        "recording_finished": sequence["recording_finished"],
        "total_frames": len(processed_frames),
        "preprocessing": {
            "method": "wrist_relative_scale_normalization",
            "landmarks_per_hand": 21
        },
        "frames": processed_frames
    }

    # Create the output directory if necessary
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    # Save processed data separately
    with output_file.open("w", encoding="utf-8") as file:
        json.dump(processed_sequence, file, indent=4)

    return processed_sequence, output_file
