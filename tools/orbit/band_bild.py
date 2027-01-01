#!/usr/bin/env python3
"""Erzeugt das Auswahl-Band des Orbit-Menüs als Bild mit Dithering.

Das Display hat nur 16 Bit (RGB565), und LVGL 9 dithert Verläufe nicht. Ein Verlauf zerfällt dort in Streifen.
Dieses Skript rechnet den Verlauf vorher mit einem geordneten Dithering (8 × 8 Bayer) direkt in Farben, die RGB565
genau darstellen kann. ESPHome übernimmt sie beim Umwandeln unverändert.

Aufruf (aus dem Repo-Stamm):  python3 tools/orbit/band_bild.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

BREITE, HOEHE = 480, 72
OBEN, UNTEN = 0x3D311D, 0x1F190F
ZIEL = Path(__file__).resolve().parents[2] / "esphome/projects/orbit/bilder/orbit_menue_band.png"

BAYER = np.array([
    [0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26],
    [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22],
    [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25],
    [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21],
]) / 64.0 - 0.5


def rgb(farbe: int) -> np.ndarray:
    return np.array([(farbe >> 16) & 255, (farbe >> 8) & 255, farbe & 255], float)


def main() -> None:
    t = np.linspace(0, 1, HOEHE)[:, None, None]
    bild = np.broadcast_to(rgb(OBEN) + (rgb(UNTEN) - rgb(OBEN)) * t, (HOEHE, BREITE, 3)).copy()
    muster = np.tile(BAYER, (HOEHE // 8 + 1, BREITE // 8 + 1))[:HOEHE, :BREITE]
    aus = np.empty_like(bild, dtype=np.uint8)
    for kanal, bits in enumerate((5, 6, 5)):
        stufe = 256 / (1 << bits)
        wert = np.clip(np.floor(bild[..., kanal] / stufe + 0.5 + muster), 0, (1 << bits) - 1).astype(int)
        # auf 8 Bit aufgefüllt wie beim Umwandeln, damit der Wert beim Zurückrechnen gleich bleibt
        aus[..., kanal] = (wert << (8 - bits)) | (wert >> (2 * bits - 8))
    ZIEL.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(aus).save(ZIEL, optimize=True)
    print(f"{ZIEL.name}: {BREITE} × {HOEHE}")


if __name__ == "__main__":
    main()
