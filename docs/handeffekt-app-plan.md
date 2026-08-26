# Handeffekt-App – Projektplan

Python-Anwendung: Kamera-Input → Handtracking → Effekte → virtuelle Kamera-Ausgabe (z. B. für Discord). Mit separatem Control Panel zur Steuerung.

---

## 1. Grundidee

Die App nimmt das Bild einer physischen Kamera, erkennt Hände und deren Fingerspitzen per Handtracking, wendet je nach Handkonstellation visuelle Effekte an und gibt das Ergebnis über eine **virtuelle Kamera** aus – nutzbar in Discord, Zoom, OBS, etc.

Zwei Grundmodi:

- **2D-Modus:** Wenn genau 4 Fingerspitzen einer Hand sichtbar sind (restliche Finger eingeklappt), wird zwischen den 4 Punkten eine Fläche aufgespannt, auf die ein Bildeffekt angewendet wird.
- **3D-Modus:** Wenn auf beiden Händen symmetrisch mehr Finger ausgestreckt sind (z. B. je 5), werden gleichnamige Finger beider Hände verbunden (kleiner Finger–kleiner Finger, Ringfinger–Ringfinger, usw.), wodurch eine dreidimensionale Form entsteht. Deren Schatten wird als 2D-Projektion mit Effekt ins Kamerabild eingerendert.

Kein Greenscreen, kein Portal-Effekt (bewusst ausgeschlossen).

---

## 2. Effekt-Ideen (Plugin-Kandidaten)

Effekte für die Fläche zwischen Fingerspitzen bzw. für die Schattenprojektion:

- Farb-Invertierung (Ausgangsidee)
- Weichzeichner / Milchglas-Effekt
- Zeitversatz – Fläche zeigt Kamerabild aus der Vergangenheit (Ringpuffer der letzten n Frames)
- Zoom / Lupe
- Pixelate / ASCII-Art
- Thermal-/Falschfarben-Look
- Kantenfilter (Sobel) – „Röntgenbild“-Optik
- Partikel-/Funken-Effekt an den Rändern der Fläche, mitziehend mit der Handbewegung
- Verzerrung als Displacement Map (Kamerabild unter der „Membran“ verzerrt)

3D-/Symmetrie-spezifisch:

- Polygon-Größe/Effektstärke variiert je nach Anzahl aktiver Finger (2 = Linie, 3 = Dreieck, 4 = Viereck, 5 = Fünfeck-Netz)
- Effekt-Intensität an Handabstand koppeln (Hände auseinanderziehen = Fläche „dehnt“ sich)

Bewusst ausgeschlossen: Greenscreen/Freistellung, Portal-Effekt (Fenster in anderes Video).

---

## 3. Architektur

```
Kamera → Handtracking → Effekt-Engine → Compositing → Virtuelle Kamera
                              ↑
                        Control Panel (separates Fenster)
                              ↓
                       Preview-Fenster (optional, togglebar)
```

**Komponenten:**

1. **Capture-Modul** – liest physische Kamera (OpenCV `VideoCapture`)
2. **Tracking-Modul** – MediaPipe Hands (HandLandmarker), liefert 21 Landmarks pro Hand, Handedness, und daraus abgeleitet: Anzahl/Identität gestreckter Finger
3. **Effekt-Engine** – austauschbare Plugins, einheitliches Interface (Frame + Punkte rein, bearbeitetes Frame raus)
4. **Output-Modul** – schreibt Ergebnis in virtuelle Kamera (`pyvirtualcam`)
5. **Control Panel** – eigenes GUI-Fenster: Plugin-Auswahl, Umschalter 2D/3D, Knopf zum Öffnen/Schließen des Preview-Fensters
6. **Preview-Fenster** – zeigt Live-Output, unabhängig nutzbar wenn keine Zielanwendung (z. B. Discord) offen ist

**Wichtiges Architekturprinzip:** Control Panel (GUI) und Video-Pipeline müssen von Anfang an entkoppelt laufen (eigene Threads/Prozesse + Queue oder Lock-geschützter gemeinsamer Zustand), sonst blockiert die GUI-Bibliothek den Frame-Loop und es kommt zu Rucklern.

---

## 4. Technologie-Vorschläge

| Bereich | Tool | Grund |
|---|---|---|
| Handtracking | MediaPipe (Tasks API, HandLandmarker) | robust, schnell, liefert 21 Punkte + Handedness |
| Bildverarbeitung | OpenCV, NumPy | Standard, ausreichend schnell für Echtzeit |
| Virtuelle Kamera | `pyvirtualcam` | plattformübergreifend, einfache API (Windows: OBS Virtual Cam, Linux: v4l2loopback nötig) |
| GUI Control Panel | PyQt6/PySide6 (mächtiger) oder Dear PyGui (leichtgewichtig, schnell prototypisierbar) | eigenes Fenster, threading-fähig |
| 3D-Berechnung | NumPy für einfache Projektion/Matrixrechnung; bei Bedarf später `trimesh` | kein volles 3D-Engine nötig, nur Projektion + Schatten |

---

## 5. Nicht explizit besprochene, aber wichtige Punkte

- **Kalibrierung/Robustheit:** MediaPipe liefert z-Koordinaten nur relativ/ungenau – für die 3D-Form ggf. Kalibrierung über bekannte Handgröße oder Kamera-Abstand nötig.
- **Glättung/Filterung:** Rohe Landmark-Positionen flackern leicht zwischen Frames – ein Glättungsfilter (z. B. gleitender Mittelwert oder Kalman-Filter) verhindert Zittern der Effektfläche.
- **Fehlerkennung abfangen:** Kurzzeitig falsch erkannte oder verschwindende Finger (z. B. Verdeckung) sollten nicht sofort zum Abbruch des Effekts führen, sondern kurz „gehalten“ werden (Hysterese).
- **Performance/Latenz:** Für Discord-Tauglichkeit ist niedrige Latenz wichtig – Auflösung/FPS ggf. als einstellbaren Kompromiss anbieten.
- **Mehrere Hände/Personen im Bild:** Verhalten definieren, falls mehr als 2 Hände erkannt werden (z. B. nur die zwei größten/nächsten Hände berücksichtigen).
- **Lichtverhältnisse:** Trackingqualität hängt stark von Beleuchtung ab – sollte in der Testphase geprüft werden.
- **Plattform-Abhängigkeit der virtuellen Kamera:** Setup unterscheidet sich zwischen Windows/macOS/Linux (bei Linux z. B. `v4l2loopback`-Kernelmodul nötig) – early prüfen, auf welchem System die App laufen soll.
- **Konfiguration/Persistenz:** Ggf. zuletzt gewählten Effekt/Modus beim Neustart merken (einfache Config-Datei).
- **Erweiterbarkeit:** Plugin-Interface von Anfang an klar definieren, damit neue Effekte ohne Eingriff in die Kernpipeline ergänzt werden können.

---

## 6. Ablaufplan (Phasen mit Tests)

**Phase 0 – Grundgerüst & Machbarkeit**
- Projektstruktur anlegen (`capture/`, `tracking/`, `effects/`, `output/`, `gui/`)
- Kamera öffnen, rohes Bild in einfachem Fenster anzeigen
- *Test:* Läuft die Kamera flüssig? Welche Auflösung/FPS ist realistisch?

**Phase 1 – Handtracking isoliert**
- MediaPipe einbinden, Landmarks zur Kontrolle einzeichnen
- Logik „gestreckt vs. eingeklappt“ pro Finger implementieren
- *Test:* Live-Anzeige, welche Finger erkannt werden; verschiedene Handhaltungen/Lichtverhältnisse durchspielen, Schwellenwerte justieren

**Phase 2 – Erster Effekt (4-Finger-Fläche, 2D)**
- Aus 4 Fingerspitzen ein Polygon berechnen
- Einfachsten Effekt (Invertierung) als Machbarkeitsnachweis umsetzen
- *Test:* Stabilität bei Bewegung; Flackern bei kurzzeitigen Fehlerkennungen abfangen (Glättung)

**Phase 3 – Effekt-Engine als Plugin-System**
- Plugin-Interface definieren (Frame + Punkte → bearbeitetes Frame)
- 2–3 weitere 2D-Effekte nachrüsten, um Interface zu validieren
- *Test:* Plugins zur Laufzeit wechseln, ohne Pipeline neu zu starten

**Phase 4 – Symmetrische Mehr-Finger-Erkennung & 3D**
- Erkennung: Anzahl + Identität gestreckter Finger pro Hand, Zuordnung gleichnamiger Finger beider Hände
- Einfache 3D-Projektion/Verbindung der Punktpaare, Schattenwurf (orthografische Projektion) berechnen
- *Test:* Erst feste Testpose (z. B. immer 5+5), dann Wechsel zwischen 2/3/4/5 Fingern

**Phase 5 – Control Panel**
- Separates Fenster: Plugin-Auswahl, Umschalter 2D/3D, Knopf „Preview öffnen/schließen“
- Kommunikation Panel ↔ Pipeline (gemeinsamer Zustand mit Lock oder Queue)
- *Test:* Live-Wechsel der Einstellungen während die Pipeline läuft, keine Deadlocks

**Phase 6 – Preview-Fenster**
- Eigenes Fenster für Live-Output, unabhängig von virtueller Kamera nutzbar
- *Test:* Preview an/aus togglen, ohne dass virtuelle Kamera-Ausgabe stoppt

**Phase 7 – Virtuelle Kamera-Ausgabe**
- Anbindung `pyvirtualcam`, FPS-Synchronisation zwischen Pipeline und virtueller Kamera
- *Test:* In Discord/OBS als Kamera auswählen, Bildrate/Latenz prüfen

**Phase 8 – Politur & Performance**
- Profiling: Engpässe identifizieren (Tracking, Effekt-Rendering, Datenkopien zwischen Bibliotheken)
- Auflösung/FPS als Einstellung im Control Panel ergänzen
- *Test:* Langzeitlauf (30+ Min.), Verhalten bei Handverlust, mehrere Hände gleichzeitig

**Grundprinzip:** Jede Phase einzeln visuell testbar, bevor die nächste angebaut wird.
