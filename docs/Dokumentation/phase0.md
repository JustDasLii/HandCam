# Phase 0 – Grundgerüst & Machbarkeit

Status: **abgeschlossen**

## Ziel der Phase

Laut Projektplan sollte in Phase 0 die Projektstruktur angelegt und geprüft werden, ob sich die physische Kamera flüssig auslesen und anzeigen lässt, inklusive einer Einschätzung, welche Auflösung/FPS realistisch ist.

## Was das Programm aktuell tut

Beim Start von `main.py` durchläuft das Programm folgenden Ablauf:

1. **Kamera-Erkennung:** Das Programm durchsucht die Kamera-Indizes `0` bis `9` (per DirectShow-Backend, `cv2.CAP_DSHOW`) und ermittelt, welche davon tatsächlich ein Bild liefern.
2. **Geräte-Namen auslesen:** Über `pygrabber` werden zusätzlich die echten Gerätenamen der DirectShow-Videogeräte ausgelesen (z. B. „Lenovo Performance RGB Camera“, „OBS Virtual Camera“), damit reale Kameras von virtuellen Kameras (OBS, CyberLink YouCam, etc.) unterschieden werden können.
3. **Kamera-Auswahl im Terminal:** Der Nutzer sieht eine nummerierte Liste aller gefundenen Kameras mit Name und nativer Auflösung und wählt per Zahleneingabe die gewünschte Kamera aus.
4. **Auflösungs-Auswahl:** Der Nutzer kann aus gängigen Auflösungen (640×480, 800×600, 1024×768, 1280×720, 1920×1080) wählen oder eine eigene Auflösung eingeben. Die native Auflösung der gewählten Kamera wird als empfohlene Option markiert. Bei leerer Eingabe wird die native Auflösung verwendet.
5. **FPS-Auswahl:** Ebenso wählbar aus gängigen Presets (15/24/30/60 FPS) oder einem eigenen Wert. Bei leerer Eingabe wird 30 FPS verwendet.
6. **Kamera öffnen:** Mit den gewählten Einstellungen wird die Kamera über `CameraSource` (Wrapper um `cv2.VideoCapture`) geöffnet:
   - Backend: DirectShow (`cv2.CAP_DSHOW`) – zuverlässiger unter Windows als der Default (MSMF), der bei manchen Treibern beim Öffnen hängen blieb.
   - Auflösung und FPS werden zuerst gesetzt.
   - **Danach** wird der MJPG-Codec erzwungen (`cv2.CAP_PROP_FOURCC`). Die Reihenfolge ist entscheidend: Wird MJPG *vor* der Auflösung gesetzt, wird es von manchen DirectShow-Treibern beim anschließenden Setzen der Auflösung wieder verworfen und die Kamera liefert stattdessen unkomprimiertes YUY2, was besonders bei höheren Auflösungen (z. B. 1920×1080) die USB-Bandbreite sprengt und die Framerate auf einstellige Werte einbrechen lässt.
   - Puffergröße wird auf `1` gesetzt (`cv2.CAP_PROP_BUFFERSIZE`), damit OpenCV keine alten Frames vorhält – das verhindert eine spürbare Verzögerung (ursprünglich ca. 1 Sekunde Lag) zwischen Kamerabild und Anzeige.
   - Die tatsächlich aktive Auflösung, FPS und der aktive Codec (FourCC, z. B. „MJPG“) werden im Terminal ausgegeben, um Abweichungen von der Anfrage sofort sichtbar zu machen.
7. **Live-Anzeige:** Das Kamerabild wird in einem Fenster angezeigt. Oben links wird die **live gemessene FPS** eingeblendet (gleitender Mittelwert, nicht nur eine Momentaufnahme), damit die tatsächliche Performance sichtbar ist – unabhängig davon, was die Kamera als FPS-Wert meldet.
8. **Beenden:** Mit Taste `q` (im Fenster fokussiert) wird die Anwendung sauber beendet, Kamera-Handle freigegeben und alle Fenster geschlossen.

## Projektstruktur (Stand Phase 0)

```
handeffekt-app/
├── capture/
│   ├── __init__.py
│   ├── camera_source.py   – Kamera-Wrapper (Öffnen, Lesen, Freigeben)
│   └── camera_utils.py    – Kamera-Erkennung, Geräte-Namen, Terminal-Auswahl (Kamera/Auflösung/FPS)
├── tracking/               – vorbereitet für Phase 1 (Handtracking)
├── effects/                – vorbereitet für Phase 3 (Plugin-System)
├── output/                 – vorbereitet für Phase 7 (virtuelle Kamera)
├── gui/                    – vorbereitet für Phase 5/6 (Control Panel, Preview)
├── config/
│   └── default_config.json
├── docs/
│   ├── handeffekt-app-plan.md
│   └── Dokumentation/
│       └── phase0.md      – dieses Dokument
├── main.py                 – Einstiegspunkt, aktuell: Kameratest mit Auswahl-Dialogen
├── requirements.txt
└── README.md
```

## Erkenntnisse / gelöste Probleme

- **MSMF-Backend hängt:** Der Windows-Standard-Videobackend blockierte beim Öffnen der Kamera ohne Fehlermeldung. Fix: explizit `cv2.CAP_DSHOW` verwenden.
- **Kein GUI-Fenster:** Falls parallel `opencv-python-headless` installiert ist, zeigt `cv2.imshow` nichts an. Wichtig: nur `opencv-python` installiert halten.
- **1 Sekunde Verzögerung:** Verursacht durch OpenCVs internen Frame-Puffer. Fix: `cv2.CAP_PROP_BUFFERSIZE` auf `1`.
- **Ruckeln bei ca. 10 FPS:** Verursacht durch eine erzwungene Auflösung (1280×720), die über der nativen Auflösung der Testkamera (640×480) lag, kombiniert mit einem nicht greifenden MJPG-Request.
- **MJPG wurde ignoriert (Codec blieb YUY2):** Die Reihenfolge der `cap.set(...)`-Aufrufe war entscheidend. Erst Auflösung/FPS setzen, danach den Codec erzwingen.
- **Ergebnis nach den Fixes:** Stabile 30 FPS ohne merkliche Verzögerung, sowohl bei nativer Auflösung (640×480) als auch bei 1920×1080.

## Offene Punkte für spätere Phasen

- Die Auflösungs-/FPS-Presets sind aktuell fest im Code hinterlegt (`COMMON_RESOLUTIONS`, `COMMON_FPS_OPTIONS` in `camera_utils.py`) und nicht dynamisch aus den tatsächlich unterstützten Kameramodi ausgelesen.
- Konfiguration (zuletzt gewählte Kamera/Auflösung/FPS) wird noch nicht persistiert – aktuell muss bei jedem Start neu ausgewählt werden (siehe `config/default_config.json`, wird noch nicht genutzt).
- Die Terminal-Auswahl ist ein Übergangslösung für die Testphase; perspektivisch soll das ins Control Panel (Phase 5) wandern.
