# Enterprise-D – Referenzen & Quellen

Sammlung für die Licht- und Sound-Steuerung des Fanhome-/Eaglemoss-Modells
„Build the USS Enterprise NCC-1701-D" (1:900, gleiche Partwork-Reihe wie DeAgostini).
Stand: 24.11.2026

---

## 1. Community-Umsetzungen für genau dieses Modell

### badbooger – Enterprise-D Prop Controller (ESP32, Arduino-IDE)
https://github.com/badbooger/Enterprise-D-lighting-effects · Lizenz Code/PCB: MIT

- Ersetzt die Original-PCBs durch eigene ESP32-Platinen (Drop-in) – **wir behalten die Original-PCBs**, aber die Doku ist trotzdem Gold wert
- Untertasse: ESP32-S3 („Bridge", 18 LED-Gruppen + DY-SV17F-Soundplayer, 25 TNG-Sounds)
- Stardrive: XIAO ESP32-C3 („EngRoom", 10 LED-Gruppen)
- Bedienung: LCARS-PADD (Waveshare ESP32-S3 7" bzw. 2,8", LVGL) – Kopplung per **ESP-NOW** (Kanal 1, kein WLAN im Betrieb), WLAN nur für OTA
- Effekte: Startup, Shutdown, Damage, Warp, Navigation
- Nützlich für uns:
  - [`HARDWARE.md`](https://github.com/badbooger/Enterprise-D-lighting-effects/blob/main/HARDWARE.md): **Sektions-Karte der Untertasse** (18 Gruppen, Original-Stecker-Nummern je PCB, oben/unten), Stardrive-Steckerliste (Deflektor 03G, Beacon 74G, Impuls 14d, Photon-Launcher am Battle-Bridge-PCB), Strombudget
  - Strom: Original-Kit 4,5 V / 820 Ω ≈ **1,6 mA pro LED**; ganze Untertasse (170 LEDs) ≈ 300–370 mA, Stardrive (50 LEDs) ≈ 90–110 mA → Modell gesamt < 1 A
  - Warpgondeln: 6× blaue 1206-LEDs je Gondel (3 Paare, 1 Transistor)
  - Photon-Torpedo: Original-LED am Battle-Bridge-PCB (Pins 1/2) – Tipp dort: **gegen rote LED tauschen**; optional zweiter (achterlicher) Launcher
  - Lehren: Strapping-Pins (GPIO 9 beim C3) nicht mit Transistor-Basen belasten; keine Pull-downs an Basen nötig
- Timing in der Firmware (`Bridge_ESP.ino`): `blinkIntervalMs = 500` (NAV-Umschalten alle 500 ms → 1 s Periode), Startup: 300 ms pro Fenster-Schritt, 800 ms vor NAV/Antrieben, Damage-Alarm 2,5 s vor Schadenssound
- Sounds nicht im Repo, Quelle dort: https://trekcore.com/audio/

### My Enterprise D (myenterprised.com) – Arduino-Umbau
- „No Blink Mod": https://myenterprised.com/no-blink-mod/
  - Ab Werk blinken die **roten/grünen Formationslichter** an Untertasse (PCB 1, Stage 31, Buchsen W und G/R), Hals (Neck-PCB, Stage 22), Battle Section (PCB Stage 61, Buchse D) und Gondel-Lichtleisten – schnell und unsynchron
  - Kernaussage: beim Studiomodell blinkten nur die **Beacons oben/unten**, die Formationslichter in der Regel **nicht**
  - Mod: Pins am Blink-IC überbrücken → Dauerlicht
- „First Light Test": https://myenterprised.com/mods/model-remodel/first-light-test/
  - Arduino Uno + IR-Fernbedienung + 4-Kanal-MOSFET-Board, Formationslichter auf Dauerstrom

### YouTube
- „Modifying the fanhome Enterprise-D build": https://www.youtube.com/channel/UC3PGGPkal1evgqD98SB-gPw

---

## 2. Kanon / Studiomodell

- **Ex Astris Scientia – Navigation Lights on Starfleet Ships**: https://www.ex-astris-scientia.org/articles/navigation-lights.htm
  - Enterprise-D: Positionslichter an **Ober- und Unterkante der Untertasse** + ein Paar **ganz achtern**
  - Backbord rot, Steuerbord grün (in TNG oft gelblich/weißlich durch Compositing, auch in HD)
  - Falle: Beim **2-Fuß-Modell (Staffel 2)** waren die Lichter **vertauscht** (z. B. „The Child")
  - Vergleich: TOS-Enterprise und NX-01 blinkten ca. alle 2 s, Excelsior/Grissom Dauerlicht
- **TrekBBS – Lighting on the Enterprise TNG**: https://www.trekbbs.com/threads/lighting-on-the-enterprise-tng.318665
  - Referenz 6-Fuß-Modell: blinkend nur **hinter der Brücke** und **vor dem Traktorstrahl-Emitter** (unten); restliche Positionslichter dauerhaft an
  - Farben: weiß vorne/hinten, rot backbord, grün steuerbord
  - Blinkrate schwankt zwischen Einstellungen (Footage beschleunigt/verlangsamt, gespiegelte Shots, mehrere Modelle)

---

## 3. Allgemeine Modellbau-Timings

| Quelle | Strobe | Positionslichter |
|---|---|---|
| rweather Arduino-Lib „Star Trek" – https://rweather.github.io/arduino-projects/blink_startrek.html | 70 ms an / 830 ms aus (0,9 s) | 1000 ms an / 1000 ms aus |
| Pat Amaral, Flasher-Board – https://starshipmodeler.com/tech/pa_flash.htm | kurzer heller Blitz ≈ 1/s | „Marker" ≈ 1 s an / 1 s aus |
| badbooger (Fanhome D) | – | 500 ms Umschalten (1 s Periode) |
| Hugh Beauchamp, Revell 2009 (Doppelblitz) – https://www.therpf.com/forums/threads/star-trek-2009-uss-enterprise-revell-kit-build-finished-page-3.218311/post-3649597 | 30 ms Blitz, 120 ms Abstand, 3000 ms Pause | Dauer |

---

## 4. Ableitung für unser Projekt

**Standard „TNG / Studiomodell"**
- Positionslichter rot/grün/weiß: **Dauerlicht** (Effekt „Blinken" optional: 1 s an / 1 s aus)
- Beacon **hinter der Brücke** (oben) und **vor dem Traktor-Emitter** (unten): kurzer Blitz **60–80 ms**, Periode **~1–1,5 s**, unten leicht versetzt
- Alle Zeiten als `number`-Entitäten in HA einstellbar

**Kanäle** (siehe `claude/enterprise-fuss.md` im Projekt)
- Verdrahtung nach Funktion (gleicher Takt = ein Kanal), Konfiguration nach Sektion (Namen/Gruppen: Untertasse oben/unten, Hals, Stardrive, Gondeln)
- Positionslichter (Dauer, dimmbar) → PCA9685; Beacons → PCF8574 oder PCA9685
- Original-Blink-ICs: bei Bedarf per „No Blink Mod" auf Dauerlicht, dann übernimmt der ESP

**Offen**
- Eigenes zusätzliches Positionslicht an der Brücke: Dauerlicht oder Teil des Beacons?
- Strom pro Sektion am eigenen Modell messen (Werte oben sind badboogers Umbau)
