"""
Effekt-Modul (Phase 3)
Zentrale Registry aller verfügbaren Effekt-Plugins. main.py greift
ausschließlich hierüber auf Effekte zu, statt sie einzeln zu
importieren – neue Effekte müssen nur hier ergänzt werden.
"""

from effects.invert_effect import InvertEffect
from effects.blur_effect import BlurEffect
from effects.pixelate_effect import PixelateEffect
from effects.sobel_effect import SobelEffect

# Reihenfolge bestimmt gleichzeitig die Zuordnung zu den Zifferntasten
# im Kamerafenster (1 = erster Eintrag, 2 = zweiter, ...).
AVAILABLE_EFFECTS = [
    InvertEffect(),
    BlurEffect(),
    PixelateEffect(),
    SobelEffect(),
]


def get_effect_by_index(index: int):
    """Gibt das Effekt-Plugin an Position 'index' (0-basiert) zurück, oder None."""
    if 0 <= index < len(AVAILABLE_EFFECTS):
        return AVAILABLE_EFFECTS[index]
    return None
