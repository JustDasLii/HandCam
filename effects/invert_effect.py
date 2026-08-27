"""
Effekt-Modul (Phase 2)
Erster Effekt: Farb-Invertierung innerhalb einer Polygon-Fläche.

Noch kein Plugin-System (kommt in Phase 3) – bewusst direkt implementiert,
um zunächst die gesamte Kette (Finger erkennen -> Fläche berechnen ->
Effekt anwenden -> einblenden) als Machbarkeitsnachweis zu validieren.
"""

import cv2
import numpy as np


def apply_invert_in_polygon(frame, polygon_points):
    """
    Invertiert die Farben von 'frame' innerhalb des durch 'polygon_points'
    (Liste von (x, y)-Tupeln in Pixelkoordinaten) aufgespannten Bereichs.
    Gibt das modifizierte Frame zurück (frame wird in-place verändert).
    """
    if len(polygon_points) < 3:
        return frame

    mask = np.zeros(frame.shape[:2], dtype=np.uint8)
    polygon_array = np.array(polygon_points, dtype=np.int32)
    cv2.fillPoly(mask, [polygon_array], 255)

    inverted = cv2.bitwise_not(frame)

    # Nur innerhalb der Maske die invertierte Version übernehmen
    mask_bool = mask.astype(bool)
    frame[mask_bool] = inverted[mask_bool]

    return frame
