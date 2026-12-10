# homeassistant_esphome

Christophs ESPHome-Geräte und alles, was in Home Assistant dazugehört.

| Ordner | Inhalt | Wohin |
|---|---|---|
| `esphome/` | Geräte (`*.yaml`) und Pakete: `boards/` (pro Board), `common/` (geteilt), `projects/<name>/` (gehört zu einem Projekt, z. B. `projects/teelicht/`, `projects/enterprise/`) | **Inhalt 1:1 nach `/config/esphome/`** kopieren (`secrets.yaml` bleibt dort, nie ins Repo) |
| `HomeAssistant/` | HA-Seite: Skripte, Automationen, Assist-Anweisungen, Dashboards, Wandtablet | jeweils von Hand in HA übernehmen (Hinweise in den Dateien) |
| `tools/` | Python-Skripte, die Dateien für `esphome/` bzw. `HomeAssistant/` erzeugen | nur im Repo, Aufruf aus dem Repo-Stamm |
| `docs/` | Hintergrund, Referenzen, Hardware-Notizen | nur im Repo |

Prüfen eines Geräts lokal: `cd esphome && esphome config <gerät>.yaml`

## Projekte mit eigener Doku

- [Enterprise-D – LCARS-Konsole (CrowPanel 9")](docs/enterprise/README.md): Funktionen, Seiten mit Vorschau, Bedienung, HA-Aktionen
