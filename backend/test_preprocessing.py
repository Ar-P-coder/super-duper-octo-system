
import json

from vision.preprocessing import normalize_hand_landmarks


# Load the previously recorded webcam sequence
file_path = (
    "backend/data/landmarks/"
    "webcam_sequence_20261220_212634.json"
)

with open(file_path, "r", encoding="utf-8") as file:
    sequence = json.load(file)


# Get the first frame
first_frame = sequence["frames"][0]

# Get the first detected hand
first_hand = first_frame["hands"][0]

# Extract original landmarks
original_landmarks = first_hand["landmarks"]

# Normalize landmarks
normalized_landmarks = normalize_hand_landmarks(
    original_landmarks
)


# Display results
print("Preprocessing successful!")
print("Original landmarks:", len(original_landmarks))
print("Normalized landmarks:", len(normalized_landmarks))
print("Original wrist:", original_landmarks[0])
print("Normalized wrist:", normalized_landmarks[0])
print("First normalized point:", normalized_landmarks[1])
