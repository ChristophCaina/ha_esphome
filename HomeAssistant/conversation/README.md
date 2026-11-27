# Schiffscomputer – Sprachassistent mit Gemini

Vorlagen für den Sprachassistenten „StarTrek Bridge“ (Google Gemini) in Home Assistant.
Die Dateien werden **nicht automatisch** geladen – Inhalte bei Bedarf in HA übernehmen.

| Datei | Wofür | Stand |
|---|---|---|
| `anweisungen.txt` | Rolle + Glossar (Replikatoren, Shuttles …) für das Feld „Anweisungen“ des Gemini-Agenten | fertig |
| `skripte/wettervorhersage.yaml` | Werkzeug: Vorhersage für morgen / die nächsten Tage | fertig (Wetter-Entität prüfen) |
| `skripte/replikator_tee.yaml` | Werkzeug: Tee an der BRU M2 (bru.brew, Profile, Rückfrage) | fertig für BRU M2 Küche |
| `skripte/replikator_kaffee.yaml` | Werkzeug: Kaffee am Siemens EQ (HomeConnect Alt, einschalten, Rückfrage) | fertig – Füllstand-Helfer prüfen |
| `skripte/hauptschirm.yaml` | Werkzeug: Titel/Text/Bild auf der Enterprise-Konsole | vorbereitet – braucht Konsolen-Update |
| `automationen/tee_earl_grey.yaml` | „Tee, Earl Grey, heiß“ als fester lokaler Satz (ohne Gemini, schnell) | braucht `replikator_tee` |

## Einrichtung

1. **Agent:** Einstellungen → Geräte & Dienste → Google Gemini → Agent → Zahnrad
   - Anweisungen: Inhalt von `anweisungen.txt`
   - AI-Tools: nur **Device control** (ESPHome Device Builder aus lassen)
   - „Empfohlene Modelleinstellungen“ aus → Flash-Modell, Thinking so niedrig wie möglich (sonst dauern Antworten sehr lange)
2. **Pipeline „StarTrek Bridge“:** Sprache-zu-Text Home Assistant Link, „Befehle lokal bevorzugen“ an.
3. **Skripte:** Einstellungen → Automationen & Szenen → Skripte → Neues Skript → YAML bearbeiten → Datei einfügen,
   Stellen mit `ANPASSEN` prüfen, speichern.
4. **Freigeben:** Einstellungen → Sprachassistenten → Entitäten freigeben → Skripte (und Wetter, Drucker-, Auto-Sensoren) freigeben.
   Die Skript-Beschreibung sagt Gemini, wann es das Werkzeug benutzt.
5. **Aliasse statt Umbenennen:** z. B. Enyaq → „Shuttle Enyaq“, Drucker → „Industriereplikator 1“
   (Entitäten freigeben → Entität antippen → Aliasse). Dashboards und Automationen behalten die echten Namen.

## Status-Rückgabe

Die Skripte liefern einen nüchternen Status zurück (`gestartet`, `aus`, `wasser_leer` …).
Gemini übersetzt ihn mit dem Glossar aus den Anweisungen, z. B. „Rohstoffreservoir des Replikators erschöpft“.
Nur der feste lokale Satz (`tee_earl_grey.yaml`) formuliert selbst, weil dort Gemini nicht beteiligt ist.

## Hauptschirm-Bilder

- **Bibliothek:** eigene Bilder nach `/config/www/lcars/` (z. B. `phoenix.png`), Namen im Skript `hauptschirm.yaml` unter `bild` eintragen.
  Abrufbar unter `/local/lcars/…` – sofort, ohne API-Kosten.
- **KI-Bild:** nur wenn nichts Passendes in der Bibliothek liegt; `ai_task.generate_image` mit Google AI Task.
  Erzeugte Bilder bleiben im Medienordner liegen – gelegentlich mit `ai_task.clear_images` aufräumen.
