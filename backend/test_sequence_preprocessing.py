
import json

from vision.sequence_preprocessing import preprocess_sequence


# Original webcam recording
input_file = (
    "backend/data/landmarks/"
    "webcam_sequence_20261220_212634.json"
)

# New processed recording
output_file = (
    "backend/data/processed/"
    "normalized_sequence.json"
)


# Run preprocessing
processed_sequence, saved_path = preprocess_sequence(
    input_file,
    output_file
)


# Display results
print("Sequence preprocessing successful!")
print("Total frames:", processed_sequence["total_frames"])

print(
    "First frame hands:",
    processed_sequence["frames"][0]["number_of_hands"]
)

print(
    "Normalized landmarks:",
    len(processed_sequence["frames"][0]["hands"][0]["landmarks"])
)

print(
    "Normalized wrist:",
    processed_sequence["frames"][0]["hands"][0]["landmarks"][0]
)

print("Saved location:", saved_path)
