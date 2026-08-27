"""
Effekt-Plugin (Phase 3, urspr. Phase 2): Farb-Invertierung innerhalb
einer Polygon-Fläche.
"""

import cv2

from effects.base import EffectPlugin
from effects.polygon_utils import polygon_mask


class InvertEffect(EffectPlugin):
    name = "Invertierung"

    def apply(self, frame, polygon_points):
        mask = polygon_mask(frame, polygon_points)
        if not mask.any():
            return frame

        inverted = cv2.bitwise_not(frame)
        mask_bool = mask.astype(bool)
        frame[mask_bool] = inverted[mask_bool]
        return frame
