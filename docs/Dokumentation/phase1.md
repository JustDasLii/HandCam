# Phase 1 – Handtracking isoliert

Status: **abgeschlossen**

## Ziel der Phase

Laut Projektplan sollte MediaPipe eingebunden, die Landmarks zur Kontrolle eingezeichnet und eine Logik "gestreckt vs. eingeklappt" pro Finger implementiert werden. Test: Live-Anzeige, welche Finger erkannt werden, verschiedene Handhaltungen/Lichtverhältnisse durchspielen, Schwellenwerte justieren.

## Was das Programm aktuell tut

Aufbauend auf Phase 0 (Kamera-Auswahl, Auflösung, FPS) läuft jetzt zusätzlich pro Frame:

1. **Handerkennung via MediaPipe HandLandmarker:** `tracking/hand_tracker.py` kapselt die MediaPipe Tasks API im Video-Modus, erkennt bis zu 2 Hände gleichzeitig und liefert pro Hand 21 Landmarks (x/y/z, normiert) sowie die Handedness (Links/Rechts).
2. **Automatischer Modell-Download:** Das benötigte `hand_landmarker.task`-Modell wird beim allerersten Start automatisch nach `tracking/models/` heruntergeladen, falls es noch nicht vorhanden ist. Danach kein erneuter Download nötig.
3. **Skelett-Visualisierung:** `HandTracker.draw_landmarks()` zeichnet für jede erkannte Hand die 21 Punkte sowie Verbindungslinien zwischen den Fingergliedern und zur Handfläche direkt ins Kamerabild ein.
4. **Fingerzustand pro Hand:** `tracking/finger_state.py` berechnet für **Zeigefinger, Mittelfinger, Ringfinger und kleinen Finger**, ob sie aktuell gestreckt oder eingeklappt sind. Ansatz: 2D-Distanz (nur x/y, kein z) von der Fingerspitze zum Handgelenk wird mit der Distanz des Grundgelenks (MCP) zum Handgelenk verglichen – ist die Spitze deutlich weiter entfernt (Schwellenwert `EXTENDED_RATIO = 1.15`), gilt der Finger als gestreckt. Funktioniert zuverlässig, weil sich diese vier Finger beim Einklappen Richtung Handgelenk/Handfläche einrollen.
5. **Live-Overlay:** Im Kamerafenster wird pro erkannter Hand angezeigt: Handedness (Links/Rechts), welche der vier Finger gestreckt sind (Kürzel z. B. `I M`) sowie die Anzahl. Zusätzlich weiterhin die live gemessene FPS aus Phase 0.

## Wichtige Design-Entscheidung: Daumen ausgeschlossen

Der Daumen wird **bewusst nicht** in der Fingererkennung berücksichtigt.

**Grund:** Der Daumen faltet sich anatomisch anders als die anderen vier Finger – er krümmt sich seitlich über die Handfläche statt sich Richtung Handgelenk einzurollen. Die Distanz-Heuristik, die für die anderen vier Finger zuverlässig funktioniert, hat den Daumen fast durchgehend als "gestreckt" erkannt, auch wenn er eingeklappt war.

**Versuchter Fix:** Eine winkelbasierte Erkennung (Winkel am mittleren Gelenk MCP–IP–Spitze; nahe 180° = gestreckt) wurde implementiert und mehrfach nachjustiert (150° → 130° → 138° → 142°). Auch mit Anpassung blieb die Erkennung fummelig und nicht robust genug im Verhältnis zum Aufwand.

**Entscheidung:** Der Daumen wurde komplett aus der Fingererkennung entfernt. Die App arbeitet ab jetzt durchgehend mit **maximal 4 Fingern pro Hand** (Zeige-, Mittel-, Ring-, kleiner Finger).

**Auswirkung auf spätere Phasen:** Der Projektplan sah für den 3D-Modus (Phase 4) als Maximalfall "5+5 Finger = Fünfeck-Netz" vor. Ohne Daumen ist das neue Maximum **4+4 Finger = Viereck-Netz**. Die Polygon-Stufen aus Abschnitt 2 des Plans (2 = Linie, 3 = Dreieck, 4 = Viereck) bleiben gültig, die 5-Finger-Stufe entfällt ersatzlos.

## Wichtige Erkenntnis: Belichtung

**Gute, gleichmäßige Belichtung ist für stabiles Tracking notwendig.** Bei schlechten Lichtverhältnissen (zu dunkel, starke Gegenlichtsituation, ungleichmäßige Ausleuchtung) wird die Erkennungsqualität spürbar schlechter. Für den weiteren Testverlauf und den späteren Praxiseinsatz sollte auf ausreichende Beleuchtung geachtet werden – das war laut Plan (Abschnitt 5) ohnehin als Risikopunkt erwartet und bestätigt sich hiermit.

## Projektstruktur (Stand Phase 1)

```
handeffekt-app/
├── capture/
│   ├── __init__.py
│   ├── camera_source.py
│   └── camera_utils.py
├── tracking/
│   ├── __init__.py
│   ├── hand_tracker.py     – MediaPipe HandLandmarker Wrapper, Modell-Download, Skelett-Zeichnung
│   ├── finger_state.py     – Fingerzustand-Logik (4 Finger, ohne Daumen)
│   └── models/
│       └── hand_landmarker.task   – automatisch heruntergeladen, nicht versioniert
├── effects/                – vorbereitet für Phase 3 (Plugin-System)
├── output/                 – vorbereitet für Phase 7 (virtuelle Kamera)
├── gui/                    – vorbereitet für Phase 5/6 (Control Panel, Preview)
├── config/
│   └── default_config.json
├── docs/
│   ├── handeffekt-app-plan.md
│   └── Dokumentation/
│       ├── phase0.md
│       └── phase1.md      – dieses Dokument
├── main.py                 – Einstiegspunkt, aktuell: Kamera + Handtracking + Fingerzustand-Overlay
├── requirements.txt
└── README.md
```

## Offene Punkte für spätere Phasen

- Noch keine Glättung/Hysterese gegen Flackern bei kurzzeitiger Verdeckung – laut Plan für Phase 2/3 vorgesehen, aktuell aber nicht spürbar störend genug, um es vorzuziehen.
- Noch kein Verhalten für mehr als 2 Hände im Bild definiert (Plan Abschnitt 5) – aktuell erkennt `HandTracker` maximal 2 Hände (`num_hands=2`), es wird noch nicht geprüft, welche zwei Hände das ggf. sind, falls mehr im Bild wären.
- `tracking/models/hand_landmarker.task` sollte in `.gitignore` aufgenommen werden, falls noch nicht geschehen, da es automatisch heruntergeladen wird und nicht ins Repo gehört.
