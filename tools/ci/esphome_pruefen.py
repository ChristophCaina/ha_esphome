#!/usr/bin/env python3
"""ESPHome-Geräte im Repo prüfen (`esphome config`, optional `esphome compile`).

Läuft in GitHub Actions, geht aber genauso lokal:

    python3 tools/ci/esphome_pruefen.py                      # alle Geräte, nur config
    python3 tools/ci/esphome_pruefen.py enterprise_control_panel.yaml --compile

Ablauf je Gerät:
  * Arbeitskopie von esphome/ in einem Temp-Ordner (das Repo bleibt unberührt)
  * secrets.yaml mit Fantasiewerten im passenden Format (echte Geheimnisse nie im Repo)
  * Fehlt eine Grafik, ein Sound, eine SVG oder eine Schrift, wird ein Platzhalter angelegt
    und erneut geprüft – das ist KEIN Fehler, nur ein Hinweis (Medien liegen bewusst nur
    lokal in /config/esphome). Jeder andere Fehler (YAML, Schema, fehlende Include-Datei …)
    lässt die Prüfung scheitern.
"""
import argparse
import base64
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ESPHOME = REPO / "esphome"
PLATZHALTER = Path(__file__).resolve().parent / "platzhalter"

BILDER = {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp"}
TOENE = {".mp3": "stille.mp3", ".wav": "stille.wav", ".flac": "stille.flac"}
SCHRIFTEN = {".ttf", ".otf", ".woff", ".woff2", ".pcf", ".bdf"}

FEHLT = re.compile(r"Could not find file '([^']+)'")
IN_GHA = os.environ.get("GITHUB_ACTIONS") == "true"


def hinweis(text, titel="Platzhalter"):
    print(f"::notice title={titel}::{text}" if IN_GHA else f"  Hinweis: {text}")


def fehler(text, titel="ESPHome"):
    print(f"::error title={titel}::{text}" if IN_GHA else f"  FEHLER: {text}")


def geraete():
    """Alle Geräte-Dateien direkt in esphome/ (ohne secrets.yaml)."""
    return sorted(p.name for p in ESPHOME.glob("*.yaml") if p.name != "secrets.yaml")


def secret_wert(name):
    """Fantasiewert im Format, das ESPHome für diesen Namen erwartet."""
    h = hashlib.sha256(name.encode()).digest()
    if "encryption_key" in name or name.endswith("_key") and "thread" not in name:
        return base64.b64encode(h).decode()          # 32 Byte, base64
    if name in ("thread_network_key", "thread_pskc"):
        return "0x" + h[:16].hex()                    # 16 Byte als Hexzahl
    if "ssid" in name:
        return "ci-wlan"
    return "ci-platzhalter-" + h[:4].hex()          # Passwörter: >= 8 Zeichen


def secrets_schreiben(ziel: Path):
    namen = set()
    for p in ziel.rglob("*.yaml"):
        if "archived" in p.parts:
            continue
        namen.update(re.findall(r"!secret\s+([A-Za-z0-9_]+)", p.read_text(encoding="utf-8")))
    werte = {n: secret_wert(n) for n in sorted(namen) if n != "thread_tlv"}
    datei = ziel / "secrets.yaml"
    datei.write_text("".join(f'{k}: "{v}"\n' for k, v in werte.items()), encoding="utf-8")
    if "thread_tlv" in namen:
        # TLV aus den (Fantasie-)Thread-Werten mit dem vorhandenen Werkzeug erzeugen
        tlv = None
        br = ziel / "thread-border-router.yaml"
        if br.exists():
            r = subprocess.run([sys.executable, str(REPO / "tools/thread/thread_tlv.py"), str(br), str(datei)],
                               capture_output=True, text=True)
            m = re.search(r'thread_tlv:\s*"?([0-9a-fA-F]+)"?', r.stdout)
            tlv = m.group(1) if m else None
        with datei.open("a", encoding="utf-8") as f:
            f.write(f'thread_tlv: "{tlv or "0e080000000000010000"}"\n')


def platzhalter_anlegen(pfad: Path) -> bool:
    """Legt für eine fehlende Mediendatei einen Platzhalter an. False = kein Medium."""
    ext = pfad.suffix.lower()
    pfad.parent.mkdir(parents=True, exist_ok=True)
    if ext in BILDER:
        from PIL import Image                      # kommt mit ESPHome mit
        Image.new("RGBA", (16, 16), (0, 0, 0, 0)).save(pfad, format=("PNG" if ext == ".png" else None))
    elif ext == ".svg":
        pfad.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16"/>', encoding="utf-8")
    elif ext in TOENE:
        shutil.copy(PLATZHALTER / TOENE[ext], pfad)
    elif ext in SCHRIFTEN:
        # irgendeine vorhandene Schrift aus dem Repo (nur für die Prüfung)
        vorhanden = next((p for p in ESPHOME.rglob("*") if p.suffix.lower() in {".ttf", ".otf"}), None)
        if vorhanden is None:
            return False
        shutil.copy(vorhanden, pfad)
    else:
        return False
    return True


def pruefen(geraet: str, arbeit: Path, compile_: bool) -> bool:
    print(f"=== {geraet} ===", flush=True)
    ersetzt = []
    for _ in range(100):                           # je fehlende Datei ein Durchlauf
        r = subprocess.run(["esphome", "config", geraet], cwd=arbeit, capture_output=True, text=True)
        ausgabe = r.stdout + r.stderr
        if r.returncode == 0:
            break
        m = FEHLT.search(ausgabe)
        if m and platzhalter_anlegen(Path(m.group(1))):
            ersetzt.append(os.path.relpath(m.group(1), arbeit))
            continue
        print(ausgabe)
        fehler(f"{geraet}: esphome config fehlgeschlagen", "esphome config")
        return False
    else:
        fehler(f"{geraet}: zu viele fehlende Dateien", "esphome config")
        return False
    if ersetzt:
        hinweis(f"{geraet}: {len(ersetzt)} Mediendatei(en) fehlen im Repo und wurden durch Platzhalter "
                f"ersetzt (liegen nur lokal): " + ", ".join(sorted(set(ersetzt))))
    print("  config ok", flush=True)
    if compile_:
        r = subprocess.run(["esphome", "compile", geraet], cwd=arbeit)
        if r.returncode != 0:
            fehler(f"{geraet}: esphome compile fehlgeschlagen", "esphome compile")
            return False
        print("  compile ok (mit Platzhaltern – Größe nicht aussagekräftig)", flush=True)
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("geraete", nargs="*", help="Geräte-Dateien in esphome/ (Standard: alle)")
    ap.add_argument("--compile", action="store_true", help="zusätzlich kompilieren")
    ap.add_argument("--arbeit", help="Arbeitsordner (Standard: Temp; für den Build-Cache in CI fest setzen)")
    args = ap.parse_args()

    liste = args.geraete or geraete()
    arbeit = Path(args.arbeit) if args.arbeit else Path(tempfile.mkdtemp(prefix="esphome-ci-"))
    if arbeit.exists():
        # .esphome (Build-Cache) behalten, alles andere frisch
        for p in arbeit.iterdir():
            if p.name != ".esphome":
                shutil.rmtree(p) if p.is_dir() else p.unlink()
    shutil.copytree(ESPHOME, arbeit, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns(".esphome", "secrets.yaml", "__pycache__"))
    secrets_schreiben(arbeit)

    ok = [pruefen(g, arbeit, args.compile) for g in liste]
    print(f"\n{sum(ok)}/{len(ok)} Geräte ok")
    sys.exit(0 if all(ok) else 1)


if __name__ == "__main__":
    main()
