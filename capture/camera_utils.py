"""
Hilfsfunktionen zur Kamera-Erkennung und Auswahl (Phase 0).

Probiert Kamera-Indizes durch und liefert eine Liste der
verfügbaren Geräte, damit der Nutzer im Terminal auswählen kann
(z. B. um zwischen echter Kamera und virtuellen Kameras wie
OBS Virtual Cam zu unterscheiden).
"""

import cv2

try:
    from pygrabber.dshow_graph import FilterGraph
    _PYGRABBER_AVAILABLE = True
except ImportError:
    _PYGRABBER_AVAILABLE = False


def _get_device_names() -> list:
    """
    Liest die Namen der DirectShow-Videogeräte in der Reihenfolge aus,
    wie sie auch von cv2.CAP_DSHOW verwendet wird. Gibt eine Liste von
    Strings zurück, Index entspricht dem Kamera-Index.
    Falls pygrabber nicht verfügbar ist, wird eine leere Liste zurückgegeben.
    """
    if not _PYGRABBER_AVAILABLE:
        return []

    try:
        graph = FilterGraph()
        return graph.get_input_devices()
    except Exception:
        return []


def list_available_cameras(max_index: int = 10):
    """
    Probiert Kamera-Indizes von 0 bis max_index-1 durch.
    Gibt eine Liste von Dicts zurück:
    [{"index": int, "width": int, "height": int, "name": str}, ...]
    """
    device_names = _get_device_names()
    available = []

    for index in range(max_index):
        cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
        if cap.isOpened():
            ok, frame = cap.read()
            if ok:
                width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                name = device_names[index] if index < len(device_names) else "Unbekanntes Gerät"
                available.append({
                    "index": index,
                    "width": width,
                    "height": height,
                    "name": name,
                })
            cap.release()

    return available


def prompt_camera_selection(max_index: int = 10):
    """
    Listet verfügbare Kameras im Terminal auf und lässt den Nutzer
    per Zahleneingabe eine auswählen. Gibt (device_index, native_width,
    native_height) zurück.
    """
    print("Suche verfügbare Kameras ...")
    cameras = list_available_cameras(max_index=max_index)

    if not cameras:
        raise RuntimeError("Keine Kamera gefunden. Prüfe Anschluss/Treiber.")

    print("\nVerfügbare Kameras:")
    for cam in cameras:
        print(f"  [{cam['index']}] {cam['name']} – native {cam['width']}x{cam['height']}")

    while True:
        choice = input(f"\nKamera auswählen (Index eingeben, z. B. {cameras[0]['index']}): ").strip()
        try:
            choice_int = int(choice)
        except ValueError:
            print("Bitte eine Zahl eingeben.")
            continue

        match = next((cam for cam in cameras if cam["index"] == choice_int), None)
        if match:
            return match["index"], match["width"], match["height"]

        print("Ungültiger Index, bitte einen aus der Liste oben wählen.")


# Gängige Auflösungen zur Auswahl (Breite, Höhe)
COMMON_RESOLUTIONS = [
    (640, 480),
    (800, 600),
    (1024, 768),
    (1280, 720),
    (1920, 1080),
]

COMMON_FPS_OPTIONS = [15, 24, 30, 60]


def prompt_resolution_selection(native_width: int, native_height: int):
    """
    Lässt den Nutzer eine Auflösung wählen. Native Auflösung wird als
    empfohlene Option markiert. Gibt (width, height) zurück.
    """
    print(f"\nVerfügbare Auflösungen (native Auflösung der Kamera: {native_width}x{native_height}):")
    for i, (w, h) in enumerate(COMMON_RESOLUTIONS):
        marker = "  <- native/empfohlen" if (w, h) == (native_width, native_height) else ""
        print(f"  [{i}] {w}x{h}{marker}")
    print(f"  [{len(COMMON_RESOLUTIONS)}] Eigene Auflösung eingeben")

    while True:
        choice = input("Auflösung wählen (Zahl eingeben, Enter für native Auflösung): ").strip()
        if choice == "":
            return native_width, native_height
        try:
            choice_int = int(choice)
        except ValueError:
            print("Bitte eine Zahl eingeben.")
            continue

        if 0 <= choice_int < len(COMMON_RESOLUTIONS):
            return COMMON_RESOLUTIONS[choice_int]
        elif choice_int == len(COMMON_RESOLUTIONS):
            try:
                w = int(input("  Breite: ").strip())
                h = int(input("  Höhe: ").strip())
                return w, h
            except ValueError:
                print("Ungültige Eingabe.")
                continue
        else:
            print("Ungültige Auswahl.")


def prompt_fps_selection() -> int:
    """Lässt den Nutzer eine FPS-Vorgabe wählen. Gibt FPS als int zurück."""
    print("\nVerfügbare FPS-Vorgaben:")
    for i, fps in enumerate(COMMON_FPS_OPTIONS):
        print(f"  [{i}] {fps} FPS")
    print(f"  [{len(COMMON_FPS_OPTIONS)}] Eigenen Wert eingeben")

    while True:
        choice = input("FPS wählen (Zahl eingeben, Enter für 30 FPS): ").strip()
        if choice == "":
            return 30
        try:
            choice_int = int(choice)
        except ValueError:
            print("Bitte eine Zahl eingeben.")
            continue

        if 0 <= choice_int < len(COMMON_FPS_OPTIONS):
            return COMMON_FPS_OPTIONS[choice_int]
        elif choice_int == len(COMMON_FPS_OPTIONS):
            try:
                return int(input("  Eigene FPS: ").strip())
            except ValueError:
                print("Ungültige Eingabe.")
                continue
        else:
            print("Ungültige Auswahl.")


if __name__ == "__main__":
    # Kleiner Standalone-Test der Kamera-Auswahl
    idx, native_w, native_h = prompt_camera_selection()
    w, h = prompt_resolution_selection(native_w, native_h)
    fps = prompt_fps_selection()
    print(f"Ausgewählt: Kamera-Index {idx}, {w}x{h} @ {fps} FPS")
