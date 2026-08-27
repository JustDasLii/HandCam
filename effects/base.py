"""
Effekt-Modul (Phase 3)
Gemeinsames Plugin-Interface: jeder Effekt bekommt Frame + Punkte
(Fingerspitzen-Koordinaten, die die Fläche definieren) und liefert
das bearbeitete Frame zurück.
"""

from abc import ABC, abstractmethod


class EffectPlugin(ABC):
    """Basisklasse für alle Effekt-Plugins."""

    #: Anzeigename des Effekts, z. B. für das Overlay im Kamerafenster
    name: str = "Unbenannter Effekt"

    @abstractmethod
    def apply(self, frame, polygon_points):
        """
        Wendet den Effekt innerhalb der durch 'polygon_points'
        (Liste von (x, y)-Tupeln in Pixelkoordinaten) aufgespannten
        Fläche auf 'frame' an. Gibt das bearbeitete Frame zurück.
        """
        raise NotImplementedError
