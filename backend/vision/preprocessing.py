
import math


def normalize_hand_landmarks(landmarks):
    """
    Normalize 21 hand landmarks using the wrist
    as the origin and hand size as the scale.
    """

    # Check that exactly 21 landmarks are provided
    if len(landmarks) != 21:
        raise ValueError(
            "A hand must contain exactly 21 landmarks."
        )

    # Use landmark 0 (wrist) as the origin
    wrist = landmarks[0]

    wrist_x = wrist["x"]
    wrist_y = wrist["y"]
    wrist_z = wrist["z"]

    # Store wrist-relative coordinates
    relative_landmarks = []

    for point in landmarks:

        relative_x = point["x"] - wrist_x
        relative_y = point["y"] - wrist_y
        relative_z = point["z"] - wrist_z

        relative_landmarks.append({
            "x": relative_x,
            "y": relative_y,
            "z": relative_z
        })

    # Calculate the scale using the maximum
    # 3D distance from the wrist
    distances = []

    for point in relative_landmarks:

        distance = math.sqrt(
            point["x"] ** 2 +
            point["y"] ** 2 +
            point["z"] ** 2
        )

        distances.append(distance)

    scale = max(distances)

    # Prevent division by zero
    if scale == 0:
        raise ValueError(
            "Cannot normalize landmarks with zero scale."
        )

    # Divide all coordinates by the hand scale
    normalized_landmarks = []

    for point in relative_landmarks:

        normalized_landmarks.append({
            "x": point["x"] / scale,
            "y": point["y"] / scale,
            "z": point["z"] / scale
        })

    return normalized_landmarks
