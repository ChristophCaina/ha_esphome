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

## Projekte mit eigener Doku

- [Enterprise-D – LCARS-Konsole (CrowPanel 9")](docs/enterprise/README.md): Funktionen, Seiten mit Vorschau, Bedienung, HA-Aktionen, FAQ
- [TWOTW-Player – „The War of the Worlds“](docs/twotw/README.md): Funktionen, Bedienung, Hardware, FAQ
- [Leuchtkugel – LED-Fuß für Glaskugel](docs/leuchtkugel/konzept.md): Konzept, Schaltung, Bauplan (noch nicht gebaut)
