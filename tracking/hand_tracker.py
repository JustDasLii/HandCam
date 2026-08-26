"""
Tracking-Modul (Phase 1)
Kapselt MediaPipe HandLandmarker: lädt bei Bedarf das Modell herunter,
erkennt Hände in einem Frame und zeichnet das Hand-Skelett zur Kontrolle ein.
"""

import os
import urllib.request

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/latest/hand_landmarker.task"
)
MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")
MODEL_PATH = os.path.join(MODEL_DIR, "hand_landmarker.task")

# Verbindungen zwischen Landmarks für das Skelett-Zeichnen (Index-Paare)
HAND_CONNECTIONS = [
    # Daumen
    (0, 1), (1, 2), (2, 3), (3, 4),
    # Zeigefinger
    (0, 5), (5, 6), (6, 7), (7, 8),
    # Mittelfinger
    (0, 9), (9, 10), (10, 11), (11, 12),
    # Ringfinger
    (0, 13), (13, 14), (14, 15), (15, 16),
    # Kleiner Finger
    (0, 17), (17, 18), (18, 19), (19, 20),
    # Handfläche verbinden
    (5, 9), (9, 13), (13, 17),
]


def _ensure_model_downloaded():
    """Lädt das HandLandmarker-Modell herunter, falls es noch nicht existiert."""
    if os.path.exists(MODEL_PATH):
        return

    os.makedirs(MODEL_DIR, exist_ok=True)
    print(f"[HandTracker] Lade HandLandmarker-Modell herunter nach {MODEL_PATH} ...")
    urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
    print("[HandTracker] Modell-Download abgeschlossen.")


class HandTracker:
    """Wrapper um MediaPipe HandLandmarker (Video-Modus)."""

    def __init__(self, num_hands: int = 2, min_detection_confidence: float = 0.5):
        _ensure_model_downloaded()

        base_options = mp_python.BaseOptions(model_asset_path=MODEL_PATH)
        options = mp_vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=mp_vision.RunningMode.VIDEO,
            num_hands=num_hands,
            min_hand_detection_confidence=min_detection_confidence,
            min_hand_presence_confidence=min_detection_confidence,
            min_tracking_confidence=min_detection_confidence,
        )
        self.detector = mp_vision.HandLandmarker.create_from_options(options)
        self._frame_count = 0

    def detect(self, frame_bgr):
        """
        Erkennt Hände im gegebenen BGR-Frame (OpenCV-Format).
        Gibt das rohe MediaPipe-Ergebnis zurück (result.hand_landmarks,
        result.handedness).
        """
        rgb_frame = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        # Video-Modus verlangt einen monoton steigenden Zeitstempel in ms.
        self._frame_count += 1
        timestamp_ms = self._frame_count * 33  # ~30 FPS Annahme, muss nur monoton steigen

        return self.detector.detect_for_video(mp_image, timestamp_ms)

    @staticmethod
    def draw_landmarks(frame_bgr, result):
        """Zeichnet Landmarks + Skelett-Linien für jede erkannte Hand ins Frame."""
        height, width = frame_bgr.shape[:2]

        for hand_landmarks in result.hand_landmarks:
            points = [(int(lm.x * width), int(lm.y * height)) for lm in hand_landmarks]

            for start_idx, end_idx in HAND_CONNECTIONS:
                cv2.line(frame_bgr, points[start_idx], points[end_idx], (0, 255, 0), 2)

            for point in points:
                cv2.circle(frame_bgr, point, 4, (0, 0, 255), -1)

        return frame_bgr

    def close(self):
        self.detector.close()
