
import cv2
import mediapipe as mp


class HandDetector:
    def __init__(
        self,
        static_image_mode=False,
        max_num_hands=2,
        detection_confidence=0.7,
        tracking_confidence=0.7
    ):
        # Load MediaPipe Hands
        self.mp_hands = mp.solutions.hands

        # Configure the hand detection model
        self.hands = self.mp_hands.Hands(
            static_image_mode=static_image_mode,
            max_num_hands=max_num_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence
        )

        # Drawing utilities for hand landmarks
        self.mp_draw = mp.solutions.drawing_utils

        # Hand landmark connection lines
        self.hand_connections = self.mp_hands.HAND_CONNECTIONS

    def detect_hands(self, frame, draw=True):
        # Convert BGR image to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Process the frame
        results = self.hands.process(rgb_frame)

        detected_hands = []

        # Check whether any hands were detected
        if results.multi_hand_landmarks:

            for hand_landmarks, handedness in zip(
                results.multi_hand_landmarks,
                results.multi_handedness
            ):

                # Store all 21 landmark coordinates
                landmarks = []

                for landmark in hand_landmarks.landmark:
                    landmarks.append({
                        "x": landmark.x,
                        "y": landmark.y,
                        "z": landmark.z
                    })

                # Store hand information
                detected_hands.append({
                    "label": handedness.classification[0].label,
                    "confidence": handedness.classification[0].score,
                    "landmarks": landmarks
                })

                # Draw landmarks on the frame
                if draw:
                    self.mp_draw.draw_landmarks(
                        frame,
                        hand_landmarks,
                        self.hand_connections
                    )

        return frame, detected_hands

    def close(self):
        # Release MediaPipe resources
        self.hands.close()
