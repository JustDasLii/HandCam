# Handeffekt-App

Python-Anwendung: Kamera-Input → Handtracking → Effekte → virtuelle Kamera-Ausgabe.

Siehe `docs/handeffekt-app-plan.md` für den vollständigen Projektplan (Architektur,
Effekt-Ideen, Ablaufplan mit Phasen) und `docs/Dokumentation/` für die
Dokumentation des aktuellen Umsetzungsstands je Phase.

## Setup

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Beim allerersten Start wird automatisch das MediaPipe-HandLandmarker-Modell
heruntergeladen (nach `tracking/models/`, ca. wenige MB, nicht im Repo
versioniert).

## Start (aktueller Stand: Phase 3)

```
python main.py
```

Ablauf beim Start:
1. Terminal listet verfügbare Kameras (mit Gerätenamen) auf – per Zahl auswählen
2. Terminal fragt Auflösung ab (native Auflösung der Kamera empfohlen, Enter für native)
3. Terminal fragt FPS ab (Enter für 30 FPS)
4. Kamerafenster öffnet sich mit Live-Tracking

**Bedienung im Kamerafenster:**
- Zeigefinger an **beiden Händen** ausstrecken (Mittel-, Ring- und kleiner
  Finger eingeklappt), um die Effekt-Fläche zwischen Daumen- und
  Zeigefinger-Spitze beider Hände zu aktivieren
- Zifferntasten `1`–`4` wechseln den aktiven Effekt zur Laufzeit:
  `1` Invertierung, `2` Weichzeichner, `3` Pixelate, `4` Sobel-Kanten
- `q` beendet die Anwendung

**Wichtig:** Gute, gleichmäßige Belichtung ist für stabiles Handtracking
notwendig (siehe `docs/Dokumentation/phase1.md`).

## Projektstruktur

- `capture/` – Kamera-Input, Geräte-/Auflösungs-/FPS-Auswahl (OpenCV)
- `tracking/` – Handtracking (MediaPipe HandLandmarker), Fingerzustand-Logik
- `effects/` – Effekt-Plugin-System (Interface, Registry, Effekte)
- `output/` – Virtuelle Kamera-Ausgabe (pyvirtualcam) – noch nicht umgesetzt (Phase 7)
- `gui/` – Control Panel & Preview-Fenster – noch nicht umgesetzt (Phase 5/6)
- `config/` – Konfigurationsdateien
- `docs/` – Projektplan sowie Phasen-Dokumentation

## Umsetzungsstand

| Phase | Inhalt | Status |
|---|---|---|
| 0 | Grundgerüst & Kamera-Test | ✅ abgeschlossen |
| 1 | Handtracking isoliert | ✅ abgeschlossen |
| 2 | Erster Effekt (2D-Fläche) | ✅ abgeschlossen |
| 3 | Effekt-Engine als Plugin-System | ✅ abgeschlossen |
| 4 | Symmetrische Mehr-Finger-Erkennung & 3D | ⏳ offen |
| 5 | Control Panel | ⏳ offen |
| 6 | Preview-Fenster | ⏳ offen |
| 7 | Virtuelle Kamera-Ausgabe | ⏳ offen |
| 8 | Politur & Performance | ⏳ offen |

Details je Phase: siehe `docs/Dokumentation/phaseX.md`.

## Bekannte Design-Entscheidungen (Abweichungen vom ursprünglichen Plan)

- **Kein Daumen-Tracking:** Der Daumen wird nicht auf seinen Zustand
  (gestreckt/eingeklappt) geprüft, da er sich anatomisch anders faltet als
  die übrigen vier Finger und die Erkennung dadurch unzuverlässig war.
  Details: `docs/Dokumentation/phase1.md`.
- **2D-Effekt-Geste:** Statt einer 4-Finger-Fläche einer einzelnen Hand wird
  die Fläche aus Daumen- und Zeigefinger-Spitze **beider Hände** gemeinsam
  aufgespannt (4 Punkte). Details: `docs/Dokumentation/phase2.md`.
