# Handeffekt-App

Python-Anwendung: Kamera-Input → Handtracking → Effekte → virtuelle Kamera-Ausgabe.

Siehe `handeffekt-app-plan.md` für den vollständigen Projektplan (Architektur,
Effekt-Ideen, Ablaufplan mit Phasen).

## Setup

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Start (aktueller Stand: Phase 0)

```
python main.py
```

Drücke `q` im Kamerafenster zum Beenden.

## Projektstruktur

- `capture/` – Kamera-Input (OpenCV)
- `tracking/` – Handtracking (MediaPipe)
- `effects/` – Effekt-Plugins
- `output/` – Virtuelle Kamera-Ausgabe (pyvirtualcam)
- `gui/` – Control Panel & Preview-Fenster
- `config/` – Konfigurationsdateien
