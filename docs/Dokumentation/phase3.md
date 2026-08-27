# Phase 3 – Effekt-Engine als Plugin-System

Status: **abgeschlossen**

## Ziel der Phase

Laut Projektplan sollte ein einheitliches Plugin-Interface (Frame + Punkte rein, bearbeitetes Frame raus) definiert und 2–3 weitere 2D-Effekte nachgerüstet werden, um das Interface zu validieren. Test: Plugins zur Laufzeit wechseln, ohne die Pipeline neu zu starten.

## Was das Programm aktuell tut

Aufbauend auf Phase 2 (2D-Effekt-Fläche zwischen Daumen- und Zeigefinger-Spitze beider Hände) wurde der zuvor fest verdrahtete Invertierungs-Effekt in ein austauschbares Plugin-System überführt:

1. **Plugin-Interface (`effects/base.py`):** Abstrakte Basisklasse `EffectPlugin` mit einer Methode `apply(frame, polygon_points)`, die jeder Effekt implementieren muss. Jedes Plugin hat zusätzlich ein `name`-Attribut für die Anzeige im Overlay.
2. **Gemeinsame Hilfsfunktion (`effects/polygon_utils.py`):** `polygon_mask()` wurde zentralisiert (vorher in `invert_effect.py` dupliziert) und wird von allen Effekten zur Maskenerzeugung genutzt.
3. **Vier Effekt-Plugins:**
   - `InvertEffect` (`invert_effect.py`) – Farb-Invertierung (aus Phase 2 übernommen, ans neue Interface angepasst)
   - `BlurEffect` (`blur_effect.py`) – Weichzeichner via `cv2.GaussianBlur`
   - `PixelateEffect` (`pixelate_effect.py`) – Pixelate-Look durch Runter-/Hochskalieren
   - `SobelEffect` (`sobel_effect.py`) – Kantenfilter ("Röntgenbild"-Optik) via `cv2.Sobel`
4. **Zentrale Registry (`effects/registry.py`):** Liste `AVAILABLE_EFFECTS` mit allen vier Plugin-Instanzen sowie `get_effect_by_index()`. `main.py` bezieht Effekte ausschließlich hierüber – neue Effekte müssen künftig nur in der Registry ergänzt werden, ohne `main.py` anzufassen.
5. **Laufzeit-Wechsel per Zifferntasten:** Im Kamerafenster wählen die Tasten `1`–`4` (bzw. allgemein `1`–`9`, je nach Anzahl registrierter Effekte) den aktiven Effekt aus. Der Wechsel geschieht direkt im laufenden Frame-Loop, ohne dass Kamera, Tracking oder das Fenster neu gestartet werden. Terminal listet beim Start alle verfügbaren Effekte mit ihrer Tastenzuordnung.
6. **Live-Overlay:** Zeigt weiterhin FPS und Fingerzustände; die Aktiv-Anzeige nennt jetzt zusätzlich den Namen des aktuell gewählten Effekts (z. B. „2D-Effekt aktiv: Pixelate“).

## Projektstruktur (Stand Phase 3)

```
handeffekt-app/
├── capture/
├── tracking/
├── effects/
│   ├── __init__.py
│   ├── base.py              – EffectPlugin-Interface
│   ├── polygon_utils.py     – Punkte ordnen + gemeinsame Maskenerzeugung
│   ├── invert_effect.py     – Invertierung
│   ├── blur_effect.py       – Weichzeichner
│   ├── pixelate_effect.py   – Pixelate
│   ├── sobel_effect.py      – Sobel-Kantenfilter
│   └── registry.py          – zentrale Plugin-Liste + Auswahl per Index
├── output/                  – vorbereitet für Phase 7 (virtuelle Kamera)
├── gui/                     – vorbereitet für Phase 5/6 (Control Panel, Preview)
├── config/
├── docs/
│   └── Dokumentation/
│       ├── phase0.md
│       ├── phase1.md
│       ├── phase2.md
│       └── phase3.md       – dieses Dokument
├── main.py                  – Kamera + Handtracking + Plugin-basierter 2D-Effekt (Tasten 1-4)
├── requirements.txt
└── README.md
```

## Test-Ergebnis

Effekt-Wechsel per Zifferntasten funktioniert wie vorgesehen: Alle vier Effekte (Invertierung, Weichzeichner, Pixelate, Sobel-Kanten) lassen sich flüssig zur Laufzeit umschalten, ohne dass die Pipeline neu startet oder ruckelt.

## Offene Punkte für spätere Phasen

- Kein echtes Control Panel (GUI) – die Effekt-Auswahl bleibt Tastatur-basiert, das GUI kommt in Phase 5. Die Registry ist aber bereits so aufgebaut, dass sie sich später leicht an ein GUI-Dropdown anbinden lässt.
- Kein dynamisches Nachladen von Plugin-Dateien zur Laufzeit (z. B. automatische Erkennung neuer `.py`-Dateien im `effects/`-Ordner) – aktuell müssen neue Effekte manuell in `registry.py` eingetragen werden. Bewusst nicht umgesetzt, da im Plan nicht gefordert.
- Effekt-Parameter (z. B. Weichzeichner-Stärke, Pixelate-Blockgröße) sind aktuell als Klassenattribute fest im Code hinterlegt, noch nicht von außen (GUI/Config) einstellbar.
