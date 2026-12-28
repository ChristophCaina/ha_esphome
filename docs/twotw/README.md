# TWOTW-Player – „The War of the Worlds“

Ein runder Musikplayer im Steampunk-Rahmen, passend zu Jeff Waynes „The War of the Worlds“. Er spielt Musik
aus Music Assistant, zeigt das Albumcover rund im Kreis, hört auf ein Aufwachwort und lässt die Augen der
Martian Handling Machine leuchten.

| Gerät | Datei | Stand |
|---|---|---|
| **Prototyp:** ESP32-S3-Box3 mit SENSOR-Fuß | [`esphome/twotw-player-box3.yaml`](../../esphome/twotw-player-box3.yaml) | läuft, hier wird entwickelt |
| **Ziel:** Waveshare ESP32-S3-Touch-AMOLED-1.75 (466 × 466, rund) | [`esphome/twotw-player.yaml`](../../esphome/twotw-player.yaml) | Entwurf, Board noch nicht getestet |

Projektpakete: [`esphome/projects/twotw/`](../../esphome/projects/twotw/). Beide Geräte nutzen dieselben Pakete,
nur Board, Bildschirmgröße und Pins unterscheiden sich. Die Oberfläche ist für den runden Bildschirm gebaut;
auf der Box3 (320 × 240) erscheint sie verkleinert im Kreis.

---

## Inhalt

- [Funktionen im Überblick](#funktionen-im-überblick)
- [Bedienung](#bedienung)
- [Home Assistant](#home-assistant)
- [Hardware](#hardware)
- [Aufbau der Dateien](#aufbau-der-dateien)
- [Installation](#installation)
- [In Arbeit (offene PRs)](#in-arbeit-offene-prs)
- [FAQ](#faq)

---

## Funktionen im Überblick

| Bereich | Was der Player kann | Paket |
|---|---|---|
| **Uhr** | In Ruhe: Uhrzeit und Datum vor dem Mars im Ring. Gegen Einbrennen wandert die Uhr jede Minute ein paar Pixel | `ui.yaml` |
| **Musik** | Music-Assistant-Player über Sendspin: Cover füllt den Kreis, darüber ein dunkler Verlauf mit Titel, Interpret, Fortschritt und den Tasten Zurück / Play-Pause / Vor. Ohne Cover bleibt der Mars | `player.yaml`, `ui.yaml` |
| **Lautstärke** | Ring am Rand: bei Musik die Lautstärke, mit dem Finger ziehbar. Ohne Musik nur ein Zierring | `ui.yaml` |
| **Sprache** | Aufwachwort auf dem Gerät (zurzeit „Okay Nabu“), dann Home-Assistant-Assist. Hört auch während der Musik zu; die Musik wird beim Zuhören leiser. Der Ring leuchtet grün, solange das Mikrofon zuhört | `sprache.yaml` |
| **Mikro stumm** | Schalter in HA, später auch als Kippschalter am Gehäuse | `sprache.yaml` |
| **Präsenz** | Ist „Ruhe nach“ (Std. 5 min) lang niemand da und läuft weder Musik noch Sprache, wird das Display schwarz und das Licht geht aus. Wer kommt oder das Display berührt, holt die Oberfläche zurück | `praesenz.yaml`, `common/display_backlight.yaml` |
| **Musik-Pause ohne Präsenz** | Läuft Musik und ist niemand mehr da, kommt nach „Musik-Pause nach“ eine Rückfrage mit Countdown. Ohne Bestätigung verlässt der Player die Wiedergabe (oder pausiert die Gruppe); kommt jemand zurück, tritt er wieder der laufenden Gruppe bei. Antippen, Sprache oder Präsenz bestätigen | `common/musik_praesenz.yaml` |
| **SD-Karte** | Album von der Karte, als Ersatz, wenn kein Music Assistant da ist. Befüllt wird per Kartenleser (kein Dateiserver im Browser, das spart Speicher) | `sd_karte.yaml` |
| **Fernbedienung** | IR-Empfänger: jede Fernbedienung kann den Player steuern, die Codes werden einmal angelernt | `bedienung.yaml` |
| **Augen** (nur Zielgerät) | WS2812-LEDs in den Figuren: Effekte „Dead London“ und „charging“, dazu der Sprachzustand (grün hört zu, gelb verarbeitet, rot Fehler, schwach rot stumm) | `augen.yaml` |
| **Aufziehschlüssel** (optional, nur Zielgerät) | Ein kleiner Motor dreht den Schlüssel wie bei einer Spieluhr, solange Musik läuft | `schluessel.yaml` |
| **Box3-Fuß** (nur Prototyp) | Radar als Präsenzsensor (Temperatur, Luftfeuchte und Akku sind zur Entlastung aus) | `common/presence/at581x_box3.yaml` |

---

## Bedienung

**Ruhe**
- Ohne Musik zeigt der Player die Uhr. Datum in Creme, Uhrzeit in Messing.

**Musik**
- Startet Musik in Music Assistant, füllt das Cover den Kreis. Tasten unten: Zurück, Play/Pause, Vor.
- Die Lautstärke stellt man am Ring ein: Finger auf den Ring und ziehen.
- Über den Tasten zeigt ein Balken, wie weit der Titel ist.

**Sprache**
- Aufwachwort sagen, der Ring wird grün, dann die Frage stellen.
- Die Statuszeile zeigt Zuhören, Verarbeiten und die Antwort.

**Display aus**
- Mit „Präsenz-Automatik“ an: nach „Ruhe nach“ ohne Anwesenheit dunkel, sofern keine Musik und keine Sprache läuft.
- Berühren oder Hereinkommen macht es wieder an.

---

## Home Assistant

Das Gerät erscheint als ESPHome-Gerät (Box3: `twotw-box3`).

| Entität | Wozu |
|---|---|
| Media Player „Player“ | Wiedergabe aus HA; Music Assistant findet den Player über Sendspin selbst |
| Text-Sensoren „Titel“, „Interpret“ | aktueller Titel aus Music Assistant |
| Schalter „Präsenz-Automatik“, Zahl „Ruhe nach“ | Display aus, wenn niemand da ist |
| Schalter „Mikro stumm“ | Sprachsteuerung aus |
| „Musik pausiert ohne Präsenz“, „Musik-Pause für die ganze Gruppe“, „Musik-Pause nach“, „Rückfrage-Dauer“ | Musik-Pause, wenn niemand da ist |
| Licht „Augen“, Schalter „Modus: Dead London“ | Augen der Figuren (Zielgerät) |
| „Aufziehschlüssel“, „Aufziehschlüssel Tempo“, Taste „Aufziehschlüssel testen“ | Motor (Zielgerät, optional) |
| „SD-Karte Größe“, „SD-Karte frei“ | Diagnose der Karte |
| Box3: „Freier Heap (intern)“, „Größter Block (intern)“, „Freier PSRAM“ | Speicher im Blick (siehe FAQ) |

---

## Hardware

**Prototyp: ESP32-S3-Box3 mit SENSOR-Fuß**
- Display 320 × 240 (rechteckig), Touch, zwei Mikrofone, Lautsprecher
- im Fuß: microSD (4-Bit), IR-Empfänger an GPIO38, Radar AT581X, AHT20, Akku 18650
- keine freien Pins für Augen und Aufziehschlüssel

**Ziel: Waveshare ESP32-S3-Touch-AMOLED-1.75**
- rundes AMOLED 466 × 466 mit Touch, microSD auf der Rückseite, 8 MB PSRAM (Box3: 16 MB)
- 8-poliger Stecker: IO18 Augen (WS2812), IO17 IR-Empfänger, IO16 Aufziehschlüssel-Motor, RX/TX frei
  (Kippschalter oder Tastenleiste)
- Board-Paket: [`esphome/boards/waveshare_amoled_175.yaml`](../../esphome/boards/waveshare_amoled_175.yaml)

**Ausblick Ton und Sprache:** 48 kHz und Echounterdrückung mit einem XMOS-Board, siehe
[Sprachteil XVF3800](../audio/xvf3800.md).

---

## Aufbau der Dateien

```
esphome/
├── twotw-player-box3.yaml        Prototyp: Box3 + SENSOR-Fuß
├── twotw-player.yaml             Ziel: Waveshare AMOLED 1.75 (Entwurf)
└── projects/twotw/
    ├── ui.yaml                   Oberfläche: Uhr, Cover, Ring, Tasten, Sprachstatus
    ├── player.yaml               Media Player, Mischer, Sendspin (Titel, Position, Länge)
    ├── sprache.yaml              Aufwachwort, Assist, Mikro stumm
    ├── praesenz.yaml             Präsenz-Automatik, „Ruhe nach“
    ├── sd_karte.yaml             microSD-Karte
    ├── bedienung.yaml            IR-Fernbedienung (Codes anlernen)
    ├── augen.yaml                Augen der Figuren (WS2812)
    ├── schluessel.yaml           Aufziehschlüssel (optional)
    └── bilder/                   Mars-Hintergrund 466 und 230 px
```

---

## Installation

1. Inhalt von `esphome/` nach `/config/esphome/` kopieren und dabei Ordner zusammenführen, nicht ersetzen.
   `secrets.yaml` bleibt dort und kommt nie ins Repo.
2. In ESPHome `twotw-player-box3.yaml` bauen und flashen (ESPHome 2026.12 reicht).
3. In Home Assistant das Gerät hinzufügen. Music Assistant findet den Player über Sendspin von selbst.
4. Für die Sprache in HA eine Assist-Pipeline wählen.
5. Fernbedienung anlernen: Log auf DEBUG, Tasten drücken, Codes aus dem Log in `bedienung.yaml` eintragen.

---

## In Arbeit (offene PRs)

Noch nicht in `main`. Zum Testen gibt es den Sammel-Branch `test/alle` (`main` + alle offenen TWOTW-PRs).

| PR | Was sich ändert |
|---|---|
| #95 | Aufwachwort reagiert nicht auf die eigene Wiedergabe (braucht ESPHome dev, wartet auf ESPHome-PR #24359) |
| #122 | Player-Bereich stärker abgedunkelt, Texte besser lesbar |
| #123 | Cover ohne Überblenden (gegen Knacken beim Titelwechsel), Schalter „Cover überblenden“ |

---

## FAQ

**Der Player taucht in Music Assistant nicht auf.**
Music Assistant findet ihn über Sendspin von selbst; beide müssen im selben Netz sein. Im Log steht beim
Verbinden eine Zeile von `sendspin`. Sonst Player und danach Music Assistant neu starten.

**In einer Gruppe läuft er versetzt zur Konsole oder anderen Playern.**
In Music Assistant beim Player „Static playback delay (ms)“ anpassen. Wird der Abstand mit der Zeit größer,
bitte mit Log melden (siehe Speicher-Frage).

**Warum klingt die Musik auf der Box3 nicht nach CD-Qualität?**
Die Box3 nimmt und spielt gleichzeitig mit 16 kHz (Mikrofon und Lautsprecher teilen sich den Takt). Music
Assistant wandelt die Musik dafür passend um. Auf dem Zielgerät soll die Musik später mit höherer Rate laufen.

**MP3 oder FLAC in der Bibliothek?**
Egal. Music Assistant wandelt für die Übertragung ohnehin um. Eine MP3-Bibliothek muss nicht umgestellt werden.

**Nach der Musik-Pause hat die ganze Gruppe aufgehört, nicht nur der Player.**
War der Player das Hauptgerät der Gruppe (von ihm aus gestartet), endet in Music Assistant mit ihm die ganze
Gruppe. Gruppen besser von einem Player aus starten, der sicher weiterläuft.

**Das Display bleibt an, obwohl niemand da ist.**
Musik oder Sprache halten es an. Sonst prüfen: „Präsenz-Automatik“ an? „Ruhe nach“ abgewartet? Zeigt der
Präsenzsensor in HA wirklich „frei“?

**Was bedeuten die Speicher-Sensoren auf der Box3?**
Der interne RAM des S3 ist knapp (WLAN, Audio, Aufwachwort und Display teilen ihn sich). „Größter Block
(intern)“ sollte deutlich über 40–50 KB bleiben. Fällt er darunter oder steht im Log „Task failed to start“,
fehlt Speicher. Deshalb ist zum Beispiel der Dateiserver im Browser weggefallen.

**Im Log steht „Ring buffer full“ oder es knackt beim Titelwechsel.**
Beim Titelwechsel kommt viel auf einmal zusammen: neues Cover laden und zeichnen, Audiopuffer füllen.
PR #123 nimmt die Cover-Überblendung heraus; bitte mit und ohne „Cover überblenden“ vergleichen.

**Wie kommt Musik auf die SD-Karte?**
Per Kartenleser am Rechner. Einen Dateiserver im Browser gibt es beim Player nicht.

**Kann ich das Aufwachwort ändern?**
Zurzeit „Okay Nabu“ (`wake_word_model` in `sprache.yaml`). Ein eigenes Modell ist geplant.

**Beim Bauen bricht ESPHome mit „Killed signal terminated program cc1plus“ ab.**
Dem Rechner ist beim Kompilieren der Speicher ausgegangen. Nicht zwei Geräte gleichzeitig bauen und in der
ESPHome-App `compile_process_limit` auf 1 stellen.
