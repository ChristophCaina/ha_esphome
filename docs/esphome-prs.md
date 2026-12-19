# ESPHome-PRs im Blick

Offene Pull Requests im ESPHome-Projekt, die wir nutzen oder später nutzen wollen.
Bei jedem ESPHome-Update kurz prüfen: gemergt? In welcher Version (Release Notes)?

Stand: 19.12.2026, gebaut wird mit ESPHome 2026.12.0.

## Im Einsatz (als externe Komponente)

| PR | Komponente | Wo | Wenn gemergt und in einer Version |
|---|---|---|---|
| [#23803](https://github.com/esphome/esphome/pull/23803) | `speaker_level` – Pegelmesser für Lautsprecher | Konsole: `projects/enterprise/audio_pegel.yaml` (Signalbalken auf COMM) | Block `external_components` in `audio_pegel.yaml` löschen, `min_version` im Gerät anheben |

Hinweis: Die externe Komponente holt den PR-Stand täglich neu (`refresh: 1d`). Bricht der Build plötzlich
an `speaker_level`, hat sich der PR geändert – dann hier nachsehen.

## Vorgemerkt (noch nicht eingebaut)

| PR | Was | Für uns | Wann einbauen |
|---|---|---|---|
| [#23798](https://github.com/esphome/esphome/pull/23798) | `voice_assistant`: „Stopp“ wertet das Gesagte noch aus, neue Aktion `voice_assistant.cancel` | Konsole (`sprache.yaml`): Abbruch-Stellen auf `cancel` umstellen | erst mit einer ESPHome-Version, die ihn enthält – braucht neueren Kern als 2026.12.0 (als externe Komponente nicht baubar, getestet 19.12.) |
| [#23454](https://github.com/esphome/esphome/pull/23454) | `micro_wake_word`: kein Hängen beim OTA-Update während der Erkennung | Konsole, Voice PE | nur falls OTA-Updates hängen/abbrechen |
| [#24576](https://github.com/esphome/esphome/pull/24576) | `usb_audio`: Gerät per VID/PID wählen | Konsole (`audio_usb_media.yaml`) | sobald ein zweites USB-Audiogerät dazukommt |
| [#24568](https://github.com/esphome/esphome/pull/24568) | `usb_host` `dual_port`: beide USB-Anschlüsse des P4 als Host (ersetzt #24368) | Konsole | nur wenn der zweite USB-Anschluss des CrowPanels am P4 hängt (Schaltplan prüfen); ändert den Kern → erst nach dem Merge |
| [#24068](https://github.com/esphome/esphome/pull/24068) / [#24364](https://github.com/esphome/esphome/pull/24364) | `usb_devices`: angeschlossene USB-Geräte und belegte Host-Kanäle als Diagnose | Konsole | wenn USB-Audio wieder Probleme macht |
| [#23990](https://github.com/esphome/esphome/pull/23990) | `dyplayer`: DY-Player-Soundmodule (DY-SV17F) | Konsole v2 (`docs/enterprise/idee-konsole-v2.md`) | wenn Effekt-Sounds ins Modell wandern |
| [#23799](https://github.com/esphome/esphome/pull/23799) | `lvgl_ortho`: schnellere LVGL-Darstellung auf dem P4 | Konsole / Konsole v2 | erst nach dem Merge (baut tief an `mipi_dsi` um) |

## Geprüft, für uns ohne Nutzen

- #23850 (`speaker`-Media-Player-Pipeline) – wir nutzen `speaker_source`
- #24574 (PDM-Mikro, nur klassischer ESP32), #24565 (USB-Steuerpakete für Webcams),
  #24389 (Thread mit externem Funkchip), #24305 / #24452 (interne Umbauten)
