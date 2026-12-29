# Music Assistant – Vorlagen für die Player

| Datei | Wofür | Stand |
|---|---|---|
| `ma_bibliothek.yaml` | Skript `script.ma_bibliothek`: kurze Liste aus der Bibliothek (Alben, Playlists, Künstler, Radio, Titel) für die ESPHome-Player | Entwurf, ungetestet |

## Einrichtung

1. Einstellungen → Automationen & Szenen → Skripte → Neues Skript → YAML bearbeiten → Datei einfügen.
2. Speichern mit der ID `ma_bibliothek`.
3. Beim Gerät in der ESPHome-Integration „Aktionen in Home Assistant ausführen erlauben“ einschalten
   (Einstellungen → Geräte & Dienste → ESPHome → Gerät → Zahnrad).

Probe ohne Gerät: Entwicklerwerkzeuge → Aktionen → „MA Bibliothek“ → Typ `album` → „Aktion ausführen“ zeigt die Antwort.

Eine Ebene tiefer (Künstler → Alben, Album → Titel): zusätzlich `uri` (aus einer Antwort, z. B. `library://artist/1`)
und `player` (Music-Assistant-Player) angeben. Das Skript nutzt dann `media_player.browse_media`.

Auf dem Gerät: Paket `esphome/common/ma_bibliothek.yaml`.
