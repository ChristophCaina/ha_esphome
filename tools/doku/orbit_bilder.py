#!/usr/bin/env python3
"""Holt die Vorschau-Bilder des Orbit aus dem Branch „vorschau“ und macht sie rund wie das Display.

Die Vorschau (tools/vorschau/host/orbit.py) legt für jeden PR die Bilder unter vorschau/pr<N>/ ab. Dieses Skript
nimmt je Bild den angegebenen PR (Standard: der neueste, der das Bild hat), schneidet es rund zu, setzt einen
dunklen Rand wie die Einfassung des Drehrads darum und legt es unter docs/orbit/bilder/ ab.

Aufruf (aus dem Repo-Stamm, nach `git fetch origin vorschau`):
  python3 tools/doku/orbit_bilder.py                 # alle Bilder aus den neuesten PRs
  python3 tools/doku/orbit_bilder.py --pr 352        # alles aus einem bestimmten PR
  python3 tools/doku/orbit_bilder.py --bild orbit_timer=347   # einzelne Bilder aus einem anderen PR
"""
import argparse
import io
import re
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[2]
ZIEL = REPO / "docs/orbit/bilder"
BILDER = [
    "orbit_start", "orbit_luna_zuhoeren", "orbit_luna_denken", "orbit_luna_sprechen", "orbit_luna_bereit",
    "orbit_luna_fehler", "orbit_luna_durchsage", "orbit_luna_boop", "orbit_einstellungen", "orbit_menue",
    "orbit_menue_einstellungen", "orbit_schnellfeld", "orbit_timer", "orbit_timer_angehalten", "orbit_wecker", "orbit_wecker_bearbeiten",
    "orbit_wecker_klingelt", "orbit_player", "orbit_einstellungen_player", "orbit_einstellungen_info",
]
RAND = 14          # Einfassung in Pixeln
GROESSE = 360      # Kantenlänge im Dokument (Pixel, ohne Rand)


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=REPO, check=True, capture_output=True).stdout


def quellen() -> dict[str, list[int]]:
    """Bildname → PR-Nummern, die es haben (neueste zuerst)."""
    liste: dict[str, list[int]] = {}
    for pfad in git("ls-tree", "-r", "--name-only", "origin/vorschau").decode().split():
        if m := re.fullmatch(r"pr(\d+)/(orbit_[a-z_]+)\.png", pfad):
            liste.setdefault(m.group(2), []).append(int(m.group(1)))
    return {name: sorted(prs, reverse=True) for name, prs in liste.items()}


def rund(bild: Image.Image) -> Image.Image:
    bild = bild.convert("RGB").resize((GROESSE, GROESSE), Image.LANCZOS)
    seite = GROESSE + 2 * RAND
    aus = Image.new("RGBA", (seite, seite), (0, 0, 0, 0))
    ring = ImageDraw.Draw(aus)
    ring.ellipse((0, 0, seite - 1, seite - 1), fill=(24, 22, 20, 255))
    maske = Image.new("L", (GROESSE, GROESSE), 0)
    ImageDraw.Draw(maske).ellipse((0, 0, GROESSE - 1, GROESSE - 1), fill=255)
    aus.paste(bild, (RAND, RAND), maske)
    return aus


def main() -> None:
    teil = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    teil.add_argument("--pr", type=int, help="alle Bilder aus diesem PR")
    teil.add_argument("--bild", action="append", default=[], metavar="NAME=PR", help="ein Bild aus einem bestimmten PR")
    args = teil.parse_args()
    einzeln = {n: int(p) for n, p in (b.split("=") for b in args.bild)}
    vorhanden = quellen()
    ZIEL.mkdir(parents=True, exist_ok=True)
    for name in BILDER:
        wahl = einzeln.get(name, args.pr)
        prs = [wahl] if wahl else vorhanden.get(name, [])
        if not prs or (wahl and wahl not in vorhanden.get(name, [])):
            print(f"fehlt: {name}")
            continue
        daten = git("show", f"origin/vorschau:pr{prs[0]}/{name}.png")
        rund(Image.open(io.BytesIO(daten))).save(ZIEL / f"{name}.png", optimize=True)
        print(f"{name}.png aus PR #{prs[0]}")


if __name__ == "__main__":
    main()
