"""
Einstiegspunkt der Handeffekt-App.

Aktueller Stand: Phase 2 - Erster Effekt (2D-Fläche zwischen beiden Händen).
Zeigt Kamerabild inkl. erkanntem Hand-Skelett, gestreckten Fingern pro
Hand und, sobald an beiden Händen der Zeigefinger gestreckt ist
(Mittel-, Ring- und kleiner Finger eingeklappt), eine invertierte
Fläche zwischen Daumen- und Zeigefinger-Spitze beider Hände (4 Punkte
insgesamt). Der Daumen wird dabei nicht auf seinen Zustand geprüft
(unzuverlässig, siehe Phase 1), sondern grundsätzlich als aktiv
behandelt und nur seine Spitzenposition verwendet. Wird in späteren
Phasen um Plugin-System, 3D-Modus, Output und GUI erweitert.
"""

from capture.camera_source import CameraSource
from capture.camera_utils import (
    prompt_camera_selection,
    prompt_resolution_selection,
    prompt_fps_selection,
)
from tracking.hand_tracker import HandTracker
from tracking.finger_state import get_finger_states, count_extended, format_finger_states
from effects.polygon_utils import order_points_convex
from effects.invert_effect import apply_invert_in_polygon
import cv2
import time

THUMB_TIP = 4
INDEX_TIP = 8


def _is_2d_mode_pose(finger_states: dict) -> bool:
    """
    Prüft, ob eine Hand die geforderte Geste für den 2D-Effekt zeigt:
    Zeigefinger gestreckt, Mittel-, Ring- und kleiner Finger
    eingeklappt. Der Daumen wird bewusst NICHT geprüft (Zustand
    unzuverlässig ermittelbar, siehe Phase 1) und gilt grundsätzlich
    als aktiv – nur seine Spitzenposition fließt in den Effekt ein.
    """
    return (
        finger_states["index"]
        and not finger_states["middle"]
        and not finger_states["ring"]
        and not finger_states["pinky"]
    )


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

            height_px, width_px = frame.shape[:2]

            # Fingerzustände pro erkannter Hand berechnen, anzeigen und
            # gleichzeitig prüfen, ob die 2D-Effekt-Geste erfüllt ist.
            y_offset = 60
            qualifying_tips = []  # Fingerspitzen (Pixelkoordinaten) aus Händen mit passender Geste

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

                if _is_2d_mode_pose(finger_states):
                    thumb_tip = hand_landmarks[THUMB_TIP]
                    index_tip = hand_landmarks[INDEX_TIP]
                    qualifying_tips.append((int(thumb_tip.x * width_px), int(thumb_tip.y * height_px)))
                    qualifying_tips.append((int(index_tip.x * width_px), int(index_tip.y * height_px)))

            # 2D-Effekt nur, wenn BEIDE Hände die Geste zeigen (also 2 Hände x 2 Spitzen = 4 Punkte)
            if len(qualifying_tips) == 4:
                ordered_points = order_points_convex(qualifying_tips)
                apply_invert_in_polygon(frame, ordered_points)

                cv2.putText(
                    frame, "2D-Effekt aktiv", (10, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2,
                )

            cv2.putText(
                frame,
                f"{measured_fps:.1f} FPS",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.0,
                (0, 255, 0),
                2,
            )

            cv2.imshow("Handeffekt-App (Phase 2)", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        tracker.close()
        cam.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
