#!/usr/bin/env python3
"""Neue ESPHome-PRs finden, die für unsere Geräte interessant sein könnten.

Geht alle PRs von esphome/esphome durch, die seit dem letzten Lauf neu dazugekommen sind, und prüft,
ob sie eine Komponente ändern, die wir nutzen (Liste KOMPONENTEN) oder ein Stichwort im Titel tragen.
Treffer, die noch nicht in docs/esphome-prs.md stehen, kommen als Kommentar ins Issue
„ESPHome-PRs: Stand“ (Label esphome-prs) – das ist der Eingang; was davon wirklich passt, wird von Hand
(oder von Claude) in docs/esphome-prs.md übernommen und erscheint dann in der Tabelle des Issues.

Die zuletzt geprüfte PR-Nummer steht unsichtbar im letzten Kandidaten-Kommentar (<!-- neu:bis=… -->).
Beim ersten Lauf werden die PRs der letzten TAGE_ERSTER_LAUF Tage geprüft.

Umgebung: GITHUB_TOKEN, GITHUB_REPOSITORY (setzt GitHub Actions).
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.github.com"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
REPO = os.environ.get("GITHUB_REPOSITORY", "")
UPSTREAM = "esphome/esphome"
LABEL = "esphome-prs"
LISTE = Path("docs/esphome-prs.md")
MARKE = re.compile(r"<!-- neu:bis=(\d+) -->")
RELEASE = re.compile(r"^\d{4}\.\d+")
TAGE_ERSTER_LAUF = 7
MAX_PRS = 150  # Schutz gegen sehr viele API-Aufrufe pro Lauf

# Komponenten, die in unseren Geräten stecken (esphome/components/<name>/)
KOMPONENTEN = {
    # Anzeige
    "lvgl", "mipi_dsi", "mipi_rgb", "mipi_spi", "display", "image", "online_image", "runtime_image",
    "font", "gt911", "touchscreen", "esp32_camera", "camera", "jpeg",
    # Ton
    "audio", "audio_file", "audio_http", "media_source", "media_player", "speaker", "speaker_source",
    "mixer", "resampler", "router", "i2s_audio", "es8311", "sendspin", "micro_wake_word",
    "voice_assistant", "microphone", "usb_audio", "usb_host", "audio_analyzer", "speaker_level",
    # Plattform / Funk
    "esp32", "esp32_hosted", "psram", "esp_ldo", "esp32_ble", "esp32_ble_tracker", "bluetooth_proxy",
    "espnow", "openthread", "nrf52", "zephyr", "wifi", "ota", "web_server", "web_server_idf",
    "web_server_base", "http_request", "api",
    # Sensoren / Ausgänge
    "ld2410", "pca9685", "ledc", "sd_mmc_card",
}
# Stichwörter im Titel (klein geschrieben), auch wenn keine der Komponenten oben betroffen ist
STICHWOERTER = ("esp32-p4", "esp32p4", " p4", "sdmmc", "sd card", "sd_card", "ppa", "h264", "mjpeg", "csi")


def anfrage(methode: str, pfad: str, daten: dict | None = None) -> dict | list:
    req = urllib.request.Request(API + pfad, method=methode)
    req.add_header("Accept", "application/vnd.github+json")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    if daten is not None:
        req.data = json.dumps(daten).encode()
        req.add_header("Content-Type", "application/json")
    for versuch in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as antwort:
                return json.loads(antwort.read() or b"{}")
        except urllib.error.HTTPError as fehler:  # GitHub antwortet gelegentlich mit 502/503
            if fehler.code < 500 or versuch == 2:
                raise
            time.sleep(5 * (versuch + 1))
    return {}


def bekannte_nummern() -> set[int]:
    return {int(n) for n in re.findall(r"#(\d{4,6})", LISTE.read_text(encoding="utf-8"))}


def issue_finden() -> dict | None:
    issues = anfrage("GET", f"/repos/{REPO}/issues?labels={LABEL}&state=all&per_page=10")
    return issues[0] if issues else None


def letzter_stand(issue_nr: int) -> tuple[int | None, dict | None]:
    """Zuletzt geprüfte PR-Nummer und der Kommentar, in dem sie steht."""
    seite = 1
    bis: int | None = None
    kommentar: dict | None = None
    while True:
        kommentare = anfrage("GET", f"/repos/{REPO}/issues/{issue_nr}/comments?per_page=100&page={seite}")
        for k in kommentare:
            if m := MARKE.search(k.get("body") or ""):
                bis, kommentar = int(m.group(1)), k
        if len(kommentare) < 100:
            return bis, kommentar
        seite += 1


def neue_prs(bis: int | None) -> list[dict]:
    """Offene und geschlossene PRs, neuer als `bis` (bzw. jünger als TAGE_ERSTER_LAUF Tage)."""
    grenze = dt.datetime.now(dt.UTC) - dt.timedelta(days=TAGE_ERSTER_LAUF)
    gefunden: list[dict] = []
    seite = 1
    while len(gefunden) < MAX_PRS:
        prs = anfrage("GET", f"/repos/{UPSTREAM}/pulls?state=all&sort=created&direction=desc&per_page=100&page={seite}")
        if not prs:
            break
        for pr in prs:
            erstellt = dt.datetime.fromisoformat(pr["created_at"].replace("Z", "+00:00"))
            if (bis is not None and pr["number"] <= bis) or (bis is None and erstellt < grenze):
                return gefunden
            gefunden.append(pr)
        seite += 1
    return gefunden


def komponenten(nr: int) -> set[str]:
    teile: set[str] = set()
    for f in anfrage("GET", f"/repos/{UPSTREAM}/pulls/{nr}/files?per_page=100"):
        if m := re.match(r"esphome/components/([^/]+)/", f["filename"]):
            teile.add(m.group(1))
    return teile


def meilenstein(nr: int) -> None:
    """Alle PRs und Issues eines ESPHome-Meilensteins (offen und geschlossen) mit Komponenten auflisten."""
    m = anfrage("GET", f"/repos/{UPSTREAM}/milestones/{nr}")
    print(f"===== Meilenstein {m['title']}: {m['open_issues']} offen, {m['closed_issues']} geschlossen")
    seite = 1
    while True:
        q = urllib.parse.quote(f'repo:{UPSTREAM} milestone:"{m["title"]}"')
        antwort = anfrage("GET", f"/search/issues?q={q}&per_page=100&page={seite}")
        teil = antwort.get("items", [])
        if seite == 1 and not teil:
            alt = anfrage("GET", f"/repos/{UPSTREAM}/issues?milestone={nr}&state=all&per_page=100")
            print(f"(Suche: {antwort.get('total_count')} Treffer, Issues-Liste: {len(alt)} Einträge)")
            teil = alt
        for e in teil:
            if "pull_request" in e:
                stand = "gemergt" if e["pull_request"].get("merged_at") else e["state"]
                komp = ", ".join(sorted(komponenten(e["number"]))) or "-"
            else:
                stand, komp = e["state"], "-"
            print(f"#{e['number']} [{stand}] {e['title']} | {komp}")
        if len(teil) < 100:
            break
        seite += 1
    print()


def zeigen(eingaben: list[str]) -> int:
    """Nur ausgeben: Titel, Stand, Komponenten und Beschreibung einzelner PRs oder Issues (fürs Log).

    "24628" = esphome/esphome, "backlog#223" = esphome/backlog, "m633" = ganzer Meilenstein.
    """
    for eingabe in eingaben:
        if eingabe.startswith("m"):
            meilenstein(int(eingabe[1:]))
            continue
        repo, _, nr_text = eingabe.rpartition("#")
        quelle = f"esphome/{repo}" if repo else UPSTREAM
        nr = int(nr_text)
        eintrag = anfrage("GET", f"/repos/{quelle}/issues/{nr}")
        ist_pr = "pull_request" in eintrag
        if ist_pr:
            pr = anfrage("GET", f"/repos/{quelle}/pulls/{nr}")
            stand = "gemergt" if pr.get("merged_at") else pr["state"] + (" (Entwurf)" if pr.get("draft") else "")
        else:
            stand = eintrag["state"] + (f" ({eintrag['state_reason']})" if eintrag.get("state_reason") else "")
        art = "PR" if ist_pr else "Issue"
        labels = ", ".join(l["name"] for l in eintrag.get("labels", []))
        print(f"===== {art} {quelle}#{nr} {eintrag['title']} [{stand}] von {eintrag['user']['login']}"
              f" – {eintrag.get('comments', 0)} Kommentare, aktualisiert {eintrag['updated_at'][:10]}")
        if labels:
            print("Labels:", labels)
        if eintrag.get("milestone"):
            print("Meilenstein:", eintrag["milestone"]["title"])
        if ist_pr and quelle == UPSTREAM:
            print("Komponenten:", ", ".join(sorted(komponenten(nr))) or "-")
        print((eintrag.get("body") or "").strip()[:2500])
        if not ist_pr and eintrag.get("comments"):
            kommentare = anfrage("GET", f"/repos/{quelle}/issues/{nr}/comments?per_page=100")
            for k in kommentare[-4:]:
                print(f"--- Kommentar {k['user']['login']} {k['created_at'][:10]}:")
                print((k.get("body") or "").strip()[:800])
        print()
    return 0


def main() -> int:
    if len(sys.argv) > 1:
        return zeigen([n.lstrip("#") for n in sys.argv[1:]])
    if not REPO:
        print("GITHUB_REPOSITORY fehlt", file=sys.stderr)
        return 1
    issue = issue_finden()
    if issue is None:
        print("Issue mit Label esphome-prs fehlt – erst den Workflow „ESPHome-PRs“ laufen lassen")
        return 0
    bis, marke_kommentar = letzter_stand(issue["number"])
    prs = neue_prs(bis)
    if not prs:
        print("keine neuen PRs")
        return 0
    bekannt = bekannte_nummern()
    treffer: list[str] = []
    for pr in sorted(prs, key=lambda p: p["number"]):
        # nur offene PRs (gemergte kommen ohnehin mit dem nächsten Update), keine Release-PRs
        if pr["number"] in bekannt or pr["state"] != "open" or RELEASE.match(pr["title"]):
            continue
        titel = pr["title"]
        teile = komponenten(pr["number"])
        passend = sorted(teile & KOMPONENTEN)
        wort = any(w in f" {titel.lower()}" for w in STICHWOERTER)
        if not passend and not wort:
            continue
        stand = "Entwurf" if pr.get("draft") else "offen"
        wo = ", ".join(f"`{t}`" for t in passend) or "Stichwort im Titel"
        treffer.append(f"- [ ] [#{pr['number']}]({pr['html_url']}) {titel} – {wo} ({stand})")
        print(treffer[-1])
    neuester = max(p["number"] for p in prs)
    if treffer:
        text = (
            "### Neue ESPHome-PRs, die passen könnten\n\n"
            "Automatisch gefunden (Komponente oder Stichwort). Was wirklich passt, in `docs/esphome-prs.md` "
            "übernehmen – dann erscheint es in der Tabelle oben.\n\n" + "\n".join(treffer) + f"\n\n<!-- neu:bis={neuester} -->"
        )
    elif marke_kommentar is not None:
        # Keine Treffer: Stand still im letzten Kandidaten-Kommentar nachziehen (Bearbeiten benachrichtigt nicht)
        body = MARKE.sub(f"<!-- neu:bis={neuester} -->", marke_kommentar["body"])
        anfrage("PATCH", f"/repos/{REPO}/issues/comments/{marke_kommentar['id']}", {"body": body})
        print(f"keine Treffer unter {len(prs)} neuen PRs, Stand jetzt #{neuester}")
        return 0
    else:
        text = f"Beobachtung neuer ESPHome-PRs gestartet (bis #{neuester} geprüft, keine Treffer).\n\n<!-- neu:bis={neuester} -->"
    anfrage("POST", f"/repos/{REPO}/issues/{issue['number']}/comments", {"body": text})
    return 0


if __name__ == "__main__":
    sys.exit(main())
