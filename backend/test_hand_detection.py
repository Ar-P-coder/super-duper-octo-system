
import cv2
from vision.hand_detector import HandDetector
from datetime import datetime
from vision.landmark_utils import (
    create_landmark_record,
    save_landmark_record
)


def main():
    # Initialise the hand detector
    detector = HandDetector(
        max_num_hands=2,
        detection_confidence=0.7,
        tracking_confidence=0.7
    )

    # Open the default webcam
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Error: Could not access webcam.")
        detector.close()
        return

    print("Webcam started. Press Q to quit.")

    try:
        while True:
            success, frame = camera.read()

            if not success:
                print("Could not read camera frame.")
                break

            # Mirror the camera preview
            frame = cv2.flip(frame, 1)

            # Detect hands and extract landmarks
            frame, detected_hands = detector.detect_hands(frame)
            # Display extracted landmark information
            for hand in detected_hands:
                cv2.putText(
                    frame,
                    f"{hand['label']}: {len(hand['landmarks'])} points",
                    (10, 70),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 0),
                    2
                )

            # Display the number of detected hands
            cv2.putText(
                frame,
                f"Hands detected: {len(detected_hands)}",
                (10, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

            # Display the camera window
            cv2.putText(
                frame,
                "Press S to save landmarks | Q to quit",
                (10, 110),
                cv2.FONT_HERSHEY_SIMPLEX,
                 0.6,
                (255, 255, 255),
                2
            )
            cv2.imshow("SignConnect - Hand Detection", frame)

            
            key = cv2.waitKey(1) & 0xFF

            # Save landmark coordinates when S is pressed
            if key == ord("s"):

                if detected_hands:

                    record = create_landmark_record(
                        detected_hands,
                        label="UNLABELLED_TEST"
                    )

                    filename = (
                        "test_" +
                        datetime.now().strftime("%Y%m%d_%H%M%S") +
                        ".json"
                    )

                    saved_path = save_landmark_record(
                        record,
                        filename
                    )

                    print("Landmark data saved:", saved_path)

                else:
                    print("No hand detected. Try again.")

            # Exit when Q is pressed
            if key == ord("q"):
                break

    finally:
        camera.release()
        detector.close()
        cv2.destroyAllWindows()
        print("Webcam and detector closed.")


if __name__ == "__main__":
    main()
