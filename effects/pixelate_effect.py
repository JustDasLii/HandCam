"""
Effekt-Plugin (Phase 3): Pixelate-Effekt innerhalb einer Polygon-Fläche.
Bild wird runterskaliert und wieder hochskaliert, um den
Verpixelungs-Look zu erzeugen.
"""

import cv2

from effects.base import EffectPlugin
from effects.polygon_utils import polygon_mask


class PixelateEffect(EffectPlugin):
    name = "Pixelate"

    #: Anzahl "Blöcke" pro Achse; kleiner = grober/pixeliger
    block_count = 20

    def apply(self, frame, polygon_points):
        mask = polygon_mask(frame, polygon_points)
        if not mask.any():
            return frame

        height, width = frame.shape[:2]
        small = cv2.resize(
            frame,
            (self.block_count, self.block_count),
            interpolation=cv2.INTER_LINEAR,
        )
        pixelated = cv2.resize(small, (width, height), interpolation=cv2.INTER_NEAREST)

        mask_bool = mask.astype(bool)
        frame[mask_bool] = pixelated[mask_bool]
        return frame
