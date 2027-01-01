# homeassistant_esphome

Christophs ESPHome-Geräte und alles, was in Home Assistant dazugehört.

| Ordner | Inhalt | Wohin |
|---|---|---|
| `esphome/` | Geräte (`*.yaml`) und Pakete: `boards/` (pro Board), `common/` (geteilt), `projects/<name>/` (gehört zu einem Projekt, z. B. `projects/teelicht/`, `projects/enterprise/`) | **Inhalt 1:1 nach `/config/esphome/`** kopieren (`secrets.yaml` bleibt dort, nie ins Repo) |
| `HomeAssistant/` | HA-Seite: Skripte, Automationen, Assist-Anweisungen, Dashboards, Wandtablet | jeweils von Hand in HA übernehmen (Hinweise in den Dateien) |
| `tools/` | Python-Skripte, die Dateien für `esphome/` bzw. `HomeAssistant/` erzeugen | nur im Repo, Aufruf aus dem Repo-Stamm |
| `hardware/` | CAD-, STL- und Stücklistendaten für die Hardware-Projekte | nur im Repo |
| `docs/` | Hintergrund, Referenzen, Hardware-Notizen | nur im Repo |

Lokale Prüfung aller Geräte mit der CI-freien, tempbasierten Arbeitskopie:
`python3 tools/ci/esphome_pruefen.py`

Für ein einzelnes Gerät zusätzlich kompilieren:
`python3 tools/ci/esphome_pruefen.py enterprise-control-panel.yaml --compile`

Die Prüfung verwendet die ESPHome-Version aus `.github/workflows/esphome.yml` (Standardeinstellung:
2026.12.2). Alternativ reicht die direkte Prüfung eines Geräts:
`cd esphome && esphome config <gerät>.yaml`

## Projektversion

Jedes Gerät meldet eine Version `<ESPHome-Mindestversion>-<BuildNo>`, z. B. `2026.12.0-3`
(`esphome/common/projekt.yaml`). Home Assistant zeigt sie in den Geräteinfos, die Konsole zusätzlich unter
EINSTELLUNGEN → DIAGNOSE.

- **ESPHome-Mindestversion:** die Substitution `min_version` (Gerätedatei oder `common/base.yaml`), geht auch in
  `esphome: min_version`
- **BuildNo:** `build_nr` in `esphome/projects/<p>/version.yaml`, bei einzelnen Geräten in der Gerätedatei –
  bei jedem PR erhöhen, der das Gerät ändert; zählt weiter, wenn sich die ESPHome-Version ändert.
  Der Workflow „Version“ schreibt einen Hinweis in den PR, wenn sie fehlt.
- **Test-Stand:** Der Branch `test-stand` hängt `+test.<commit> (#PRs)` an, z. B.
  `2026.12.0-3+test.a1b2c3d (#319, #324)` (`esphome/common/build.yaml`).

Der Voice PE behält die Projektangabe aus dem Paket von Nabu Casa.

## Projekte mit eigener Doku

- [Enterprise-D – LCARS-Konsole (CrowPanel 9")](docs/enterprise/README.md): Funktionen, Seiten mit Vorschau, Bedienung, HA-Aktionen, FAQ
- [TWOTW-Player – „The War of the Worlds“](docs/twotw/README.md): Funktionen, Bedienung, Hardware, FAQ
- [Orbit – Player mit rundem Display und Drehring](docs/orbit/README.md): Funktionen, Bedienung, Hardware, FAQ – dazu eine [Bedienungsanleitung](docs/orbit/bedienungsanleitung.md) mit allen Bildschirmen (auch als PDF)
- [Leuchtkugel – LED-Fuß für Glaskugel](docs/leuchtkugel/konzept.md): Konzept, Schaltung, Bauplan (noch nicht gebaut)
