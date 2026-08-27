"""
Effekt-Plugin (Phase 3): Sobel-Kantenfilter innerhalb einer
Polygon-Fläche – "Röntgenbild"-Optik.
"""

import cv2
import numpy as np

from effects.base import EffectPlugin
from effects.polygon_utils import polygon_mask


class SobelEffect(EffectPlugin):
    name = "Sobel-Kanten"

    def apply(self, frame, polygon_points):
        mask = polygon_mask(frame, polygon_points)
        if not mask.any():
            return frame

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        sobel_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        sobel_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        sobel = np.sqrt(sobel_x**2 + sobel_y**2)
        sobel = np.clip(sobel, 0, 255).astype(np.uint8)
        sobel_bgr = cv2.cvtColor(sobel, cv2.COLOR_GRAY2BGR)

        mask_bool = mask.astype(bool)
        frame[mask_bool] = sobel_bgr[mask_bool]
        return frame
