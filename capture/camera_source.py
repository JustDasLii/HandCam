"""
Capture-Modul (Phase 0)
Liest die physische Kamera per OpenCV aus.
"""

import cv2


class CameraSource:
    """Einfacher Wrapper um cv2.VideoCapture."""

    def __init__(self, device_index: int = 0, width: int = 1280, height: int = 720, fps: int = 30):
        self.cap = cv2.VideoCapture(device_index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self.cap.set(cv2.CAP_PROP_FPS, fps)

        if not self.cap.isOpened():
            raise RuntimeError(f"Konnte Kamera mit Index {device_index} nicht öffnen.")

    def read(self):
        """Liest ein Frame. Gibt (ok: bool, frame: np.ndarray|None) zurück."""
        ok, frame = self.cap.read()
        return ok, frame

    def release(self):
        self.cap.release()


if __name__ == "__main__":
    # Phase 0 - Test: Kamera öffnen, rohes Bild anzeigen
    cam = CameraSource()
    try:
        while True:
            ok, frame = cam.read()
            if not ok:
                print("Kein Frame erhalten, breche ab.")
                break

            cv2.imshow("Kamera - Rohbild (Phase 0 Test)", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        cam.release()
        cv2.destroyAllWindows()
