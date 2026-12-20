#!/usr/bin/env python3
"""Stand der ESPHome-PRs aus docs/esphome-prs.md in einem Issue dieses Repos pflegen.

Liest alle Links https://github.com/esphome/esphome/pull/<nr> aus der Liste (bis zum Abschnitt
„Geprüft, für uns ohne Nutzen“), fragt bei GitHub den Stand ab und schreibt eine Tabelle in das Issue
mit dem Label „esphome-prs“. Hat sich seit dem letzten Lauf etwas geändert (gemergt, geschlossen,
neuer Meilenstein = ESPHome-Version), kommt zusätzlich ein Kommentar – nur dann gibt es eine
Benachrichtigung. Der letzte Stand steht unsichtbar im Issue (HTML-Kommentar).

Umgebung: GITHUB_TOKEN, GITHUB_REPOSITORY (setzt GitHub Actions).
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

LISTE = Path("docs/esphome-prs.md")
LABEL = "esphome-prs"
TITEL = "ESPHome-PRs: Stand"
STAND_ANFANG = "<!-- stand:"
STAND_ENDE = "-->"

API = "https://api.github.com"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
REPO = os.environ.get("GITHUB_REPOSITORY", "")


def anfrage(methode: str, pfad: str, daten: dict | None = None) -> dict | list:
    req = urllib.request.Request(API + pfad, method=methode)
    req.add_header("Accept", "application/vnd.github+json")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    if daten is not None:
        req.data = json.dumps(daten).encode()
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=30) as antwort:
        return json.loads(antwort.read() or b"{}")


def nummern_aus_liste() -> list[int]:
    text = LISTE.read_text(encoding="utf-8")
    text = text.split("## Geprüft, für uns ohne Nutzen")[0]
    gesehen: list[int] = []
    for nr in re.findall(r"github\.com/esphome/esphome/pull/(\d+)", text):
        if int(nr) not in gesehen:
            gesehen.append(int(nr))
    return gesehen


def stand_holen(nr: int) -> dict:
    pr = anfrage("GET", f"/repos/esphome/esphome/pulls/{nr}")
    if pr.get("merged_at"):
        zustand = "gemergt"
    elif pr.get("state") == "closed":
        zustand = "geschlossen"
    elif pr.get("draft"):
        zustand = "Entwurf"
    else:
        zustand = "offen"
    meilenstein = (pr.get("milestone") or {}).get("title") or ""
    return {"titel": pr.get("title", ""), "zustand": zustand, "version": meilenstein}


def tabelle(stand: dict[str, dict]) -> str:
    zeilen = ["| PR | Titel | Stand | Version |", "|---|---|---|---|"]
    reihenfolge = {"gemergt": 0, "geschlossen": 1, "offen": 2, "Entwurf": 3}
    for nr, s in sorted(stand.items(), key=lambda e: (reihenfolge.get(e[1]["zustand"], 9), int(e[0]))):
        titel = s["titel"].replace("|", "\\|")
        zeilen.append(
            f"| [#{nr}](https://github.com/esphome/esphome/pull/{nr}) | {titel} | {s['zustand']} | {s['version'] or '–'} |"
        )
    return "\n".join(zeilen)


def issue_finden() -> dict | None:
    issues = anfrage("GET", f"/repos/{REPO}/issues?labels={LABEL}&state=all&per_page=10")
    return issues[0] if issues else None


def main() -> int:
    if not LISTE.exists():
        print(f"{LISTE} fehlt – nichts zu tun.")
        return 0
    nummern = nummern_aus_liste()
    stand: dict[str, dict] = {}
    for nr in nummern:
        try:
            stand[str(nr)] = stand_holen(nr)
        except urllib.error.HTTPError as fehler:
            print(f"::warning::#{nr}: {fehler}")
    print(f"{len(stand)} PRs abgefragt")

    issue = issue_finden()
    vorher: dict[str, dict] = {}
    if issue and STAND_ANFANG in (issue.get("body") or ""):
        roh = issue["body"].split(STAND_ANFANG, 1)[1].split(STAND_ENDE, 1)[0]
        try:
            vorher = json.loads(roh)
        except json.JSONDecodeError:
            vorher = {}

    aenderungen = []
    for nr, s in stand.items():
        alt = vorher.get(nr)
        if alt is None:
            if vorher:
                aenderungen.append(f"- neu in der Liste: [#{nr}](https://github.com/esphome/esphome/pull/{nr}) ({s['zustand']})")
            continue
        if alt["zustand"] != s["zustand"] or alt.get("version") != s["version"]:
            version = f" → **{s['version']}**" if s["version"] else ""
            aenderungen.append(
                f"- [#{nr}](https://github.com/esphome/esphome/pull/{nr}) {s['titel']}: "
                f"{alt['zustand']} → **{s['zustand']}**{version}"
            )

    koerper = (
        "Automatisch gepflegt von `.github/workflows/esphome-prs.yml` aus `docs/esphome-prs.md`.\n"
        "Was bei einem Merge zu tun ist, steht dort.\n\n"
        + tabelle(stand)
        + f"\n\n{STAND_ANFANG}{json.dumps(stand, ensure_ascii=False)}{STAND_ENDE}\n"
    )

    if issue is None:
        neu = anfrage("POST", f"/repos/{REPO}/issues", {"title": TITEL, "body": koerper, "labels": [LABEL]})
        print(f"Issue #{neu['number']} angelegt")
        return 0
    anfrage("PATCH", f"/repos/{REPO}/issues/{issue['number']}", {"body": koerper, "state": "open"})
    if aenderungen:
        text = "**Änderungen bei den ESPHome-PRs:**\n\n" + "\n".join(aenderungen)
        anfrage("POST", f"/repos/{REPO}/issues/{issue['number']}/comments", {"body": text})
        print("\n".join(aenderungen))
    else:
        print("keine Änderungen")
    return 0


if __name__ == "__main__":
    sys.exit(main())
