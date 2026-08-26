"""
Capture-Modul (Phase 0)
Liest die physische Kamera per OpenCV aus.
"""

import cv2


class CameraSource:
    """Einfacher Wrapper um cv2.VideoCapture."""

    def __init__(self, device_index: int = 0, width: int = 1280, height: int = 720, fps: int = 30):
        print(f"[CameraSource] Öffne Kamera Index {device_index} über DirectShow ...")
        # Unter Windows hängt der Default-Backend (MSMF) bei manchen Kameras/Treibern.
        # CAP_DSHOW ist meist zuverlässiger und öffnet schneller.
        self.cap = cv2.VideoCapture(device_index, cv2.CAP_DSHOW)

        if not self.cap.isOpened():
            raise RuntimeError(f"Konnte Kamera mit Index {device_index} nicht öffnen.")

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self.cap.set(cv2.CAP_PROP_FPS, fps)

        # MJPG-Codec erzwingen: MUSS nach der Auflösung gesetzt werden, sonst
        # wird der Wert von manchen DirectShow-Treibern beim Setzen der
        # Auflösung wieder verworfen (Reihenfolge ist entscheidend).
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))

        # Puffergröße auf 1 setzen: verhindert, dass OpenCV mehrere alte Frames
        # vorhält und dadurch das Bild spürbar verzögert (Sekunden-Lag).
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        actual_w = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_h = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        actual_fps = self.cap.get(cv2.CAP_PROP_FPS)

        fourcc_int = int(self.cap.get(cv2.CAP_PROP_FOURCC))
        fourcc_str = "".join([chr((fourcc_int >> 8 * i) & 0xFF) for i in range(4)])

        print(f"[CameraSource] Kamera erfolgreich geöffnet: {actual_w}x{actual_h} @ {actual_fps:.1f} FPS (angefragt), Codec: {fourcc_str}")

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
