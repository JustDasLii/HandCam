"""
Einstiegspunkt der Handeffekt-App.

Aktueller Stand: Phase 0 - Grundgerüst.
Startet vorerst nur den rohen Kamera-Test.
Wird in späteren Phasen um Tracking, Effekt-Engine,
Output und GUI erweitert.
"""

from capture.camera_source import CameraSource
from capture.camera_utils import (
    prompt_camera_selection,
    prompt_resolution_selection,
    prompt_fps_selection,
)
import cv2
import time


def main():
    device_index, native_w, native_h = prompt_camera_selection()
    width, height = prompt_resolution_selection(native_w, native_h)
    fps = prompt_fps_selection()

    cam = CameraSource(device_index=device_index, width=width, height=height, fps=fps)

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

            cv2.putText(
                frame,
                f"{measured_fps:.1f} FPS",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.0,
                (0, 255, 0),
                2,
            )

            cv2.imshow("Handeffekt-App (Phase 0)", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        cam.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
