"""
Tracking-Modul (Phase 1)
Logik: pro Finger bestimmen, ob er gestreckt oder eingeklappt ist.

Der Daumen wird bewusst NICHT berücksichtigt: Er faltet sich anders als
die anderen vier Finger (seitlich über die Handfläche statt Richtung
Handgelenk), wodurch er eine eigene, winkelbasierte Erkennung mit
separat zu justierendem Schwellenwert benötigt hätte. Das stand in
keinem guten Verhältnis zum Nutzen – die App arbeitet daher nur mit
Zeige-, Mittel-, Ring- und kleinem Finger (max. 4 pro Hand).

Ansatz: Die 2D-Distanz (x/y, ohne z – MediaPipes z-Koordinate ist laut
Projektplan nur relativ/ungenau) von der Fingerspitze zum Handgelenk
wird mit der Distanz des Grundgelenks (MCP) zum Handgelenk verglichen.
Ist die Spitze deutlich weiter vom Handgelenk entfernt als das
Grundgelenk, gilt der Finger als gestreckt. Funktioniert gut, weil
sich diese vier Finger beim Einklappen Richtung Handgelenk/Handfläche
einrollen.
"""

import math

# Landmark-Indizes pro Finger: (MCP/Grundgelenk, Fingerspitze)
FINGER_LANDMARKS = {
    "index": (5, 8),
    "middle": (9, 12),
    "ring": (13, 16),
    "pinky": (17, 20),
}

WRIST_INDEX = 0

# Schwellenwert: Spitze muss mindestens EXTENDED_RATIO mal so weit vom
# Handgelenk entfernt sein wie das Grundgelenk, damit der Finger als
# gestreckt gilt.
EXTENDED_RATIO = 1.15


def _distance_2d(a, b) -> float:
    return math.hypot(a.x - b.x, a.y - b.y)


def get_finger_states(hand_landmarks) -> dict:
    """
    Berechnet für eine Hand (Liste von 21 Landmarks), welche der vier
    Finger (ohne Daumen) gestreckt sind.
    Gibt ein Dict zurück: {"index": bool, "middle": bool, "ring": bool, "pinky": bool}
    """
    wrist = hand_landmarks[WRIST_INDEX]
    states = {}

    for finger_name, (mcp_idx, tip_idx) in FINGER_LANDMARKS.items():
        mcp = hand_landmarks[mcp_idx]
        tip = hand_landmarks[tip_idx]

        dist_mcp = _distance_2d(wrist, mcp)
        dist_tip = _distance_2d(wrist, tip)

        states[finger_name] = dist_tip > dist_mcp * EXTENDED_RATIO

    return states


def count_extended(finger_states: dict) -> int:
    """Zählt, wie viele Finger aktuell als gestreckt gelten."""
    return sum(1 for extended in finger_states.values() if extended)


def format_finger_states(finger_states: dict) -> str:
    """Kurzform für die Terminal-/Bildschirm-Anzeige, z. B. 'I M' für Index+Mittelfinger."""
    abbreviations = {
        "index": "I",
        "middle": "M",
        "ring": "R",
        "pinky": "P",
    }
    extended = [abbreviations[name] for name, state in finger_states.items() if state]
    return " ".join(extended) if extended else "-"
