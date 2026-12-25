
import json
import math


# Path to processed sequence
file_path = (
    "backend/data/processed/"
    "normalized_sequence.json"
)


# Load processed data
with open(file_path, "r", encoding="utf-8") as file:
    sequence = json.load(file)


# Validation counters
total_frames = len(sequence["frames"])
total_hands = 0
valid_hands = 0
invalid_hands = 0
invalid_coordinates = 0
invalid_wrists = 0


# Check every frame
for frame in sequence["frames"]:

    for hand in frame["hands"]:

        total_hands += 1

        landmarks = hand["landmarks"]

        # Check landmark count
        if len(landmarks) != 21:
            invalid_hands += 1
            continue

        # Check coordinate values
        coordinates_valid = True

        for point in landmarks:

            for axis in ("x", "y", "z"):

                value = point[axis]

                if not isinstance(value, (int, float)):
                    coordinates_valid = False
                    break

                if not math.isfinite(value):
                    coordinates_valid = False
                    break

            if not coordinates_valid:
                break

        if not coordinates_valid:
            invalid_coordinates += 1
            continue

        # Check normalized wrist
        wrist = landmarks[0]

        if not all(
            math.isclose(wrist[axis], 0.0, abs_tol=1e-9)
            for axis in ("x", "y", "z")
        ):
            invalid_wrists += 1
            continue

        valid_hands += 1


# Display validation results
print("DATASET VALIDATION RESULTS")
print("--------------------------")
print("Total frames:", total_frames)
print("Total detected hands:", total_hands)
print("Valid hands:", valid_hands)
print("Invalid landmark counts:", invalid_hands)
print("Invalid coordinate sets:", invalid_coordinates)
print("Invalid wrist origins:", invalid_wrists)

if (
    total_frames > 0
    and valid_hands == total_hands
    and invalid_hands == 0
    and invalid_coordinates == 0
    and invalid_wrists == 0
):
    print("RESULT: ALL CHECKS PASSED!")

else:
    print("RESULT: SOME CHECKS FAILED.")
