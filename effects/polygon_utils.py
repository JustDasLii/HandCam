"""
Effekt-Modul (Phase 2/3)
Hilfsfunktionen zur Polygon-Berechnung aus Fingerspitzen-Punkten.
"""

import math

import cv2
import numpy as np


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


def polygon_mask(frame, polygon_points):
    """
    Erzeugt eine binäre Maske (0/255, gleiche Höhe/Breite wie 'frame'),
    die den durch 'polygon_points' aufgespannten Bereich markiert.
    Von allen Effekt-Plugins gemeinsam genutzt.
    """
    mask = np.zeros(frame.shape[:2], dtype=np.uint8)
    if len(polygon_points) >= 3:
        polygon_array = np.array(polygon_points, dtype=np.int32)
        cv2.fillPoly(mask, [polygon_array], 255)
    return mask
