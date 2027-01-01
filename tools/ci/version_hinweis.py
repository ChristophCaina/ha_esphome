#!/usr/bin/env python3
"""Prüft, ob ein PR die Projektversion (build_nr) der Geräte erhöht, die er ändert (Issue #306).

Aufruf (Repo-Stamm):  python3 tools/ci/version_hinweis.py <basis-commit> <pr-commit>
Ausgabe: Markdown für den PR-Kommentar, leer wenn nichts fehlt.

Wo die build_nr steht:
  * Projekt mit Ordner: esphome/projects/<p>/version.yaml (die Gerätedatei bindet sie ein)
  * einzelnes Gerät:    in der Gerätedatei selbst
Welche Geräte eine Änderung betrifft:
  * Gerätedatei geändert
  * Datei in esphome/projects/<p>/ geändert -> die Geräte, die projects/<p>/version.yaml einbinden
  * Datei in esphome/common/ oder esphome/boards/ geändert -> Geräte und Projekte, die sie direkt einbinden
    (eine Ebene; common/projekt.yaml und common/build.yaml zählen nicht)
"""
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ESPHOME = REPO / "esphome"
OHNE = {"common/projekt.yaml", "common/build.yaml"}
EINBINDUNG = re.compile(r"projects/([\w-]+)/version\.yaml")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, check=True, capture_output=True, text=True).stdout


def geraete() -> dict[str, str]:
    """Gerätedatei -> Ort der build_nr (relativ zu esphome/)."""
    orte = {}
    for datei in sorted(ESPHOME.glob("*.yaml")):
        if datei.name == "secrets.yaml":
            continue
        text = datei.read_text(encoding="utf-8")
        if m := EINBINDUNG.search(text):
            orte[datei.name] = f"projects/{m.group(1)}/version.yaml"
        elif re.search(r"^\s+build_nr:", text, re.M):
            orte[datei.name] = datei.name
    return orte


def erhoeht(basis: str, kopf: str, ort: str) -> bool:
    diff = git("diff", f"{basis}...{kopf}", "--", f"esphome/{ort}")
    return bool(re.search(r"^\+\s*build_nr:", diff, re.M))


def main() -> None:
    basis, kopf = sys.argv[1], sys.argv[2]
    geaendert = [
        p.removeprefix("esphome/")
        for p in git("diff", "--name-only", f"{basis}...{kopf}").split()
        if p.startswith("esphome/") and not p.startswith("esphome/archived/")
    ]
    orte = geraete()
    projekte = {ort.split("/")[1]: ort for ort in orte.values() if ort.startswith("projects/")}
    betroffen: dict[str, set[str]] = {}

    def melden(ort: str, grund: str) -> None:
        betroffen.setdefault(ort, set()).add(grund)

    for datei in geaendert:
        if datei in orte:
            melden(orte[datei], datei)
        elif datei.startswith("projects/"):
            if (ort := projekte.get(datei.split("/")[1])) is not None:
                melden(ort, datei)
        elif datei.startswith(("common/", "boards/")) and datei not in OHNE:
            for kandidat in ESPHOME.rglob("*.yaml"):
                rel = kandidat.relative_to(ESPHOME).as_posix()
                if rel.startswith("archived/") or datei not in kandidat.read_text(encoding="utf-8"):
                    continue
                if rel in orte:
                    melden(orte[rel], datei)
                elif rel.startswith("projects/") and (ort := projekte.get(rel.split("/")[1])) is not None:
                    melden(ort, datei)

    fehlt = {ort: gruende for ort, gruende in betroffen.items() if not erhoeht(basis, kopf, ort)}
    if not fehlt:
        return
    zeilen = [
        "### Projektversion",
        "",
        "Dieser PR ändert Geräte, ohne deren `build_nr` zu erhöhen (Issue #306). Nur ein Hinweis – "
        "bei reinen Kommentaren, Doku oder CI muss nichts erhöht werden.",
        "",
    ]
    for ort, gruende in sorted(fehlt.items()):
        geraet = ", ".join(sorted(g for g, o in orte.items() if o == ort))
        zeilen.append(f"- `esphome/{ort}` ({geraet}) – geändert: " + ", ".join(f"`{g}`" for g in sorted(gruende)))
    print("\n".join(zeilen))


if __name__ == "__main__":
    main()
