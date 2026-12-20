# CI: ESPHome-Prüfung

Workflow: `.github/workflows/esphome.yml`

| Wann | Was |
|---|---|
| jeder nicht-als-Entwurf markierte PR (öffnet, aktualisiert, neu geöffnet, bereit zur Prüfung) | YAML-Wächter (yamllint, keine `secrets.yaml`, keine Passwörter im Klartext) und `esphome config` für **jedes** Gerät in `esphome/` |
| auf Anforderung | `esphome compile` – im Actions-Tab „ESPHome“ → *Run workflow* (Gerät wählbar) oder Label **`build`** am PR |

**Fehlende Medien sind kein Fehler.** Grafiken, Sounds, SVGs und Schriften, die nur lokal in
`/config/esphome` liegen, ersetzt `esphome_pruefen.py` durch Platzhalter (`platzhalter/`) und meldet
sie als Hinweis – die Liste im Hinweis ist zugleich die Checkliste, was lokal vorhanden sein muss.
Jeder andere Fehler (YAML, Schema, fehlende Include-Datei, falscher Pfad zu einer YAML) schlägt fehl.

**Geheimnisse:** Die Prüfung erzeugt eine `secrets.yaml` mit Fantasiewerten im richtigen Format
(Schlüssel base64, Thread-Werte hex, `thread_tlv` über `tools/thread/thread_tlv.py`).

**Kompilieren mit Platzhaltern:** findet Fehler in Lambdas/C++, die `config` nicht sieht.
Die Firmware-Größe ist dabei nicht aussagekräftig (echte Sounds/Bilder fehlen).

Lokal:

```bash
pip install "esphome==2026.12.1" cairosvg
python3 tools/ci/esphome_pruefen.py                                   # alle Geräte, config
python3 tools/ci/esphome_pruefen.py enterprise_control_panel.yaml --compile
```

## esphome_prs_stand.py

Pflegt das Issue „ESPHome-PRs: Stand“ (Label `esphome-prs`) aus `docs/esphome-prs.md`: täglich per
`.github/workflows/esphome-prs.yml`, von Hand im Actions-Tab „ESPHome-PRs“ → „Run workflow“.
Nur bei Änderungen (gemergt, geschlossen, neue Version) kommt ein Kommentar und damit eine Benachrichtigung.
