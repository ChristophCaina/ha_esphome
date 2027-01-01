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

Gruppen im Issue: im Einsatz (externe Komponente) · gemergt, wartet auf eine stabile Version („kommt mit“, aus
Meilenstein bzw. Merge-Datum und den ESPHome-Releases geschätzt) · offen · beobachtete Issues mit den PRs, die sie
beheben oder erwähnen (aus dem Verlauf des Issues; ➕ = noch nicht in der Liste) · geschlossen ohne Merge · schon
stabil (eingeklappt). Die Ampel kommt aus der Spalte „Prio“ der Liste.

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


NUMMER = re.compile(r"github\.com/esphome/esphome/(?:pull|issues)/(\d+)")


def tabellen_zeilen() -> list[tuple[list[int], dict[str, str]]]:
    """Alle Tabellenzeilen der Liste (bis „Geprüft“): (Nummern, Spalte -> Inhalt).

    Die Nummern stehen in der Spalte „PR“ bzw. „Issue“ (sonst in der ersten Spalte)."""
    text = LISTE.read_text(encoding="utf-8").split("## Geprüft")[0]
    zeilen: list[tuple[list[int], dict[str, str]]] = []
    kopf: list[str] | None = None
    for zeile in text.splitlines():
        if not zeile.startswith("|"):
            kopf = None
            continue
        teile = [t.strip() for t in zeile.strip().strip("|").split("|")]
        if "Projekt" in teile:  # Kopfzeile einer Tabelle
            kopf = teile
            continue
        if kopf is None or set(zeile) <= set("|-: "):
            continue
        spalten = dict(zip(kopf, teile))
        quelle = spalten.get("PR") or spalten.get("Issue") or teile[0]
        if nummern := [int(n) for n in NUMMER.findall(quelle)]:
            zeilen.append((nummern, spalten))
    return zeilen


def spalte_aus_liste(name: str) -> dict[int, str]:
    """Nummer -> Inhalt einer Spalte (erste Tabelle, in der die Nummer steht)."""
    zuordnung: dict[int, str] = {}
    for nummern, spalten in tabellen_zeilen():
        for nr in nummern:
            if spalten.get(name):
                zuordnung.setdefault(nr, spalten[name])
    return zuordnung


def projekte_aus_liste() -> dict[int, str]:
    """Nummer -> Projekt(e), aus der Spalte „Projekt“ der Tabellen bzw. „(Projekt: …)“ bei Aufzählungen."""
    zuordnung = spalte_aus_liste("Projekt")
    text = LISTE.read_text(encoding="utf-8").split("## Geprüft")[0]
    for zeile in text.splitlines():
        if not zeile.startswith("|") and (m := re.search(r"\(Projekt: ([^)]+)\)", zeile)):
            for nr in NUMMER.findall(zeile):
                zuordnung.setdefault(int(nr), m.group(1).strip())
    return {nr: ("" if p in ("–", "-") else p) for nr, p in zuordnung.items()}


AMPEL = ("🔴", "🟡", "🟢")


def prio_aus_liste() -> dict[int, str]:
    """Nummer -> Ampel aus der Spalte „Prio“; Einträge unter „Achtung bei Updates“ bekommen ⚠️."""
    zuordnung = {nr: p for nr, p in spalte_aus_liste("Prio").items() if p in AMPEL}
    text = LISTE.read_text(encoding="utf-8")
    if "## Achtung" in text:
        achtung = text.split("## Achtung", 1)[1].split("\n## ", 1)[0]
        for nr in NUMMER.findall(achtung):
            zuordnung.setdefault(int(nr), "⚠️")
    return zuordnung


WAS_LAENGE = 90


def was_aus_liste() -> dict[int, str]:
    """Nummer -> kurze deutsche Beschreibung aus der Spalte „Was“ (bzw. „Komponente“)."""
    zuordnung: dict[int, str] = {}
    for nummern, spalten in tabellen_zeilen():
        text = spalten.get("Was") or spalten.get("Komponente") or ""
        text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text).replace("**", "").strip()
        if not text:
            continue
        if len(text) > WAS_LAENGE:
            text = text[: WAS_LAENGE - 1].rstrip() + "…"
        for nr in nummern:
            zuordnung.setdefault(nr, text)
    return zuordnung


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
    return {nr: k for nr, t in spalte_aus_liste("Nutzen").items() if (k := nutzen_kurz(t))}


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
    return {"titel": pr.get("title", ""), "zustand": zustand, "version": meilenstein, "art": "pull",
            "gemergt_am": pr.get("merged_at") or ""}


# ---------------------------------------------------------------------------
# ESPHome-Versionen: in welcher stabilen Version steckt ein gemergter PR, worauf wartet er?
# ---------------------------------------------------------------------------
VERSION = re.compile(r"^v?(\d{4})\.(\d{1,2})\.(\d+)(?:b(\d+))?$")


def version_tupel(text: str) -> tuple[int, int, int] | None:
    m = VERSION.match(text.strip())
    return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None


def naechste_monatsversion(basis: tuple[int, int, int]) -> str:
    jahr, monat, _ = basis
    return f"{jahr + 1}.1.0" if monat == 12 else f"{jahr}.{monat + 1}.0"


def versionen_holen() -> dict:
    """Stabile Version, laufende Beta und wann die Beta der stabilen Monatsversion begann (für PRs ohne Meilenstein)."""
    try:
        releases = anfrage("GET", "/repos/esphome/esphome/releases?per_page=40")
    except urllib.error.HTTPError as fehler:
        print(f"::warning::ESPHome-Versionen: {fehler}")
        return {}
    stabil = max((r for r in releases if not r.get("prerelease") and version_tupel(r.get("tag_name", ""))),
                 key=lambda r: version_tupel(r["tag_name"]), default=None)
    if stabil is None:
        return {}
    s = version_tupel(stabil["tag_name"])
    basis = (s[0], s[1], 0)
    # erste Beta der stabilen Monatsversion (z. B. 2026.12.0b1): was davor gemergt wurde, steckt drin
    betas_basis = [r for r in releases if r.get("prerelease") and version_tupel(r.get("tag_name", "")) == basis]
    schnitt = min((r["published_at"] for r in betas_basis), default=stabil.get("published_at", ""))
    neuere = [r for r in releases if r.get("prerelease") and (v := version_tupel(r.get("tag_name", ""))) and v > s]
    beta = max(neuere, key=lambda r: (version_tupel(r["tag_name"]), r["published_at"]), default=None)
    ergebnis = {"stabil": stabil["tag_name"].lstrip("v"), "stabil_tupel": s, "schnitt_stabil": schnitt}
    if beta:
        b = version_tupel(beta["tag_name"])
        ergebnis.update(beta=beta["tag_name"].lstrip("v"), beta_basis=f"{b[0]}.{b[1]}.{b[2]}",
                        beta_tupel=b,
                        schnitt_beta=min(r["published_at"] for r in releases
                                         if r.get("prerelease") and version_tupel(r.get("tag_name", "")) == b))
    return ergebnis


def freigabe(s: dict, v: dict) -> tuple[bool, str]:
    """(schon in einer stabilen Version?, Text) für einen gemergten PR."""
    if not v:
        return False, s.get("version") or "dev"
    meilenstein = version_tupel(s.get("version") or "")
    if meilenstein:
        if meilenstein <= v["stabil_tupel"]:
            return True, f"in {s['version']}"
        beta = " (Beta läuft)" if v.get("beta_tupel") == meilenstein else ""
        return False, f"kommt mit {s['version']}{beta}"
    gemergt = s.get("gemergt_am") or ""
    if gemergt and gemergt < v["schnitt_stabil"]:
        return True, f"in {v['stabil_tupel'][0]}.{v['stabil_tupel'][1]}.0 oder früher"
    if v.get("beta_basis"):
        if gemergt and gemergt < v["schnitt_beta"]:
            return False, f"dev → vermutlich {v['beta_basis']} (Beta läuft)"
        return False, f"dev → vermutlich {naechste_monatsversion(v['beta_tupel'])}"
    return False, f"dev → vermutlich {naechste_monatsversion(v['stabil_tupel'])}"


# ---------------------------------------------------------------------------
# Beobachtete Issues mit PRs abgleichen
# ---------------------------------------------------------------------------
def behebende_prs(nr: int) -> list[dict]:
    """PRs in esphome/esphome, die das Issue beheben wollen (laut Beschreibung) oder es erwähnen."""
    try:
        ereignisse = anfrage("GET", f"/repos/esphome/esphome/issues/{nr}/timeline?per_page=100")
    except urllib.error.HTTPError as fehler:
        print(f"::warning::Verlauf #{nr}: {fehler}")
        return []
    behebt = re.compile(
        rf"\b(?:fix(?:es|ed)?|close[sd]?|resolve[sd]?)\b\s*:?\s*(?:https://github\.com/esphome/esphome/issues/|#){nr}\b",
        re.IGNORECASE)
    gefunden: dict[int, dict] = {}
    for e in ereignisse:
        quelle = (e.get("source") or {}).get("issue") or {}
        if e.get("event") != "cross-referenced" or "pull_request" not in quelle:
            continue
        if (quelle.get("repository") or {}).get("full_name", "esphome/esphome") != "esphome/esphome":
            continue
        if quelle.get("pull_request", {}).get("merged_at"):
            zustand = "gemergt"
        elif quelle.get("state") == "closed":
            zustand = "geschlossen"
        else:
            zustand = "Entwurf" if quelle.get("draft") else "offen"
        gefunden[quelle["number"]] = {"nr": quelle["number"], "zustand": zustand,
                                      "behebt": bool(behebt.search(quelle.get("body") or ""))}
    return sorted(gefunden.values(), key=lambda p: (not p["behebt"], p["zustand"] == "geschlossen", -p["nr"]))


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


def min_version_im_repo() -> str:
    """Häufigste `min_version` der Geräte unter esphome/ (die meisten Geräte nutzen dieselbe)."""
    zaehler: dict[str, int] = {}
    for datei in Path("esphome").glob("*.yaml"):
        for v in re.findall(r"min_version:\s*\"?([\d.]+)", datei.read_text(encoding="utf-8", errors="ignore")):
            zaehler[v] = zaehler.get(v, 0) + 1
    return max(zaehler, key=lambda v: (zaehler[v], v)) if zaehler else ""


ZEILE_SORT = {"🔴": 0, "⚠️": 1, "🟡": 2, "🟢": 3}


def verweis(nr: int | str, s: dict) -> str:
    titel = s.get("titel", "").replace('"', "'").replace("|", "\\|")
    return f'[#{nr}](https://github.com/esphome/esphome/{s.get("art", "pull")}/{nr} "{titel}")'


def zelle(text: str) -> str:
    return (text or "–").replace("|", "\\|")


def tabelle(stand: dict[str, dict], versionen: dict, min_version: str) -> str:
    """Issue-Text: nach Stand gruppiert, je Gruppe nach Ampel sortiert."""
    gruppen: dict[str, list[tuple[str, dict]]] = {g: [] for g in
                                                  ("einsatz", "wartet", "offen", "issues", "stabil", "zu")}
    for nr, s in stand.items():
        if s["art"] == "issues":
            gruppen["issues"].append((nr, s))
        elif s["zustand"] == "gemergt":
            gruppen["stabil" if s.get("freigegeben") else "wartet"].append((nr, s))
        elif s["zustand"] == "geschlossen":
            gruppen["zu"].append((nr, s))
        elif s.get("im_einsatz"):
            gruppen["einsatz"].append((nr, s))
        else:
            gruppen["offen"].append((nr, s))
    for liste in gruppen.values():
        liste.sort(key=lambda e: (ZEILE_SORT.get(e[1].get("prio", ""), 4), int(e[0])))

    def zeilen(liste: list[tuple[str, dict]], spalte: str, wert) -> list[str]:
        kopf = [f"| | PR | Was | Projekt | {spalte} | Bei uns |", "|---|---|---|---|---|---|"]
        return kopf + [f"| {s.get('prio') or ''} | {verweis(nr, s)} | {zelle(s.get('was') or s['titel'])} "
                       f"| {zelle(s.get('projekt'))} | {zelle(wert(s))} | {zelle(s.get('bei_uns'))} |"
                       for nr, s in liste]

    teile = []
    if versionen:
        kopf = f"**ESPHome stabil:** {versionen['stabil']}"
        if versionen.get("beta"):
            kopf += f" · **Beta:** {versionen['beta']}"
        if min_version:
            kopf += f" · **`min_version` im Repo:** {min_version}"
        teile.append(kopf)
    teile.append("Ampel: 🔴 wichtig (externe Komponente erwägen, solange nicht stabil) · 🟡 nützlich · "
                 "🟢 nebenbei · ⚠️ ändert Verhalten beim Update. Maus über die Nummer zeigt den Originaltitel.")
    if gruppen["einsatz"]:
        teile += ["### Im Einsatz als externe Komponente", "\n".join(zeilen(gruppen["einsatz"], "Stand",
                  lambda s: s["zustand"] + (f" · Meilenstein {s['version']}" if s["version"] else "")))]
    if gruppen["wartet"]:
        teile += ["### Gemergt – wartet auf eine stabile Version",
                  "In ESPHome dev schon drin (unsere Tests), für Nutzer mit stabiler Version oder `min_version` "
                  "erst ab der genannten Version.",
                  "\n".join(zeilen(gruppen["wartet"], "kommt mit", lambda s: s.get("freigabe", "")))]
    if gruppen["offen"]:
        teile += ["### Offen", "\n".join(zeilen(gruppen["offen"], "Stand",
                  lambda s: s["zustand"] + (f" · Meilenstein {s['version']}" if s["version"] else "")))]
    if gruppen["issues"]:
        kopf = ["| | Issue | Was | Projekt | Stand | PRs dazu |", "|---|---|---|---|---|---|"]
        teile += ["### Beobachtete Issues", "\n".join(kopf + [
            f"| {s.get('prio') or ''} | {verweis(nr, s)} | {zelle(s.get('was') or s['titel'])} "
            f"| {zelle(s.get('projekt'))} | {zelle(s['zustand'])} | {zelle(s.get('fix_prs'))} |"
            for nr, s in gruppen["issues"]])]
    if gruppen["zu"]:
        teile += ["### Geschlossen ohne Merge – aus der Liste nehmen oder Nachfolger suchen",
                  "\n".join(zeilen(gruppen["zu"], "Stand", lambda s: s["zustand"]))]
    if gruppen["stabil"]:
        teile += [f"<details><summary>Schon in einer stabilen Version ({len(gruppen['stabil'])})</summary>\n",
                  "\n".join(zeilen(gruppen["stabil"], "Version", lambda s: s.get("freigabe", ""))),
                  "\n</details>"]
    return "\n\n".join(teile)


def fix_prs_text(prs: list[dict], bekannt: set[int]) -> str:
    """„Fix: #123 (offen) ➕“ – ➕ = noch nicht in docs/esphome-prs.md."""
    if not prs:
        return "–"
    teile = []
    for p in prs[:4]:
        neu = "" if p["nr"] in bekannt else " ➕"
        art = "Fix" if p["behebt"] else "erwähnt"
        teile.append(f"{art}: [#{p['nr']}](https://github.com/esphome/esphome/pull/{p['nr']}) ({p['zustand']}){neu}")
    return "<br>".join(teile)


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
    projekte, nutzen, prio, was = projekte_aus_liste(), nutzen_aus_liste(), prio_aus_liste(), was_aus_liste()
    versionen, min_version = versionen_holen(), min_version_im_repo()
    bekannt = {int(n) for n in stand} | {int(n) for n in re.findall(r"#(\d{4,6})", LISTE.read_text(encoding="utf-8"))}
    for nr, s in stand.items():
        n = int(nr)
        s["bei_uns"] = bei_uns(n, repo, prs, dev, nutzen)
        s["projekt"], s["prio"], s["was"] = projekte.get(n, ""), prio.get(n, ""), was.get(n, "")
        s["im_einsatz"] = n in repo
        if s["zustand"] == "gemergt":
            s["freigegeben"], s["freigabe"] = freigabe(s, versionen)
            if s["freigegeben"] and n in repo:
                s["bei_uns"] += " · ✅ stabil – externe Komponente kann raus (`min_version` prüfen)"
            # genutzt, aber ohne externe Komponente: geht nur mit ESPHome dev bzw. ab der Version
            if not s["freigegeben"] and n not in repo and nutzen.get(n, "").lower().startswith("genutzt"):
                s["bei_uns"] += f" · ⚠️ braucht {s['freigabe'].split('→')[-1].replace('vermutlich', '').strip()}" \
                                + (f", `min_version` {min_version} reicht nicht" if min_version else "")
        if s["art"] == "issues":
            fixe = behebende_prs(n)
            s["fix_prs"] = fix_prs_text(fixe, bekannt)
            s["fix_nummern"] = [p["nr"] for p in fixe if p["behebt"]]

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
        link = f"[#{nr}](https://github.com/esphome/esphome/{s['art']}/{nr})"
        alt = vorher.get(nr)
        if alt is None:
            if vorher:
                aenderungen.append(f"- neu in der Liste: {link} ({s['zustand']})")
            continue
        if alt["zustand"] != s["zustand"] or alt.get("version") != s["version"]:
            version = f" → **{s['freigabe'] if s.get('freigabe') else s['version']}**" if s["version"] else ""
            aenderungen.append(f"- {s.get('prio', '')} {link} {s['titel']}: {alt['zustand']} → **{s['zustand']}**{version}".replace("-  ", "- "))
        elif s.get("freigegeben") and alt.get("freigegeben") is False:
            aenderungen.append(f"- {s.get('prio', '')} {link} jetzt **stabil** ({s['freigabe']}): externe Komponente "
                               "bzw. `esphome-dev`-Änderung kann nach `main`, ggf. `min_version` anheben".replace("-  ", "- "))
        for fix in set(s.get("fix_nummern", [])) - set(alt.get("fix_nummern", [])):
            aenderungen.append(f"- {link} {s['titel']}: neuer Fix-PR [#{fix}](https://github.com/esphome/esphome/pull/{fix})"
                               + ("" if fix in bekannt else " – noch nicht in der Liste"))

    gespeichert = ("titel", "zustand", "version", "art", "freigegeben", "fix_nummern")
    koerper = (
        "Automatisch gepflegt von `.github/workflows/esphome-prs.yml` aus `docs/esphome-prs.md` "
        "(dort auch die Ampel und was bei einem Merge zu tun ist).\n\n"
        + tabelle(stand, versionen, min_version)
        + f"\n\n**Mit ESPHome dev ausprobieren:** Branch [`{DEV_BRANCH}`](https://github.com/{REPO}/tree/{DEV_BRANCH}) "
        "enthält alle Änderungen, die eine neuere ESPHome-Version brauchen. Zurück zur stabilen Version: "
        "ESPHome-App wieder auf stable stellen und den Stand von `main` kopieren.\n"
        + f"\n{STAND_ANFANG}{json.dumps({k: {x: y for x, y in v.items() if x in gespeichert} for k, v in stand.items()}, ensure_ascii=False)}{STAND_ENDE}\n"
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
