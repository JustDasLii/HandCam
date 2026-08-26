"""
Einstiegspunkt der Handeffekt-App.

Aktueller Stand: Phase 1 - Handtracking isoliert.
Zeigt Kamerabild inkl. erkanntem Hand-Skelett und den aktuell
gestreckten Fingern pro Hand an. Wird in späteren Phasen um
Effekt-Engine, Output und GUI erweitert.
"""

from capture.camera_source import CameraSource
from capture.camera_utils import (
    prompt_camera_selection,
    prompt_resolution_selection,
    prompt_fps_selection,
)
from tracking.hand_tracker import HandTracker
from tracking.finger_state import get_finger_states, count_extended, format_finger_states
import cv2
import time


def main():
    device_index, native_w, native_h = prompt_camera_selection()
    width, height = prompt_resolution_selection(native_w, native_h)
    fps = prompt_fps_selection()

    cam = CameraSource(device_index=device_index, width=width, height=height, fps=fps)
    tracker = HandTracker(num_hands=2)

    prev_time = time.time()
    measured_fps = 0.0

    try:
        while True:
            ok, frame = cam.read()
            if not ok:
                print("Kein Frame erhalten, breche ab.")
                break

            # Live gemessene FPS berechnen (gleitender Wert, nicht nur Momentaufnahme)
            now = time.time()
            delta = now - prev_time
            prev_time = now
            if delta > 0:
                current_fps = 1.0 / delta
                measured_fps = measured_fps * 0.9 + current_fps * 0.1

            result = tracker.detect(frame)
            HandTracker.draw_landmarks(frame, result)

            # Fingerzustände pro erkannter Hand berechnen und anzeigen
            y_offset = 60
            for hand_landmarks, handedness in zip(result.hand_landmarks, result.handedness):
                finger_states = get_finger_states(hand_landmarks)
                label = handedness[0].category_name  # "Left" / "Right"
                extended_count = count_extended(finger_states)
                text = f"{label}: {format_finger_states(finger_states)} ({extended_count})"

                cv2.putText(
                    frame, text, (10, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2,
                )
                y_offset += 30

            cv2.putText(
                frame,
                f"{measured_fps:.1f} FPS",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.0,
                (0, 255, 0),
                2,
            )

            cv2.imshow("Handeffekt-App (Phase 1)", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        tracker.close()
        cam.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
