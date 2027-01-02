# ESPHome-PRs im Blick

Offene Pull Requests im ESPHome-Projekt, die wir nutzen oder später nutzen wollen.
Die Spalte „Projekt“ (bei Aufzählungen „Projekt: …“) sagt, welches Gerät betroffen ist – sie erscheint auch in der Tabelle im Issue #50.
Bei jedem ESPHome-Update kurz prüfen: gemergt? In welcher Version (Release Notes)?

Stand: 02.01.2027, gebaut wird mit ESPHome dev (2027.1.0-dev). Neue PRs zu unseren Komponenten sucht der Workflow „ESPHome-PRs“ täglich (`tools/ci/esphome_prs_neu.py`) und schreibt sie als Kandidaten ins Issue „ESPHome-PRs: Stand“; was passt, kommt hierher.

**Ampel (Spalte „Prio“):** 🔴 wichtig für uns – behebt einen Fehler, den wir sehen, oder wird schon genutzt; externe Komponente erwägen, solange er in keiner stabilen Version ist · 🟡 nützlich – auf die Version warten reicht · 🟢 nebenbei – wirkt von selbst, Idee oder nur beobachten. Die Version, in der ein PR kommt, ermittelt der Workflow selbst (Issue „ESPHome-PRs: Stand“).

## Im Einsatz (als externe Komponente)

| Prio | PR | Projekt | Komponente | Wo | Wenn gemergt und in einer Version |
|---|---|---|---|---|---|
| 🔴 | [#24870](https://github.com/esphome/esphome/pull/24870) (unser PR, zur Prüfung bereit; Doku: [esphome.io#8616](https://github.com/esphome/esphome.io/pull/8616)) | TWOTW-Player | `sendspin` `num_channels: 1` – meldet nur Mono, der Server mischt beide Kanäle (behebt [#24686](https://github.com/esphome/esphome/issues/24686)) | `projects/twotw/player.yaml` (über #249, `github://pr#24870`) | Block `external_components` in `player.yaml` löschen, `num_channels: 1` bleibt; `min_version` anheben |
| 🔴 | [#25145](https://github.com/esphome/esphome/pull/25145) (unser PR, zur Prüfung bereit; Doku: [esphome.io#8682](https://github.com/esphome/esphome.io/pull/8682)) | Konsole | `loopback`: Echo-Mikro mit niedrigerer Rate (48 kHz → 16 kHz) und `merge_into`, damit Line-Out und USB-Audio in dasselbe Echo-Mikro gehen | `projects/enterprise/aufwachwort_echo.yaml` (`github://pr#25145`) | Block `external_components` in `aufwachwort_echo.yaml` löschen, `min_version` anheben |
| 🔴 | [#23803](https://github.com/esphome/esphome/pull/23803) | Konsole, Voice PE | `speaker_level` – Pegelmesser für Lautsprecher | Konsole: `projects/enterprise/audio_pegel.yaml` (Signalbalken auf COMM); Voice PE: `projects/voice_pe/ring_musik.yaml` (LED-Ring zur Musik) | Block `external_components` in beiden Dateien löschen, `min_version` in den Geräten anheben |

Hinweis: Die externe Komponente holt den PR-Stand täglich neu (`refresh: 1d`). Bricht der Build plötzlich
an `speaker_level`, hat sich der PR geändert – dann hier nachsehen.

## In dev enthalten (gemergt, noch in keiner Version)

Unsere Geräte laufen mit ESPHome dev, diese PRs sind dort also schon aktiv. „Nutzen“ sagt, ob wir dafür etwas einbauen müssen.

| Prio | PR | Projekt | Was | Nutzen |
|---|---|---|---|---|
| 🔴 | [#16489](https://github.com/esphome/esphome/pull/16489) | Konsole, Box3, Steampunk-Player | `speaker_source`: Media Player mit Ein/Aus (Aus stoppt alle Pipelines) | **genutzt:** Konsole `projects/enterprise/player.yaml` (`on_turn_off`) |
| 🟡 | [#23629](https://github.com/esphome/esphome/pull/23629) | Konsole, Wand-Panel | `online_image`: blockiert die Hauptschleife nicht mehr, während auf die Antwort gewartet wird | wirkt von selbst: Grafiken von der SD-Karte (Konsole, #223), Cover auf der Musikseite (Wand-Panel) |
| 🟢 | [#24697](https://github.com/esphome/esphome/pull/24697) | Konsole, Box3, Steampunk-Player | `voice_assistant`: Home Assistant erfährt vom Stopp, auch wenn er kommt, während das Mikro herunterfährt | wirkt von selbst; passt zu #23798 (Abbrechen) |
| 🟢 | [#24542](https://github.com/esphome/esphome/pull/24542) | Konsole | `http_request`: Update-Manifest beim Start nur einmal abfragen | wirkt von selbst (ab 2027.1.0) |
| 🟢 | [#24559](https://github.com/esphome/esphome/pull/24559) | Konsole | `esp32`: Absturzadressen im Masken-ROM auflösen | wirkt von selbst: einfachere Fehlersuche |
| 🟡 | [#24742](https://github.com/esphome/esphome/pull/24742) | Konsole, Box3, Steampunk-Player | `mixer`/`speaker_source`: Wiedergabe startet nach fehlendem Ausgabepuffer erneut; ein Stopp verwirft Audio, das noch nicht gespielt wurde | wirkt von selbst; im Log dann `Not enough memory for mixer output buffer` statt dauerhafter Stille. Für #214 nur, wenn dort vorher `Not enough memory` steht – sonst #24731 |
| 🟡 | [#23351](https://github.com/esphome/esphome/pull/23351) | Schreibtischlampe, Stehlampe | `light`: Aktionen `light.move`/`light.stop` – Helligkeit gleichmäßig hoch/runter, z. B. Taste halten zum Dimmen | **vorgesehen** für Lampen am Gerät selbst (Schreibtischlampe); nicht für Lampen in HA (Orbit dimmt per Drehrad) |
| 🟢 | [#24762](https://github.com/esphome/esphome/pull/24762) | Konsole | `camera_encoder`: Hardware-JPEG-Encoder des ESP32-P4 | nur zusammen mit einer Kamera (MIPI-CSI oder #24566) |
| 🔴 | [#24359](https://github.com/esphome/esphome/pull/24359) | Konsole, Box3, Steampunk-Player | `micro_wake_word`: Aufwachwort aus der eigenen Wiedergabe ignorieren | **genutzt** in PR #286 (Konsole), #287 (TWOTW), Entwürfe #168/#166 – jetzt ohne externe Komponente baubar; danach ggf. „Aufwachwort bei Musik“ wieder zulassen |
| 🟢 | [#24650](https://github.com/esphome/esphome/pull/24650) | Konsole, Siedle, Schreibtischlampe | `esp32_ble`: freie Plätze für Verbindungs-Ereignisse bei vielen Benachrichtigungen | wirkt von selbst (Bluetooth-Proxy, Konsole mit BRU-Verbindung); ab 2027.1.0 |
| 🟢 | [#24827](https://github.com/esphome/esphome/pull/24827) | Konsole, Box3, Steampunk-Player, Voice PE | `ring_buffer`: große Schreibvorgänge in Stücken, sperren keine Interrupts mehr lange | wirkt von selbst: evtl. weniger Aussetzer |
| 🟢 | [#24847](https://github.com/esphome/esphome/pull/24847) / [#24856](https://github.com/esphome/esphome/pull/24856) | Konsole | `esp32_ble`: Ereignis-Warteschlange in PSRAM | wirkt von selbst: mehr interner RAM |
| 🟢 | [#24866](https://github.com/esphome/esphome/pull/24866) | alle ESP32 | `esp32`: Speicher gespeicherter Einstellungen wird freigegeben | wirkt von selbst: etwas mehr freier Heap |
| 🟡 | [#24708](https://github.com/esphome/esphome/pull/24708) | Konsole | `wifi`: WLAN nach Neustart des P4 mit `esp32_hosted` | wirkt von selbst; wichtig, falls die Konsole nach OTA kein WLAN bekam |
| 🟡 | [#24715](https://github.com/esphome/esphome/pull/24715) / [#24733](https://github.com/esphome/esphome/pull/24733) | Konsole, Box3, Steampunk-Player | `mixer`/`resampler`: seltene Abstürze beim Start einer Durchsage bzw. des Resamplers behoben | wirkt von selbst |
| 🟢 | [#24714](https://github.com/esphome/esphome/pull/24714) / [#24741](https://github.com/esphome/esphome/pull/24741) | Box3, Steampunk-Player | `i2s_audio`: Mikrostart vor `setup()` bleibt erhalten; wartender Neuversuch wird abgebrochen, wenn niemand das Mikro braucht | wirkt von selbst |
| 🟡 | [#23328](https://github.com/esphome/esphome/pull/23328) | Konsole | `ota`: Delta-Updates (`allow_delta`, `delta_base`) – nur Änderungen übertragen | **einbauen möglich:** Konsole (große Firmware, OTA dauert lange) – eigener PR |
| 🟢 | [#24566](https://github.com/esphome/esphome/pull/24566) | Konsole | `usb_uvc`: USB-Webcams als Kamera | möglich, wenn der USB-Anschluss nach außen geführt und frei ist (aktuell ggf. vom Jabra-Dongle belegt) – Kamera/Videotelefonie #53, #54 |
| 🟡 | [#24723](https://github.com/esphome/esphome/pull/24723) | Box3, Steampunk-Player | `voice_assistant`: Mikro bleibt nicht mehr an, wenn der Assistent gestoppt wird, während das Mikro noch startet | wirkt von selbst; Box3 und Waveshare teilen Mikro und Lautsprecher auf einem I²S-Bus, ein hängendes Mikro blockierte dort die Wiedergabe („Parent bus is busy“) |
| 🟡 | [#24725](https://github.com/esphome/esphome/pull/24725) | Konsole, Box3, Steampunk-Player | `i2s_audio`: kein Watchdog-Neustart mehr, wenn Audio stoppt, während der Mixer noch schreibt | wirkt von selbst (alle drei mit Mixer vor I²S) |
| 🟢 | [#25013](https://github.com/esphome/esphome/pull/25013) | Konsole, Box3, Steampunk-Player, Voice PE | `micro_wake_word`/`speaker`: laufen nach einem abgebrochenen OTA weiter | wirkt von selbst; ergänzt #23454 |
| 🟢 | [#25020](https://github.com/esphome/esphome/pull/25020) / [#24982](https://github.com/esphome/esphome/pull/24982) | Wand-Panel | `espnow`: Funk startet wieder, wenn WLAN abgeschaltet wird, und bleibt über Aus/Ein ohne WLAN eingerichtet | heute nichts zu tun (kein Gerät schaltet WLAN ab); Grundlage für den Ruhemodus des Wand-Panels (WLAN aus, ESP-NOW läuft weiter) – passt zu #24837 und #21074 |
| 🟢 | [#24837](https://github.com/esphome/esphome/pull/24837) | Wand-Panel | `espnow`: Senden geht nach einem Aus/Ein während des Sendens weiter | wirkt von selbst; für den Ruhemodus des Wand-Panels (ESP-NOW aus/an) |
| 🟡 | [#25082](https://github.com/esphome/esphome/pull/25082) | Konsole | `esp32_hosted`/`http_request`: Update-Prüfung für den Co-Prozessor blockiert die Hauptschleife nicht mehr (ca. 4 s → ca. 0,6 s) | wirkt von selbst: kein kurzes Einfrieren von Display und Touch mehr alle 6 h; Installieren blockiert weiterhin |
| 🟢 | [#25031](https://github.com/esphome/esphome/pull/25031) | Thread-Border-Router | `openthread`: Sperre auch außerhalb der Hauptschleife sicher | wirkt von selbst; Grundlage für #25052 |
| 🟡 | [#25018](https://github.com/esphome/esphome/pull/25018) / [#25030](https://github.com/esphome/esphome/pull/25030) | Konsole (SD-Karte) | `web_server_idf`: nimmt PUT- und DELETE-Anfragen an, antwortet sonst mit 405 | **im Fork prüfen:** `sd_file_server` (`esphome_sd_card`) kann Hochladen/Löschen über saubere HTTP-Methoden machen |
| 🟡 | [#25217](https://github.com/esphome/esphome/pull/25217) | Orbit, Konsole, TWOTW-Player, Voice PE | `i2s_audio`: Absturz beim Start eines I²S-Lautsprechers behoben | wirkt von selbst; alle Geräte mit I²S-Lautsprecher (Orbit über den MAX98357A) |
| 🟢 | [#25223](https://github.com/esphome/esphome/pull/25223) | Orbit, Konsole, TWOTW-Player, Voice PE | `voice_assistant`: ein abgelehnter Stopp wird wiederholt, Sprach-Ereignisse im Leerlauf werden ignoriert | wirkt von selbst; passt zum Orbit (Stopp/Start beim Stummschalten, #366) |

Dazu [#24434](https://github.com/esphome/esphome/pull/24434) und [#23850](https://github.com/esphome/esphome/pull/23850), siehe „Achtung bei Updates“ und „Beobachtete Issues“.

## In einer Version enthalten

Schon in einer stabilen ESPHome-Version; bleiben hier, solange sie für ein Projekt eine Rolle spielen.

| Prio | PR | Projekt | Was | Version | Nutzen |
|---|---|---|---|---|---|
| 🟢 | [#17240](https://github.com/esphome/esphome/pull/17240) | Wand-Panel | `espnow`: Empfang wird nicht mehr gedrosselt, wenn `deep_sleep` eingebunden ist | 2026.6.3 | für den Ruhemodus des Wand-Panels (ESP-NOW + Deep Sleep): nichts einzubauen, nur nicht mehr nötig zu umgehen |

## Vorgemerkt (noch nicht eingebaut)

| Prio | PR | Projekt | Was | Für uns | Wann einbauen |
|---|---|---|---|---|---|
| 🔴 | [#23798](https://github.com/esphome/esphome/pull/23798) | Konsole, Box3, Steampunk-Player | `voice_assistant`: `stop` bricht den ganzen Durchlauf ab (das Gesagte wird nicht mehr ausgewertet); eine eigene `cancel`-Aktion gibt es seit dem Umbau nicht mehr | Konsole (#47), TWOTW (#98): externe Komponente `va_cancel.yaml`, die Geräte bleiben bei `stop`; Voice PE profitiert ohne Änderung | sobald in einer Version: `va_cancel.yaml` löschen, #47/#98 schließen |
| 🟢 | [#23454](https://github.com/esphome/esphome/pull/23454) | Konsole, Voice PE | `micro_wake_word`: kein Hängen beim OTA-Update während der Erkennung | Konsole, Voice PE | nur falls OTA-Updates hängen/abbrechen |
| 🟢 | [#24576](https://github.com/esphome/esphome/pull/24576) | Konsole | `usb_audio`: Gerät per VID/PID wählen | Konsole (`audio_usb_media.yaml`) | sobald ein zweites USB-Audiogerät dazukommt |
| 🟢 | [#24568](https://github.com/esphome/esphome/pull/24568) | Konsole | `usb_host` `dual_port`: beide USB-Anschlüsse des P4 als Host (ersetzt #24368) | Konsole | nur wenn der zweite USB-Anschluss des CrowPanels am P4 hängt (Schaltplan prüfen); ändert den Kern → erst nach dem Merge |
| 🟢 | [#24068](https://github.com/esphome/esphome/pull/24068) / [#24364](https://github.com/esphome/esphome/pull/24364) | Konsole | `usb_devices`: angeschlossene USB-Geräte und belegte Host-Kanäle als Diagnose | Konsole | wenn USB-Audio wieder Probleme macht |
| 🟢 | [#23990](https://github.com/esphome/esphome/pull/23990) | Konsole v2 | `dyplayer`: DY-Player-Soundmodule (DY-SV17F) | Konsole v2 (`docs/enterprise/idee-konsole-v2.md`) | wenn Effekt-Sounds ins Modell wandern |
| 🟡 | [#23799](https://github.com/esphome/esphome/pull/23799) | Konsole | `lvgl_ortho`: schnellere LVGL-Darstellung auf dem P4 | Konsole / Konsole v2 | erst nach dem Merge (baut tief an `mipi_dsi` um) |
| 🟢 | [#22121](https://github.com/esphome/esphome/pull/22121) | Konsole | `esp32_hosted`: Verbindung zum Co-Prozessor (C6) abfragen (`is_linked()`, Rückmeldung bei Wechsel) – nur C++, kein fertiger Sensor | Konsole: eigener Diagnose-Sensor per Lambda; wichtig für die SD-Karten-Idee (SD am zweiten Steckplatz desselben SD/MMC-Hosts wie der C6) | wenn die SD-Karte kommt oder der C6 hängt |
| 🟢 | [#22789](https://github.com/esphome/esphome/pull/22789) | Konsole | `mipi_dsi`: Bildschirmfotos | Konsole: echte Vorschaubilder für `docs/enterprise/screens/` statt nachgezeichneter | nach dem Merge |
| 🟢 | [#17851](https://github.com/esphome/esphome/pull/17851) / [#23227](https://github.com/esphome/esphome/pull/23227) | Konsole | `lvgl`: Diagramm-Widget | Konsole: Verlauf (Akku, Pegel, Temperatur) im LCARS-Stil | nach dem Merge |
| 🟡 | [#22206](https://github.com/esphome/esphome/pull/22206) | Wand-Panel | `lvgl`: Software-Drehung in Kacheln (weniger RAM) | Wand-Panel (Waveshare 3.49 hochkant = 90°-Drehung per Software) – nur 90°/270°; 180° und der P4 (PPA) bleiben unverändert, die Konsole profitiert also nicht | wenn das Wand-Panel gebaut wird |
| 🟢 | [#12015](https://github.com/esphome/esphome/pull/12015) | Wand-Panel, Konsole | `display`: Aktionen `display.sleep`/`display.wakeup` – vorerst nur für ILI9341, JC4827W543, GUITION-4848S040 | Wand-Panel mit Akku; Konsole im Akkubetrieb – aber weder CrowPanel (`mipi_dsi`) noch Waveshare 3.49 sind bisher unterstützt | erst wenn unsere Displays dazukommen |
| 🟡 | [#24278](https://github.com/esphome/esphome/pull/24278) / [#24282](https://github.com/esphome/esphome/pull/24282) / [#24353](https://github.com/esphome/esphome/pull/24353) (in dev) | Teelichter | `openthread`/`api`: schlafende Thread-Geräte, API-Schleife im Leerlauf aus | Teelichter (XIAO nRF52840, Thread) – Akkulaufzeit | wenn die Teelichter auf Akkubetrieb mit Schlaf umgestellt werden |
| 🟢 | [#23026](https://github.com/esphome/esphome/pull/23026) | Konsole | `usb_bluetooth`: USB-Bluetooth-Dongles am USB-Host (P4/S3) – bisher nur Erkennung, noch keine Nutzung durch BLE/Bluetooth | Konsole: langfristig Bluetooth ohne C6 bzw. ohne die BT-Brücke (ESP32) – braucht aber noch Folge-PRs, A2DP-Kopfhörer kann ESPHome generell nicht | nur beobachten |
| 🟢 | [#22924](https://github.com/esphome/esphome/pull/22924) (mit #22921–#22923) | Konsole | `audio_analyzer`: Klanganalyse mit 12 Frequenzbändern + Pegel, als Zwischen-Lautsprecher oder am Mikro | Konsole: echtes Spektrum (Bass … Höhen) statt nur Pegel auf COMM; Modell-Lichter im Takt | als Alternative zu #23803 ausprobieren |
| 🟡 | [#22782](https://github.com/esphome/esphome/pull/22782) | Konsole, Steampunk-Player | `voice_assistant`: `on_idle` kommt nach einer einzelnen Anfrage zuverlässig | Konsole (`sprache.yaml`): evtl. weniger „hört zu“-Hänger; die Notbremse dort bleibt trotzdem | kommt mit dem Update; als externe Komponente mit 2026.12.0 nicht baubar (getestet 19.12.) |
| 🟢 | [#21074](https://github.com/esphome/esphome/pull/21074) | Wand-Panel | Aufwachen per GPIO aus dem Light-Sleep (`enable_gpio_wakeup`) | Wand-Panel mit Akku: Touch-Interrupt weckt den S3 | wenn das Wand-Panel gebaut wird |
| 🟡 | [#21107](https://github.com/esphome/esphome/pull/21107) | Box3, Steampunk-Player | `i2s_audio` `keep_tx_active`: Sender bleibt bei Vollduplex-Bussen aktiv, bessere Echounterdrückung | Box3 und Waveshare teilen Lautsprecher und Mikro auf einem I²S-Bus – weniger Fehlauslöser während der Wiedergabe (ergänzt #24359) | auf der Box3 mit dev testen |
| 🟡 | [#24668](https://github.com/esphome/esphome/pull/24668) | Schreibtischlampe | `light`: Helligkeit bleibt beim Wechsel zwischen kalt- und warmweiß gleich (vorher Helligkeitseinbruch in der Mitte des Übergangs, auch mit `constant_brightness`) | Schreibtischlampe nutzt genau `cwww` mit `constant_brightness: true` – Farbtemperatur-Wechsel ohne Dunkel-Delle | kommt mit dem Update |
| 🟢 | [#24823](https://github.com/esphome/esphome/pull/24823) | Konsole, Wand-Panel, Voice PE | `espnow`: Warteschlangen in PSRAM (mehr interner RAM) | Wand-Panel-Fernbedienung und Musikseite | kommt mit dem Update |
| 🟢 | [#24859](https://github.com/esphome/esphome/pull/24859) | Konsole (Modell-Lichter) | `pca9685`: Vorteiler wie im Datenblatt gerundet, PWM-Frequenz genauer | `projects/enterprise/outputs_pca9685.yaml` | kommt mit dem Update |
| 🟡 | [#24661](https://github.com/esphome/esphome/pull/24661) | Teelichter | `nrf52`: Bootloader-Option `adafruit_nrf52_no_sd` (ohne SoftDevice, zwei Speicher-Slots) für u. a. `xiao_ble` – Vorbereitung für OTA auf dem nRF52 (OTA selbst folgt in einem eigenen PR) | Teelichter (XIAO nRF52840): später Updates über Thread statt per USB, bei 12 Stück ein großer Gewinn; braucht Umstellung von `adafruit_nrf52_sd140_v7` und einmaliges Flashen per UF2 | beobachten, mit dem OTA-PR zusammen |
| 🟡 | [#24658](https://github.com/esphome/esphome/pull/24658) | Teelichter | `openthread` (Zephyr): Absturz-Schleife mit Zephyr 4.4 / NCS 3.4 behoben | Teelichter laufen mit OpenThread auf dem nRF52 – wichtig, sobald ESPHome auf NCS 3.4 wechselt (oder für #24661 nötig ist) | kommt mit dem Update |
| 🟡 | [#24720](https://github.com/esphome/esphome/pull/24720) | Wand-Panel, Box3 | `audio_dac`/`speaker`/`i2s_audio`: der Lautsprecher gibt beim Start die Abtastrate des Streams an den Audio-DAC weiter | beide mit ES8311 (Wand-Panel 48 kHz, Box3); falsche DAC-Rate klingt zu schnell/langsam oder verzerrt | kommt mit dem Update; vorziehen, falls Töne am Wand-Panel falsch klingen |
| 🔴 | [#24731](https://github.com/esphome/esphome/pull/24731) / [#25195](https://github.com/esphome/esphome/pull/25195) | Wand-Panel, Konsole, Box3 | `i2s_audio` (beide Entwurf; #25195 ist für 2027.1.0 vorgesehen): Media Player hängt in „Durchsage“, wenn Audio genau dann kommt, wenn der Lautsprecher abschaltet (#25195: Lautsprecher schaltet nicht ab, solange noch Audio nachkommt; betrifft `timeout` 500 ms, nicht `timeout: never`) | Wand-Panel-Töne: das Skript `ton` wartet auf das Ende der Durchsage; Konsole spielt Effekte als Durchsage – passt zu [#214](https://github.com/ChristophCaina/ha_esphome/issues/214) („Queue full“ nach schneller Tonfolge) | nach dem Merge (noch Entwurf), dann #214 nachtesten; nur bei hängenden Tönen als externe Komponente vorziehen |
| 🟢 | [#24775](https://github.com/esphome/esphome/pull/24775) | Teelichter | `nrf52`: schreibt bei Zephyr-Builds eine `firmware.bin` | Teelichter (XIAO nRF52840): einfacheres Flashen, Grundlage für Updates | kommt mit dem Update; zusammen mit #24661 |
| 🟢 | [#25004](https://github.com/esphome/esphome/pull/25004) | Konsole | `api`/`esp32_hosted`/`http_request`: Home Assistant kann die Update-Prüfung für den Co-Prozessor selbst anstoßen | Konsole: die Update-Entität „Co-Prozessor Firmware“ (`common/esp32_hosted.yaml`) gibt es schon, sie prüft bisher nur alle 6 h – dann auch auf Knopfdruck in HA | kommt mit dem Update |
| 🟢 | [#25052](https://github.com/esphome/esphome/pull/25052) | Thread-Border-Router | `openthread_rest`: REST-API des OpenThread Border Routers (nur lesen) | `thread-border-router.yaml` (ESP32-C6): evtl. Anbindung an die HA-Integration „OpenThread Border Router“ – vorher prüfen, ob HA mit „nur lesen“ auskommt | nach dem Merge |
| 🟡 | [#25078](https://github.com/esphome/esphome/pull/25078) (Entwurf) | Konsole (SD-Karte) | `sd_mmc`: SD-Karte am SDMMC-Controller des ESP32-P4 (1 oder 4 Datenleitungen), teilt sich den Controller mit `esp32_hosted` | könnte die externe SD-Komponente (Fork `esphome_sd_card`) ablösen; Entwurf, bis ESP-IDF einen Absturz bei abgebrochenem Schreiben behebt | nach dem Merge prüfen, ob `sd_file_server` und unsere Bilder/Töne damit laufen |
| 🟡 | [#24962](https://github.com/esphome/esphome/pull/24962) (Entwurf) | Siedle, Schreibtischlampe | `esp32_ble_tracker`: gibt dem WLAN kurz den Funk zurück, wenn es überlastet ist | Bluetooth-Proxys (`common/ble.yaml`): stabileres WLAN bei viel BLE-Verkehr | kommt mit dem Update |
| 🟡 | [#25193](https://github.com/esphome/esphome/pull/25193) | Thread-Border-Router, Teelichter | `openthread`: startet mit den Werten aus der Konfiguration, wenn der gespeicherte Datensatz ungültig ist | statt hängen zu bleiben bzw. ohne Netz zu laufen | kommt mit dem Update |
| 🟡 | [#25197](https://github.com/esphome/esphome/pull/25197) | Konsole (SD-Karte) | `web_server_idf`: kein Absturz mehr, wenn ein Handler hinzukommt, während der Server antwortet | `sd_file_server` und `web_server` auf der Konsole | kommt mit dem Update |
| 🟡 | [#25143](https://github.com/esphome/esphome/pull/25143) (Entwurf) | Konsole, Box3, Steampunk-Player | `aec_speexdsp`: Echounterdrückung (AEC) für ESP32-S3 und ESP32-P4 | Sprachassistent versteht besser, während Musik läuft; ergänzt das Aufwachwort-Echo (#24359, #25145) | nach dem Merge prüfen (RAM/CPU) |

## Beobachtete Issues (Fehlerberichte)

Offene Fehler in ESPHome, die unsere Geräte treffen können. Der Workflow zeigt ihren Stand mit in der Tabelle des Issues;
ist einer erledigt, prüfen, ob der Fix in unserer ESPHome-Version steckt.

| Prio | Issue | Projekt | Was | Für uns | Wenn erledigt |
|---|---|---|---|---|---|
| 🟡 | [#24502](https://github.com/esphome/esphome/issues/24502) | Box3 | `voice_assistant`: Aufwachwort-Audio (`wake_word_audio`) kommt auf Geräten mit nur einem I2S-Bus leer an (0 Bytes) | Box3 (ein gemeinsamer I2S-Bus) | Fix-Version notieren, Box3 neu bauen; bis dahin `wake_word_audio` dort nicht nutzen |
| 🔴 | [#24095](https://github.com/esphome/esphome/issues/24095) | Box3 | Box3-Vorlage nutzt das alte `image:`-Format, das mit ESPHome 2027.1.0 entfällt (Fix-PR esphome/wake-word-voice-assistants#245) | Box3, falls sie auf der offiziellen Vorlage aufbaut | vor dem Update auf 2027.1 eigene `image:`-Blöcke auf `- platform: file` umstellen |
| 🟡 | [#23946](https://github.com/esphome/esphome/issues/23946) | Box3, Steampunk-Player | `sendspin` auf ESP32-S3: Aussetzer („Lost sync“) bei Live-Radio, andere Quellen sauber | Box3, Steampunk-Player (S3); Konsole (P4) bisher unauffällig | prüfen, ob die Aussetzer bei Live-Streams verschwinden |
| 🟢 | [#23808](https://github.com/esphome/esphome/issues/23808) | – | `sendspin`: Absturz beim Start, wenn eine Sendspin-*Quelle* eingerichtet ist (klassischer ESP32) | nur falls wir eine Sendspin-Quelle (z. B. Line-In) bauen | – |
| 🟡 | [#23235](https://github.com/esphome/esphome/issues/23235) | Voice PE, Konsole, Box3 | `voice_assistant`: `max_active_wake_words` fest auf 1, obwohl mehrere Aufwachwörter aktiv sein können (HA setzt die Auswahl dann zurück) | Voice PE, Konsole/Box3 mit zwei Aufwachwörtern | danach zweites Aufwachwort wieder zulassen |
| 🟢 | [#22730](https://github.com/esphome/esphome/issues/22730) | Box3 | `speaker`-Media-Player: kein Speicher für die Tasks → Ansage hängt für immer in „Wiedergabe“, nur Neustart hilft | Box3 (alter `speaker`-Player, wenig internes RAM); Konsole nutzt `speaker_source` | behoben durch [#23850](https://github.com/esphome/esphome/pull/23850) (gemergt, in dev): kommt mit dem nächsten Box3-Build auf dev |
| 🟢 | [backlog#167](https://github.com/esphome/backlog/issues/167) | Konsole | Lautstärke auf eine dB-Skala umbauen, mit Modus ohne Abschwächung (Line-Out gibt das Original aus); offen: `GainStage` je `audio_dac`, `VolumeController`, alter Lautstärkeweg wird abgelöst | Konsole: Line-Out an der Anlage in voller Stärke, die Anlage regelt die Lautstärke (Multiroom über Sendspin) | Line-Out-Ausgang auf „ohne Abschwächung“ stellen; der Workflow verfolgt Backlog-Issues nicht automatisch, Stand von Hand prüfen |

## Achtung bei Updates (ändern Verhalten)

- [#24702](https://github.com/esphome/esphome/pull/24702) *(Projekt: Konsole, Box3, Steampunk-Player)* `media_player`: `on_play`, `on_idle`, `on_pause`, `on_announcement`, `on_turn_on/off`
  laufen nur noch beim Eintritt in den Zustand, nicht mehr bei jeder Meldung (Lautstärke, Titel) → `musik_praesenz.yaml` nutzt dafür seit #144 `on_state`
  mit eigener Prüfung; nach dem Update die übrigen `on_*` (Konsole `on_idle`, `on_announcement`) kurz prüfen
- [#24434](https://github.com/esphome/esphome/pull/24434) *(Projekt: Konsole, Box3)* `sendspin`: Zugriff ohne Kopplung ist künftig standardmäßig aus, wenn eine
  Quelle eingerichtet ist (gemergt, schon in dev) → jetzt prüfen, ob Music Assistant die Konsole/Box3 noch findet; sonst koppeln bzw. Option setzen
- [#22784](https://github.com/esphome/esphome/pull/22784) *(Projekt: Konsole, Box3, Steampunk-Player)* `sendspin`: statt `sample_rate`/`bits_per_sample` eine Liste `formats` (bis 192 kHz)
  → `player.yaml` (Konsole, Box3, Steampunk) bei `media_source: sendspin` anpassen; Hi-Res bringt uns nichts (Ausgabe mono, feste Rate)
- [#23791](https://github.com/esphome/esphome/pull/23791) OTA-Passwort wird abgekündigt → betrifft uns nicht, `common/base.yaml` nutzt schon Verschlüsselung

## Geprüft, für konkrete Projekte erst einmal ohne Nutzen, dennoch ggf. relevant für andere Projekte

- #24774 (`nrf52`: Board SenseCAP T1000-E) – nicht unser Board
- #24772 (`zephyr`: gespeicherte Werte springen nach Neustart zurück, gemergt) – tritt nur mit `zephyr_ble_server` (Kopplung) oder `zigbee` auf, die Teelichter nutzen keines davon; falls ein Teelicht trotzdem nach Neustarts in den Safe Mode geht, hier nachsehen
- #24760 (`usb_host`: Low-Speed-Geräte hinter einem Hub mit `full_speed_only`, gemergt) – die Konsole nutzt `full_speed_only` nicht, der Jabra-Dongle ist kein Low-Speed-Gerät
- #24784 (`mipi_dsi`: osptek-AMOLED 460×460) – nicht unser Display; #24770 (`api`: interner Umbau, 8 Byte RAM) – nichts zu tun
- #15579 (Bluetooth Classic neben `esp32_ble`) – der C6 der Konsole kann kein Bluetooth Classic, die BT-Brücke läuft ohne ESPHome
- #22117 (`voice_assistant`: freier Platz im Mikrofon-Puffer, für Wiedergabe von Audio vor dem Aufwachwort) – nur C++, kein Anwendungsfall bei uns
- #22819 (WLAN über den Co-Prozessor bei Chips mit eigenem Funk), #22920 (WPA2-Enterprise über den C6) – nur bei Enterprise-WLAN
- Kamera (`esp32_camera` #24411–#24429), Ethernet, Modem, STM32, BK72xx/RTL87xx, Bluetooth Classic (nur Controller, kein A2DP)
- #24574 (PDM-Mikro, nur klassischer ESP32), #24565 (USB-Steuerpakete für Webcams),
  #24389 (Thread mit externem Funkchip), #24305 / #24452 (interne Umbauten)
- #24709 (WLAN-Roaming), #24724 (Ethernet am P4), #24735 (Konsolen-UART), #24736 (`usb_host` JTAG-Pins), #24740 (`esp32_ble` IRAM),
  #24744 (`api` große Pakete), #24647, #24663, #24665, #24678, #24679, #24688 – kein Bezug zu unseren Problemen
- #24628 (`serial_proxy`: USB-Gerät hinter UART-Ports melden) und #24623 (`uart`: Pfade wie `/dev/serial/by-id/…`) – nur Host-Plattform (Linux-PC), nicht ESP32
- #24620 (`mipi_dsi`/`mipi_rgb`: Timing-Werte 0, wenn das Modell keine hat) – unser CrowPanel-Modell gibt alle Timings vor, keine Änderung für uns
- #24647 (`api`: Ethernet-MAC in der Geräteinfo) – kein Gerät im Repo nutzt Ethernet
- #24670 (`deep_sleep`: mehrere Weck-Pins auf ESP32-C2/C3/C5/C6/P4) – kein Gerät im Repo nutzt Deep Sleep; ggf. später Com-Badge (Akku)
- #25133 (Bluetooth-Controller über UART) – die Konsole hat Bluetooth über den C6 (`esp32_hosted`); #25148 (`image` für Schwarz-Weiß-Displays), #25202 (`mipi_csi`-Kamera drehen) – kein solches Gerät; #25207 (`mipi_rgb` interner Umbau)
- #25150, #25196 (`speaker`-Media-Player: Pipeline-Status, keine Wiederholung nach einer Durchsage; #25196 in dev gemergt) – unsere Player nutzen `speaker_source`, nicht den alten `speaker`-Player
- Issue #23694 (P4: PPA-Drehung hängt bei manchen Flächen → Watchdog-Neustart) – mit ESP-IDF 6.1.1 (ab ESPHome 2026.12, nutzen wir) behoben; wichtig, falls die Konsole später gedreht wird (LVGL `rotation` per PPA): dann nicht unter 2026.12 bzw. IDF 6.1.1 gehen
- `esp32_camera` #24412–#24424, #24564 – nur Kameras am DVP-Anschluss; die CrowPanel-Kamera (SC2336) hängt an MIPI-CSI
- #24420 / #24505 / #24528 (`wifi`/`esp32_hosted`: Scan-Wiederholung, ohne IPv4, C5-Host), #24436 (OTA ESP8266), #24552 / #24558 (BLE klassischer ESP32),
  #24575 (HTTPS-Captive-Portal), #24590 (`speaker`-Player mit eigenem CA, wir nutzen `speaker_source`), #24602 (BT-Proxy-RSSI), #24606 (microOpus)
- Kandidaten 31.12.: WLAN #24967, #24968, #24971, #24973, #24979, #24981, #24983, #24988, #24990, #24993, #25002, #25003, #25006, #25007, #25009, #25017
  (ESP8266, Pico W, Roaming, mehrere Netze, `wifi.configure`, Portal – nutzen wir nicht; Rest wirkt von selbst);
  #24978 (mDNS-Stack auf RISC-V, wirkt von selbst), #25022 (`espnow` auf ESP8266), #25014, #25015 (LibreTiny),
  #25025 (`on_scan_end`, nutzen wir nicht), #25026 (`api`, wirkt von selbst), #25032 (`esp32_camera` DVP), #25059 / #25060 (nur Ein/Aus-Lampen)
- Dev 01.01.: #24719 (`sound_level`, nutzen wir nicht), #24700 (`valve`), #25159 / #25162 (`modbus`) – kein Gerät im Repo nutzt sie;
  #25108 / #23968 (`usb_host`: Callbacks intern umgebaut) – wirkt von selbst, betrifft den Jabra-Dongle der Konsole nur intern
