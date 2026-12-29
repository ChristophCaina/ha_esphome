#!/usr/bin/env python3
"""Stand der ESPHome-PRs aus docs/esphome-prs.md in einem Issue dieses Repos pflegen.

Liest alle Links https://github.com/esphome/esphome/pull/<nr> aus der Liste (bis zum Abschnitt
„Geprüft, für uns ohne Nutzen“), fragt bei GitHub den Stand ab und schreibt eine Tabelle in das Issue
mit dem Label „esphome-prs“. Hat sich seit dem letzten Lauf etwas geändert (gemergt, geschlossen,
neuer Meilenstein = ESPHome-Version; gemergt ohne Meilenstein = „dev“), kommt zusätzlich ein Kommentar – nur dann gibt es eine
Benachrichtigung. Der letzte Stand steht unsichtbar im Issue (HTML-Kommentar).

Spalte „Bei uns“: wo wir den PR schon nutzen –
  * im Repo (main): Dateien unter esphome/, die ihn per external_components (`github://pr#<nr>`) einbinden
  * in offenen PRs dieses Repos, deren Beschreibung ihn verlinkt (voller Link oder Kurzform esphome#<nr>)
  * im Sammel-Branch `esphome-dev` (alles, was ESPHome dev braucht)
  * sonst: Anfang der Spalte „Nutzen“ aus der Liste (z. B. „genutzt: Konsole …“, „wirkt von selbst“)

Umgebung: GITHUB_TOKEN, GITHUB_REPOSITORY (setzt GitHub Actions).
"""

from __future__ import annotations

import base64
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
    text = text.split("## Geprüft")[0]
    gesehen: list[int] = []
    for nr in re.findall(r"github\.com/esphome/esphome/(?:pull|issues)/(\d+)", text):
        if int(nr) not in gesehen:
            gesehen.append(int(nr))
    return gesehen


def projekte_aus_liste() -> dict[int, str]:
    """Nummer -> Projekt(e), aus der Spalte „Projekt“ der Tabellen bzw. „(Projekt: …)“ bei Aufzählungen."""
    text = LISTE.read_text(encoding="utf-8").split("## Geprüft")[0]
    zuordnung: dict[int, str] = {}
    spalte: int | None = None
    for zeile in text.splitlines():
        if zeile.startswith("|"):
            teile = [t.strip() for t in zeile.strip().strip("|").split("|")]
            if "Projekt" in teile:  # Kopfzeile einer Tabelle
                spalte = teile.index("Projekt")
                continue
            nummern = re.findall(r"github\.com/esphome/esphome/(?:pull|issues)/(\d+)", teile[0])
            if nummern and spalte is not None and spalte < len(teile):
                for nr in nummern:
                    zuordnung.setdefault(int(nr), teile[spalte])
            continue
        spalte = None
        if m := re.search(r"\(Projekt: ([^)]+)\)", zeile):
            for nr in re.findall(r"github\.com/esphome/esphome/(?:pull|issues)/(\d+)", zeile):
                zuordnung.setdefault(int(nr), m.group(1).strip())
    return {nr: ("" if p in ("–", "-") else p) for nr, p in zuordnung.items()}


NUTZEN_LAENGE = 60


def nutzen_kurz(text: str) -> str:
    """Spalte „Nutzen“ gekürzt: ohne Markdown, bis zum ersten Doppelpunkt oder Semikolon nach dem Stichwort."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)  # Links -> Text
    text = text.replace("**", "").replace("`", "").strip()
    if text in ("", "–", "-"):
        return ""
    stichwort = re.match(r"(genutzt|vorgesehen|wirkt von selbst)\b[:]?\s*", text, re.IGNORECASE)
    if stichwort:
        rest = re.split(r"[;(]", text[stichwort.end():], maxsplit=1)[0].strip(" ,.:")
        kurz = stichwort.group(1) + (f": {rest}" if rest else "")
    else:
        kurz = re.split(r"[;:]", text, maxsplit=1)[0].strip(" ,.")
    return kurz if len(kurz) <= NUTZEN_LAENGE else kurz[: NUTZEN_LAENGE - 1].rstrip() + "…"


def nutzen_aus_liste() -> dict[int, str]:
    """Nummer -> gekürzte Spalte „Nutzen“ der Tabellen, die eine haben."""
    text = LISTE.read_text(encoding="utf-8").split("## Geprüft")[0]
    zuordnung: dict[int, str] = {}
    spalte: int | None = None
    for zeile in text.splitlines():
        if not zeile.startswith("|"):
            spalte = None
            continue
        teile = [t.strip() for t in zeile.strip().strip("|").split("|")]
        if "Nutzen" in teile:  # Kopfzeile einer Tabelle
            spalte = teile.index("Nutzen")
            continue
        if spalte is None or spalte >= len(teile):
            continue
        for nr in re.findall(r"github\.com/esphome/esphome/(?:pull|issues)/(\d+)", teile[0]):
            if kurz := nutzen_kurz(teile[spalte]):
                zuordnung.setdefault(int(nr), kurz)
    return zuordnung


def stand_holen(nr: int) -> dict:
    eintrag = anfrage("GET", f"/repos/esphome/esphome/issues/{nr}")
    if "pull_request" not in eintrag:  # beobachtetes Issue (Fehlerbericht)
        if eintrag.get("state") == "closed":
            zustand = "Issue erledigt" if eintrag.get("state_reason") == "completed" else "Issue geschlossen"
        else:
            zustand = "Issue offen"
        meilenstein = (eintrag.get("milestone") or {}).get("title") or ""
        return {"titel": eintrag.get("title", ""), "zustand": zustand, "version": meilenstein, "art": "issues"}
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
    # gemergt, aber noch in keiner Version: steckt schon in ESPHome dev
    if zustand == "gemergt" and not meilenstein:
        meilenstein = "dev"
    return {"titel": pr.get("title", ""), "zustand": zustand, "version": meilenstein, "art": "pull"}


DEV_BRANCH = "esphome-dev"
# voller Link oder Kurzform „esphome#123“ (so stehen sie unter „Relevante PRs“)
ESPHOME_VERWEIS = re.compile(r"(?:github\.com/esphome/esphome/(?:pull|issues)/|\besphome#)(\d+)")
# Ordner unter esphome/ -> Projekt, wie in der Spalte „Projekt“
PROJEKT_ORDNER = {"projects/enterprise": "Konsole", "projects/twotw": "TWOTW", "projects/wandpanel": "Wand-Panel",
                  "projects/teelicht": "Teelichter"}


def im_repo() -> dict[int, list[str]]:
    """ESPHome-PR-Nummer -> Dateien (ohne esphome/-Präfix), die ihn per external_components holen."""
    treffer: dict[int, list[str]] = {}
    for datei in sorted(Path("esphome").rglob("*.yaml")):
        if any(teil in ("archive", "archived") for teil in datei.parts):
            continue
        for nr in set(re.findall(r"github://pr#(\d+)", datei.read_text(encoding="utf-8", errors="ignore"))):
            treffer.setdefault(int(nr), []).append(str(datei.relative_to("esphome")))
    return treffer


def in_offenen_prs() -> dict[int, list[str]]:
    """ESPHome-PR-Nummer -> offene PRs dieses Repos, die ihn verlinken („#166 TWOTW (Entwurf)“)."""
    treffer: dict[int, list[str]] = {}
    try:
        prs = anfrage("GET", f"/repos/{REPO}/pulls?state=open&per_page=100")
    except urllib.error.HTTPError as fehler:
        print(f"::warning::eigene PRs: {fehler}")
        return treffer
    for pr in prs:
        art = " (Entwurf)" if pr.get("draft") else ""
        for nr in set(ESPHOME_VERWEIS.findall(pr.get("body") or "")):
            # Projekt aus dem Titel („TWOTW: …“ -> TWOTW)
            titel = pr.get("title") or ""
            projekt = f" {titel.split(':', 1)[0].strip()}" if ":" in titel else ""
            treffer.setdefault(int(nr), []).append(f"#{pr['number']}{projekt}{art}")
    return treffer


def im_dev_branch() -> set[int]:
    """ESPHome-PRs, die der Sammel-Branch esphome-dev per external_components einbindet."""
    nummern: set[int] = set()
    try:
        baum = anfrage("GET", f"/repos/{REPO}/git/trees/{DEV_BRANCH}?recursive=1")
    except urllib.error.HTTPError:
        return nummern
    for eintrag in baum.get("tree", []):
        pfad = eintrag.get("path", "")
        if not (pfad.startswith("esphome/") and pfad.endswith(".yaml")) or "archiv" in pfad:
            continue
        try:
            inhalt = anfrage("GET", f"/repos/{REPO}/contents/{pfad}?ref={DEV_BRANCH}")
        except urllib.error.HTTPError:
            continue
        text = base64.b64decode(inhalt.get("content", "")).decode("utf-8", errors="ignore")
        nummern.update(int(n) for n in re.findall(r"github://pr#(\d+)", text))
    return nummern


def projekt_von(datei: str) -> str:
    """Projekt zu einer Datei unter esphome/ (sonst der Gerätename aus dem Dateinamen)."""
    for ordner, projekt in PROJEKT_ORDNER.items():
        if datei.startswith(ordner + "/"):
            return projekt
    return Path(datei).stem


def bei_uns(nr: int, repo: dict[int, list[str]], prs: dict[int, list[str]], dev: set[int],
            nutzen: dict[int, str] | None = None) -> str:
    teile = []
    if nr in repo:
        teile.append("**im Einsatz:** " + ", ".join(f"{projekt_von(d)} (`{d}`)" for d in repo[nr]))
    if nr in prs:
        teile.append("PR " + ", ".join(prs[nr]))
    if nr in dev and nr not in repo:
        teile.append(f"`{DEV_BRANCH}`")
    if not teile and nutzen and nr in nutzen:
        teile.append(nutzen[nr])
    return " · ".join(teile) or "–"


def tabelle(stand: dict[str, dict]) -> str:
    zeilen = ["| PR / Issue | Titel | Projekt | Stand | Version | Bei uns |", "|---|---|---|---|---|---|"]
    reihenfolge = {"gemergt": 0, "Issue erledigt": 1, "geschlossen": 2, "Issue geschlossen": 3, "offen": 4,
                   "Entwurf": 5, "Issue offen": 6}
    for nr, s in sorted(stand.items(), key=lambda e: (reihenfolge.get(e[1]["zustand"], 9), int(e[0]))):
        titel = s["titel"].replace("|", "\\|")
        zeilen.append(
            f"| [#{nr}](https://github.com/esphome/esphome/{s.get('art', 'pull')}/{nr}) | {titel} | {s.get('projekt') or '–'} | {s['zustand']} | {s['version'] or '–'} "
            f"| {s.get('bei_uns', '–')} |"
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
    repo, prs, dev = im_repo(), in_offenen_prs(), im_dev_branch()
    projekte = projekte_aus_liste()
    nutzen = nutzen_aus_liste()
    for nr, s in stand.items():
        s["bei_uns"] = bei_uns(int(nr), repo, prs, dev, nutzen)
        s["projekt"] = projekte.get(int(nr), "")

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
        "Was bei einem Merge zu tun ist, steht dort. „Bei uns“: wo wir den PR schon nutzen.\n\n"
        + tabelle(stand)
        + f"\n\n**Mit ESPHome dev ausprobieren:** Branch [`{DEV_BRANCH}`](https://github.com/{REPO}/tree/{DEV_BRANCH}) "
        "enthält alle Änderungen, die eine neuere ESPHome-Version brauchen. Zurück zur stabilen Version: "
        "ESPHome-App wieder auf stable stellen und den Stand von `main` kopieren.\n"
        + f"\n{STAND_ANFANG}{json.dumps({k: {x: y for x, y in v.items() if x != 'bei_uns'} for k, v in stand.items()}, ensure_ascii=False)}{STAND_ENDE}\n"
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
