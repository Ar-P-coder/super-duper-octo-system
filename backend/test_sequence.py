
from vision.sequence_utils import LandmarkSequenceRecorder


# Create sample landmark data for testing
sample_landmarks = []

for i in range(21):
    sample_landmarks.append({
        "x": 0.1 + i * 0.01,
        "y": 0.2 + i * 0.01,
        "z": 0.0
    })


# Simulate one detected hand
sample_hand = {
    "label": "Right",
    "confidence": 0.98,
    "landmarks": sample_landmarks
}


# Initialise the recorder
recorder = LandmarkSequenceRecorder(
    label="UNLABELLED_TEST"
)


# Add five simulated frames
for i in range(5):
    recorder.add_frame([sample_hand])


# Save the sequence
saved_path = recorder.save(
    filename="test_sequence.json"
)


# Display test information
record = recorder.get_record()

print("Sequence saved successfully!")
print("Total frames:", record["total_frames"])
print("Hands in first frame:", record["frames"][0]["number_of_hands"])
print(
    "Landmarks in first frame:",
    len(record["frames"][0]["hands"][0]["landmarks"])
)
print("Saved location:", saved_path)
