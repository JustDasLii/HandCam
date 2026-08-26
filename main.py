"""
Einstiegspunkt der Handeffekt-App.

Aktueller Stand: Phase 0 - Grundgerüst.
Startet vorerst nur den rohen Kamera-Test.
Wird in späteren Phasen um Tracking, Effekt-Engine,
Output und GUI erweitert.
"""

from capture.camera_source import CameraSource
import cv2


def main():
    cam = CameraSource()
    try:
        while True:
            ok, frame = cam.read()
            if not ok:
                print("Kein Frame erhalten, breche ab.")
                break

            cv2.imshow("Handeffekt-App (Phase 0)", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        cam.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
