
import cv2
from datetime import datetime

from vision.hand_detector import HandDetector
from vision.sequence_utils import LandmarkSequenceRecorder


def main():

    # Initialise the hand detector
    detector = HandDetector(
        max_num_hands=2,
        detection_confidence=0.7,
        tracking_confidence=0.7
    )

    # Open the webcam
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Error: Could not access webcam.")
        detector.close()
        return

    recorder = None
    recording = False

    print("Webcam started successfully!")
    print("Press R to start recording.")
    print("Press S to stop and save recording.")
    print("Press Q to quit.")

    try:
        while True:

            success, frame = camera.read()

            if not success:
                print("Could not read camera frame.")
                break

            # Mirror the camera
            frame = cv2.flip(frame, 1)

            # Detect hands
            frame, detected_hands = detector.detect_hands(frame)

            # Show hand count
            cv2.putText(
                frame,
                f"Hands detected: {len(detected_hands)}",
                (10, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            # Save frames while recording
            if recording and detected_hands:
                recorder.add_frame(detected_hands)

            # Show recording status
            status = "RECORDING" if recording else "NOT RECORDING"

            cv2.putText(
                frame,
                status,
                (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255) if recording else (255, 255, 255),
                2
            )

            cv2.imshow("SignConnect - Sequence Recording", frame)

            key = cv2.waitKey(1) & 0xFF

            # Start recording
            if key == ord("r") and not recording:
                recorder = LandmarkSequenceRecorder(
                    label="UNLABELLED_TEST"
                )
                recording = True
                print("Recording started!")

            # Stop and save recording
            elif key == ord("s") and recording:

                recording = False

                if recorder.frames:

                    filename = (
                        "webcam_sequence_" +
                        datetime.now().strftime("%Y%m%d_%H%M%S") +
                        ".json"
                    )

                    saved_path = recorder.save(filename)

                    print("Recording saved successfully!")
                    print("Total frames:", len(recorder.frames))
                    print("Saved location:", saved_path)

                else:
                    print("No hand landmarks were captured.")

            # Quit
            elif key == ord("q"):
                break

    finally:
        camera.release()
        detector.close()
        cv2.destroyAllWindows()
        print("Webcam closed.")


if __name__ == "__main__":
    main()
