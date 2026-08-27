"""
Effekt-Plugin (Phase 3): Weichzeichner/Milchglas-Effekt innerhalb
einer Polygon-Fläche.
"""

import cv2

from effects.base import EffectPlugin
from effects.polygon_utils import polygon_mask


class BlurEffect(EffectPlugin):
    name = "Weichzeichner"

    #: Stärke des Weichzeichners (muss ungerade sein)
    kernel_size = 25

    def apply(self, frame, polygon_points):
        mask = polygon_mask(frame, polygon_points)
        if not mask.any():
            return frame

        blurred = cv2.GaussianBlur(frame, (self.kernel_size, self.kernel_size), 0)
        mask_bool = mask.astype(bool)
        frame[mask_bool] = blurred[mask_bool]
        return frame
