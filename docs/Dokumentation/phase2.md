# Phase 2 – Erster Effekt (2D-Fläche zwischen beiden Händen)

Status: **abgeschlossen**

## Ziel der Phase

Laut Projektplan sollte aus Fingerspitzen ein Polygon berechnet und der einfachste Effekt (Invertierung) als Machbarkeitsnachweis für die gesamte Kette (Finger erkennen → Fläche berechnen → Effekt anwenden → einblenden) umgesetzt werden.

## Abweichung vom ursprünglichen Plan

Der ursprüngliche Plan sah eine **4-Finger-Fläche einer einzelnen Hand** vor. In Absprache wurde das Konzept während der Umsetzung geändert:

**Finale Definition:** Der 2D-Effekt basiert auf **beiden Händen gleichzeitig**. Pro Hand wird geprüft, ob der **Zeigefinger gestreckt** ist (Mittel-, Ring- und kleiner Finger eingeklappt). Der Daumen wird dabei bewusst **nicht** auf seinen Zustand geprüft (siehe Phase 1: unzuverlässig ermittelbar), sondern gilt grundsätzlich als aktiv – nur seine Spitzenposition fließt in den Effekt ein.

Aus jeder Hand mit passender Geste werden zwei Punkte entnommen: **Daumen-Spitze und Zeigefinger-Spitze**. Zeigen beide Hände die Geste, ergeben sich 4 Punkte insgesamt (2 pro Hand), aus denen das Polygon aufgespannt wird.

## Was das Programm aktuell tut

1. **Gestenerkennung pro Hand:** `_is_2d_mode_pose()` in `main.py` prüft: Zeigefinger gestreckt, Mittel-/Ring-/kleiner Finger eingeklappt.
2. **Punkte sammeln:** Erfüllt eine Hand die Geste, werden Daumen-Spitze (Landmark 4) und Zeigefinger-Spitze (Landmark 8) in Pixelkoordinaten gesammelt.
3. **Aktivierung nur bei beiden Händen:** Der Effekt greift ausschließlich, wenn genau 4 Punkte vorliegen (beide Hände zeigen die Geste). Eine einzelne Hand reicht nicht.
4. **Polygon-Ordnung:** `effects/polygon_utils.py` → `order_points_convex()` sortiert die 4 Punkte winkelbasiert um ihren gemeinsamen Mittelpunkt. Dadurch entsteht immer ein sauberes, nicht selbst-überschneidendes Viereck, unabhängig davon, wie die beiden Hände zueinander positioniert sind.
5. **Effekt: Farb-Invertierung:** `effects/invert_effect.py` → `apply_invert_in_polygon()` erstellt per `cv2.fillPoly` eine Maske aus dem Polygon und invertiert die Bildfarben ausschließlich innerhalb dieser Fläche.
6. **Live-Anzeige:** Overlay zeigt weiterhin FPS und pro Hand die gestreckten Finger; zusätzlich erscheint „2D-Effekt aktiv“, sobald die Fläche gezeichnet wird.

## Projektstruktur (Stand Phase 2)

```
handeffekt-app/
├── capture/
├── tracking/
├── effects/
│   ├── __init__.py
│   ├── polygon_utils.py    – Punkte winkelbasiert zu sauberem Polygon ordnen
│   └── invert_effect.py    – Invertierung innerhalb einer Polygon-Maske
├── output/                 – vorbereitet für Phase 7 (virtuelle Kamera)
├── gui/                    – vorbereitet für Phase 5/6 (Control Panel, Preview)
├── config/
├── docs/
│   └── Dokumentation/
│       ├── phase0.md
│       ├── phase1.md
│       └── phase2.md      – dieses Dokument
├── main.py                 – Kamera + Handtracking + 2D-Effekt (Invertierung)
├── requirements.txt
└── README.md
```

## Noch kein Plugin-System

Wie im Plan vorgesehen, ist die Invertierung direkt in `main.py` bzw. `effects/invert_effect.py` eingebunden, noch ohne einheitliches Plugin-Interface. Das folgt in Phase 3, sobald weitere Effekte nachgerüstet werden.

## Offene Punkte für spätere Phasen

- **Keine Glättung/Hysterese:** Laut Test lief die Fläche bislang stabil genug, ohne dass Zittern/Flackern störte. Falls sich das bei intensiverem Testen (z. B. schnelle Bewegung, kurzzeitige Verdeckung einzelner Finger) doch bemerkbar macht, wird Glättung nachgerüstet – analog zur Daumen-Entscheidung „erst ohne, bei Bedarf nachrüsten“.
- Die Zwei-Hände-Bedingung bedeutet: Fällt eine Hand kurzzeitig aus dem Bild oder verliert die Geste (z. B. durch Verdeckung), verschwindet der Effekt sofort komplett. Das ist ein Kandidat für Hysterese in einer späteren Phase.
- Aktuell wird die Reihenfolge Daumen/Zeigefinger pro Hand nicht unterschieden (links vs. rechts) – für spätere symmetriebasierte Logik (Phase 4) muss diese Zuordnung eventuell expliziter werden.
