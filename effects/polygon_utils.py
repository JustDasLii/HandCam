"""
Effekt-Modul (Phase 2)
Hilfsfunktionen zur Polygon-Berechnung aus Fingerspitzen-Punkten.
"""

import math


def order_points_convex(points):
    """
    Sortiert eine Liste von (x, y)-Punkten winkelbasiert um ihren
    gemeinsamen Mittelpunkt (Schwerpunkt). Dadurch entsteht garantiert
    ein sauberes, nicht selbst-überschneidendes Polygon, unabhängig
    davon, in welcher Reihenfolge die Punkte ursprünglich übergeben
    wurden (wichtig hier: Fingerspitzen aus zwei unabhängigen Händen,
    deren Positionen zueinander beliebig sein können).
    """
    if len(points) < 3:
        return points

    cx = sum(p[0] for p in points) / len(points)
    cy = sum(p[1] for p in points) / len(points)

    def angle_from_center(p):
        return math.atan2(p[1] - cy, p[0] - cx)

    return sorted(points, key=angle_from_center)
