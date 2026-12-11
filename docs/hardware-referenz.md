# Hardware-Referenz – Kombinationen für die Projekte

Arbeitsliste: welche Hardware für welches Projekt passt, was ein Gerät nebenbei noch übernehmen
kann – und wo man es besser lässt. Stand: Nov. 2026. Preise/Lieferbarkeit vor dem Kauf prüfen.

---

## 1. Grundsätze für Mehrfachnutzung

Ein ESP kann fast immer mehr als seine Hauptaufgabe. Entscheidend ist, ob die Zusatzaufgabe die
Hauptaufgabe **stören** kann.

| Passt gut zusammen | Warum |
|---|---|
| Zählen (Impuls, `pulse_meter`) + Sensoren (Temperatur, Feuchte, Leckage) | Impulse zählt die Hardware (PCNT) – andere Aufgaben stören die Zählung nicht |
| Zählen + **passiver** Bluetooth-Proxy | Mithören kostet wenig; Zählung läuft in Hardware weiter |
| Display/Konsole + Präsenz (LD2410) | Präsenz weckt ohnehin das Display |
| Klingel/Türöffner + passiver Bluetooth-Proxy | Klingel ist ein Eingang, kaum Last |
| Beliebiges Gerät + Statusanzeige, Diagnose, Webserver | geringe Last |

| Lieber trennen | Warum |
|---|---|
| Audio-Streaming (Musik) + **aktiver** BLE-Proxy / BLE-Verbindungen | ein 2,4-GHz-Funk für WLAN und BLE → Aussetzer |
| Sicherheitsrelevantes (Türöffner) + Bastel-/Testfunktionen | Türöffner soll nicht ausfallen, weil ein Test-Feature hängt |
| Großes LVGL-Display + viele BLE-Verbindungen auf S3 | interner RAM knapp (wie beim USB-Puffer gesehen) |
| Batteriegeräte + WLAN-Daueraufgaben | WLAN frisst Akku → Zigbee/Thread (H2, C6, S31) |
| Gerät, das oft neu geflasht wird + Aufgabe, die durchlaufen muss | jedes Testen unterbricht die Dauerfunktion |

**Faustregel:** Zusatzaufgaben, die *mithören* oder *messen*, sind fast immer ok. Zusatzaufgaben, die
*Funkzeit*, *viel RAM* oder *häufige Updates* brauchen, bekommen eigene Hardware.

---

## 2. Chips im Überblick

| Chip | Stärken | Grenzen | Typische Rolle bei dir |
|---|---|---|---|
| ESP8266 (D1 mini, ESP8285) | billig, sparsam | wenig RAM, kein BLE, alt | Steckdosen (Nous A1T), einfache Sensoren, Igel-Futterhaus |
| ESP32 (klassisch, D1 mini ESP32) | ausgereift, BLE + Classic BT, Ethernet-MAC | kein PSRAM (meist), älter | Wasserzähler, TWotW-Modell |
| ESP32-S3 | PSRAM, USB, Audio, Aufwachwort, LVGL | ein Funk für WLAN+BLE | Box3, Freenove, XIAO (Siedle), S3-Zero (Lampe) |
| ESP32-C6 | WLAN 6, BLE, **Thread/Zigbee** | eher klein, ein Kern HP | Thread-Border-Router (C6-Zero), Funk-Coprozessor beim P4 |
| ESP32-H2 | Zigbee/Thread, sehr sparsam, **kein WLAN** | kein WLAN | Batteriegeräte (Teelichter) |
| ESP32-P4 (+ C6) | viel Leistung, MIPI-DSI, 32 MB PSRAM, USB 2.0 HS | WLAN/BT nur über C6, ESPHome-Unterstützung noch jung | 7"-Konsole Enterprise |
| ESP32-S31 | WLAN 6, BLE 5.4, Thread/Zigbee, 320 MHz, bis 32 MB PSRAM | neu, Datenblatt vorläufig, kein MIPI-DSI | später: Sprach-Satellit, Steampunk-Player, Thread-Gerät |
| nRF52840 | sehr sparsam, Thread/Zigbee/BLE | kein WLAN, andere Toolchain | Alternative für Teelichter |

---

## 3. Bestand im Repo – Hauptaufgabe und Luft für mehr

| Gerät (Datei) | Board | Hauptaufgabe | Sinnvolle Zusatzaufgaben | Lieber nicht |
|---|---|---|---|---|
| `wasserzahler-waschmaschine.yaml` | ESP32 D1 mini | Wasserzähler (Impuls) | passiver BLE-Proxy, Leckage-/Temperatursensor im Raum, Zähler weiterer Medien | Audio, Display, häufiges Testflashen |
| `thread-border-router.yaml` | ESP32-C6-Zero | Thread-Border-Router | – (Funk ist ausgelastet) | WLAN-lastige Zusatzaufgaben |
| `siedle_turklingel.yaml` | XIAO ESP32-S3 | Klingel + Türöffner | BLE-Proxy, BRU-Anbindung, LD2410 (falls dort) | Experimente – Türöffner muss laufen |
| `schreibtischlampe.yaml` | ESP32-S3-Zero | Lampe + Qi-Ladestation | BLE-Proxy (schon drin), Präsenz/Helligkeit am Schreibtisch | – |
| `twotw-martian-handling-machine.yaml` | ESP32 D1 mini | archiviert – ersetzt durch `twotw-player.yaml`; Board frei für anderes Projekt | – | – |
| `enterprise-control.yaml` | ESP32-S3-Zero | (alter) Modell-Controller | wird durch Konsole ersetzt → frei für anderes Projekt | – |
| `s3_box3_enterprise_display_test.yaml` | ESP32-S3-Box3 | Konsolen-Prototyp, USB-Audio | nach P4-Umstieg: Sprach-Satellit in einem anderen Raum | Dauerbetrieb + ständiges Testen |
| `home-assistant-voice-09b55a.yaml` | Voice PE | Sprachassistent + Player | Nachtmodus (fertig), Präsenz (LD2410) | – |
| `nous-a1t-*.yaml` | ESP8285 | Steckdose (u. a. BRU) | Verbrauchsmessung (schon drin) | – |
| `stehlampe.yaml` | WB3L (Tuya) | Lampe | – | – |

**Frei bzw. bald frei:** Box3 (nach P4), S3-Zero vom alten `enterprise-control`, ZBDongle-P (Reserve),
Aqara Hub M2 (ungenutzt), ESP32-S3-Box (alt).

---

## 4. Projekte → mögliche Kombinationen

### Enterprise-D Konsole
| Variante | Board | Plus | Minus | Status |
|---|---|---|---|---|
| Prototyp | ESP32-S3-Box3 (320×240) | alles getestet, USB-Audio läuft | klein, RAM knapp | in Betrieb |
| Kompakt | Freenove 4" (480×320, S3) | günstig, gleiche Logik | wenig Luft für Bilder/USB | Konfiguration fertig |
| **Ziel** | **Waveshare ESP32-P4-WIFI6-Touch-LCD-7B** (1024×600) | gleiche Audio-Chips wie Box3 (Mikro/Aufwachwort), USB-A High-Speed für Jabra, 32 MB PSRAM | WLAN über C6, ESPHome-P4 noch jung | Branch `feature/enterprise-p4` |
| Alternative 7" | Guition JC1060P470 | Display fest im Treiber | Mikrofon unklar | → eher Musik-Display woanders |

Zusatz: passiver BLE-Proxy möglich (vorbereitet), Hauptschirm-Bilder (KI/Bibliothek), Isolinear-Chip-Slots.

### Steampunk-Player „The War of the Worlds“
| Variante | Board | Notiz |
|---|---|---|
| Runde Displays mit S3 (z. B. 1,28"–2,1" rund, SPI/QSPI) | ESP32-S3 + I²S-DAC | bewährt, LVGL läuft |
| Später | ESP32-S31 + rundes SPI-Display | mehr PSRAM für Cover, falls ESPHome-Unterstützung gereift |
| Audio | MAX98357A (I²S) oder ES8311 | wie Konsole: Sendspin/Music Assistant |

### Siedle Türklingel
XIAO ESP32-S3 (vom Wandtablet) + PC817-Optokoppler (24 V), Vorlage jowi24/siedle-hts-811-esphome.
Zusatz: BLE-Proxy (BRU), ggf. LD2410. Keine Experimente auf diesem Gerät.

### Wandtablet (Flur)
| Variante | Plus | Minus |
|---|---|---|
| Lenovo Tab M11 (vorhanden) | gutes Display, Helligkeitssensor | Akku bei Dauerstrom, kürzere Updates |
| PoE-Android-Panel | ein Kabel, kein Akku | teurer, Netzwerkkabel nötig |
| Samsung Tab A11+ | lange Updates | lädt mit 25 W – nicht für PoE-Splitter |

Vorlagen: `HomeAssistant/wandtablet/` (eigener Benutzer, browser_mod, LCARS-Theme mit dem Modell).

### Teelichter (Weihnachtsdeko, Akku)
ESP32-H2 oder nRF52840 (Zigbee über ZHA) + Fotowiderstand + 18650 aus Altgeräten + USB-Laderegler.
Kein WLAN (Akku). IR-Variante ohne Funkmodul als Low-Budget-Alternative.

### Igel-Futterhaus
Wemos D1 mini (ESP8266) reicht für Waage/Temperatur/Bewegung. Mit Kamera wäre ein ESP32-S3 mit Kamera
(z. B. XIAO S3 Sense) nötig.

### Schreibtischlampe (Livarno)
ESP32-S3-Zero (Konfiguration vorhanden): PWM für Helligkeit/Farbtemperatur, Qi-Ladestation schalten,
BLE-Proxy nebenbei.

### Thread / Matter
ESP32-C6-Zero als Border-Router (vorhanden). Reserve: ZBDongle-P (für OTBR), später ESP32-S31.

### Bluetooth-Abdeckung im Haus
Passive Proxys auf Geräten, die ohnehin laufen: Wasserzähler-ESP, Schreibtischlampe, TWotW-Modell,
Siedle. Aktive Verbindungen (BRU) nur auf Geräten ohne Audio-Streaming.

---

## 5. Sprachsteuerung – Zielbild

**Idee:** Home Assistant Assist mit KI-Agent (Gemini, Pipeline „StarTrek Bridge“) ersetzt mittelfristig Alexa.

| Rolle | Gerät |
|---|---|
| Wohnzimmer / Hauptgerät | Voice PE (Nachtmodus, Music Assistant) |
| Enterprise | P4-Konsole (Sprache, Hauptschirm) |
| Weitere Räume | Box3 (frei nach P4-Umstieg), später S31-Satelliten |
| Musik | Music Assistant + Sendspin auf allen Sprachgeräten |

### WAF-Checkliste (vor dem Abschalten der Alexa)
- [ ] Aufwachwort reagiert zuverlässig – auch bei Musik und aus dem Raum
- [ ] Antwortzeit wenige Sekunden (Flash-Modell, „Befehle lokal bevorzugen“)
- [ ] Timer/Wecker zuverlässig und laut genug
- [ ] Einkaufs-/To-do-Liste per Sprache
- [ ] Musik per Sprache („spiel …“) über Music Assistant
- [ ] Licht/Rollläden mit den gewohnten Namen (Aliasse)
- [ ] Nachtmodus: nachts still, keine roten LEDs
- [ ] Antworten verständlich – Star-Trek-Stil optional, nicht auf Kosten der Klarheit
- [ ] Funktioniert auch ohne Internet für Grundbefehle (lokal)
- [ ] Ehefrau-Test: eine Woche ohne Rückfall auf Alexa 😉

### Schritte
1. Gemini-Pipeline auf einem Gerät einspielen und Befehle sammeln, die nicht klappen.
2. Aliasse und Skripte (Werkzeuge) für Alltagsbefehle ergänzen (`HomeAssistant/conversation/`).
3. Parallelbetrieb: Alexa bleibt, Assist übernimmt Raum für Raum.
4. Alexa abschalten, wenn die Checkliste erfüllt ist.
