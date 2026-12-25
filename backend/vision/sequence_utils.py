
from datetime import datetime, timezone
import json
from pathlib import Path


class LandmarkSequenceRecorder:

    def __init__(self, label="UNLABELLED_TEST"):
        # Store the sample label
        self.label = label

        # Store captured frames
        self.frames = []

        # Record when sequence recording starts
        self.start_time = datetime.now(timezone.utc).isoformat()

    def add_frame(self, detected_hands):
        """
        Add one frame of detected hand landmarks
        to the current sequence.
        """

        hands_data = []

        for hand in detected_hands:
            hands_data.append({
                "hand_label": hand["label"],
                "detection_confidence": hand["confidence"],
                "landmarks": hand["landmarks"]
            })

        frame_record = {
            "frame_number": len(self.frames) + 1,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "number_of_hands": len(hands_data),
            "hands": hands_data
        }

        self.frames.append(frame_record)

    def get_record(self):
        """
        Return the complete sequence as a dictionary.
        """

        return {
            "label": self.label,
            "recording_started": self.start_time,
            "recording_finished": datetime.now(timezone.utc).isoformat(),
            "total_frames": len(self.frames),
            "frames": self.frames
        }

    def save(self, filename="landmark_sequence.json"):
        """
        Save the complete sequence as a JSON file.
        """

        project_root = Path(__file__).resolve().parents[2]

        output_folder = (
            project_root / "backend" / "data" / "landmarks"
        )

        output_folder.mkdir(parents=True, exist_ok=True)

        output_path = output_folder / filename

        with output_path.open("w", encoding="utf-8") as file:
            json.dump(self.get_record(), file, indent=4)

        return output_path
