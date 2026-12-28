# Enterprise-D – Stückliste (BOM)

Alles, was für den Nachbau der Konsole im Fuß und der Beleuchtung im Modell gebraucht wird.
Die Spalte **Status** ist Christophs Stand. Wer nachbaut, ignoriert sie.

Status: ✅ vorhanden · 🛒 fehlt / bestellen · ❓ prüfen · ➖ optional / später

Stand: 14.12.2026

---

## 1. Steuerung

| Anz. | Teil | Wozu | Status | Hinweis |
|---|---|---|---|---|
| 1 | **Elecrow CrowPanel Advanced 9" ESP32-P4** (DHE04209D, Board V1.2) | Display 1024 × 600 mit Touch, Steuerung, Sprache, Effekte | ✅ | ESP32-C6 für WLAN/Bluetooth ist auf dem Board |
| 1 | **HLK-LD2410B** Präsenzsensor | Display an, wenn jemand kommt | ❓ | an UART3 (IO33/IO34), siehe `praesenz.yaml` |
| 1 | microSD-Karte | – | ➖ | wird derzeit nicht genutzt |

## 2. Audio

| Anz. | Teil | Wozu | Status | Hinweis |
|---|---|---|---|---|
| 2 | **Lautsprecher Samsung BN96-45632C** (6 Ω, 10 W, Bassreflex-Gehäuse) | Effekte, Sprache, Musik | ✅ | aus einem Samsung-TV; am Onboard-Verstärker (NS4168) ca. 1,5–1,8 W pro Kanal |
| 2 | Kabel mit **PH2.0-2P-Stecker** | Lautsprecher an SPK-L/SPK-R des CrowPanel | 🛒 | Polung beachten, keinen Pol an GND |
| 1 | **I²S-DAC PCM5102A** mit Cinch + 3,5-mm-Klinke (z. B. „PCM5102MK 2.0“) | Musik mit voller Qualität, Line-Out zur Anlage, Eingang für den Verstärker | 🛒 | an J7 (IO2/IO3/IO4); FMT-Jumper auf I²S; im Warenkorb (14.12.) |
| 1 | **Stereo-Verstärker**, z. B. TPA3116D2 oder TPA3118 | Lautsprecher mit voller Leistung (statt Onboard-Verstärker) | ➖ | nur falls der Onboard-Verstärker zu leise ist; läuft an den ca. 13 V des TV-Netzteils (dort weniger Leistung als an 24 V, für 10-W-Lautsprecher reicht das), z. B. FiMix-Board mit Lautstärkeregler (als Obergrenze) |
| 1 | Jabra-Link-Dongle | Bluetooth-Headset per USB (der Dongle koppelt selbst) | ✅ | einziger Weg für Bluetooth-Kopfhörer (P4/C6 können kein Bluetooth Classic); USB am CrowPanel liefert keinen Strom → Hub mit Netzteil (siehe unten). Die frühere Bluetooth-Brücke (klassischer ESP32) ist eingestellt (20.12.2026): Knacken, Neustarts, Zusatzchip |
| 1 | Seeed reSpeaker Flex XVF3800 Linear-4 (SKU 100099135) | mehrere Mikros + Echounterdrückung | ➖ | Idee, noch nicht entschieden – siehe [Sprachteil XVF3800](../audio/xvf3800.md); würde den PCM5102A ersetzen (Line-Out über die Klinke des Boards) |
| 1 | **Kopfhörerverstärker-Modul**, 5 V (z. B. mit PAM8908 oder TPA6132) | eigener Kopfhörer-Ausgang mit genug Lautstärke | ➖ | erst testen, ob Kopfhörer direkt am DAC reichen; Eingang an die Ausgangs-Lötpunkte des DAC |
| 1 Paar | **Cinch-Einbaubuchsen** (rot/weiß) | Line-Out in der Rückwand | 🛒 | per Kabel von den Cinch-Buchsen des DAC |
| 2 | **Klinken-Einbaubuchse 3,5 mm stereo** | Line-Out und Kopfhörer in der Rückwand | 🛒 | Kopfhörer-Buchse beschriften, damit niemand Boxen an den falschen Ausgang hängt |
| ➖ | USB-Hub mit eigenem Netzteil (oder 5 V vom Wandler auf die USB-Stromleitung) | Jabra-Dongle doch am CrowPanel | ➖ | USB am CrowPanel liefert keinen Strom; der Treiber ist seit usb_host_uac 1.5.1 fertig |

**Ton-Weg (Plan):**

```
CrowPanel ─ SPK-L/SPK-R (fest verdrahtet) ─► interne Lautsprecher
CrowPanel ─ I²S an J7 ──► DAC PCM5102A ─┬─ Cinch  ─► Line-Out (Rückwand)
                                         ├─ Klinke ─► Line-Out (Rückwand)
                                         └─ Lötpunkte ─► Kopfhörerverstärker ─► Klinke „Phones“ (Rückwand)
CrowPanel ─ USB (Hub mit Netzteil) ─► Jabra-Link-Dongle ─► Bluetooth-Headset
```

Die internen Lautsprecher nutzen keinen der äußeren Anschlüsse. Sind sie am Onboard-Verstärker zu leise,
kommt der TPA3116 dazu: Eingang über angelötete Kabel an den DAC-Ausgang, die Lautsprecher fest an seine
Schraubklemmen. Seinen Lautstärkeregler einmal als Obergrenze einstellen (Lautsprecher vertragen ca. 10 W),
geregelt wird über ESPHome. Der TPA3116 darf nie an Cinch oder Klinke, beide Lautsprecher-Pole führen Spannung.

## 3. Beleuchtung im Modell

| Anz. | Teil | Wozu | Status | Hinweis |
|---|---|---|---|---|
| 1 | Fanhome USS Enterprise NCC-1701-D | – | ✅ | |
| 1 Satz | **Platinen nach badbooger** (Enterprise-D-lighting-effects, MIT): Bridge 1–3, EngRoom (Photon 2x), Neck, Nacelle × 2 | Ersatz der Original-Platinen | 🛒 | Gerber im Repo von badbooger; Bridge/EngRoom mit PCA9685 statt ESP |
| 2 | **PCA9685** (16 Kanäle PWM, I²C) | Untertasse 16 Kanäle, Stardrive 11–12 Kanäle | ❓ | Adressen per Lötbrücke unterschiedlich setzen |
| ~30 | Widerstand **510 Ω** (0805 bzw. passend zur Platine) | LED-Vorwiderstände bei 5 V statt 7,4 V | 🛒 | erst an einer Gruppe testen |
| 1 | Kabel 4-adrig (5 V, GND, SDA, SCL) durch Stab und Hals | Verbindung Fuß ↔ Modell | 🛒 | für Strom 2 Adern 18–20 AWG; Strom pro Sektion messen |
| ➖ | Bus-Puffer P82B715 | falls I²C über die Länge Probleme macht | ➖ | |

## 4. Beleuchtung im Fuß (LCARS-Folie und Akzente)

**Prinzip (Entscheidung 12.12.2026):** Die komplette **Backlight-Wanne eines Samsung 43" (Direct-LED)** ist Unterbau,
Kühlkörper und Leuchtkasten in einem (ca. 95 × 55 cm, flach liegend). Reflektorfolie, Linsen, Abstandsstifte,
Diffusorplatte und Folien bleiben, wie sie im TV abgestimmt waren. Der Stab zum Modell geht durch ein kleines Loch;
seine Halterung liegt unter dem Blech. Aufbau von unten nach oben: Wanne mit LED-Leisten → Diffusorplatte +
Folien → LCARS-Folie → Dead Front. Edge-lit (Lichtleiter) und COB-Streifen sind verworfen.

| Anz. | Teil | Wozu | Status | Hinweis |
|---|---|---|---|---|
| 1 | **Backlight-Wanne Samsung 43"** mit Reflektorfolie, Linsen, Abstandsstiften, Diffusorplatte und Folien | Leuchtkasten | ✅ | Folien liegend lagern, nur an den Kanten anfassen; 40"- und 43"-Diffusor vorhanden |
| 1 Satz | **Ersatz-LED-Leisten** für die Wanne (mit Linsen) | Lichtquelle | 🛒 | alte LEDs teils blau (Phosphor verbrannt); Teilenummer von den Leisten ablesen; **alle Leisten anschließen**, der Treiber im Netzteil erwartet die volle Kette |
| 1 | **LCARS-Folie** „Master Systems Display“ (Backlit-Folie), ca. 70 cm | Oberseite | ✅ | Loch für den Stab ist schon drin; Rest der Fläche mit blickdichtem schwarzem Vinyl kaschieren |
| – | Vinyl schwarz, blickdicht | Fläche um die Folie | 🛒 | |
| 1 | **Dead Front:** getöntes Hochglanz-Acryl 3 mm (z. B. polyvantis 7C83 GT grau 21 % oder 7C27 GT umbra 20 %) | Abdeckung über der Folie | ❓ | Muster bestellt; „DC“ = satiniert, nicht gewünscht |
| 1 | NPN-Transistor oder kleiner MOSFET (z. B. AO3400A) + Widerstände | BL_ON und DIM des TV-Netzteils vom ESP ziehen | 🛒 | erst die Pins am Mainboard-Stecker messen (offen = an/voll?) |
| ➖ | Akzent-Licht hinter der Schriftleiste „1701 D“ (amber, ggf. RGB) | Schrift in der Display-Blende leuchtet | ➖ | Farbe kommt von der LED, Schrift ist naturfarben/transparent hinter getönter Front |

**Ansteuerung in ESPHome:** Helligkeit über den DIM-Eingang des Netzteils per PWM (`output: ledc`, Frequenz nach
Messung), darüber `light: monochromatic`; im Dauerbetrieb höchstens 70–80 % (`max_power`). BL_ON schaltet das
Backlight ganz aus.

## 5. Stromversorgung

| Anz. | Teil | Wozu | Status | Hinweis |
|---|---|---|---|---|
| 1 | **Netzteil aus dem Samsung-TV** | Backlight (eigener LED-Treiber) und ca. 13 V für alles andere | ✅ | läuft ohne Mainboard sofort an (getestet); sitzt hinten auf der Wanne, im Holzrahmen verborgen; Abdeckung über der Platine (Rest der TV-Rückwand oder PETG-Haube mit Lüftung) |
| 1 | **Kaltgeräte-Einbaubuchse C8** + kurzes Kabel mit C7-Stecker | 230 V in der Rückwand | 🛒 | falls die Buchse fest auf der Netzteilplatine sitzt; Zugentlastung |
| 1 | **Abwärtswandler ca. 13 V → 5 V**, mindestens 5 A Dauerstrom | CrowPanel, Modell-LEDs, USB-Hub | 🛒 | billige XL4015-Platinen schaffen 5 A nur mit Kühlkörper; lieber Reserve |
| 1 | Sicherung + Elko (≥ 470 µF) am 5-V-Ausgang | Schutz, Spannungsspitzen | 🛒 | Elko auch an jedem Modul im Modell |
| – | Litze 0,75 mm² (13 V), 0,5 mm² (5 V) | Verkabelung | 🛒 | |

**Offen:** Belastbarkeit der 13-V-Schiene vom Aufkleber ablesen, dann die Leistungsrechnung neu machen
(5-V-Seite ca. 3,5 A ≈ 20 W, Verstärker nur falls nötig).

## 6. Gehäuse und Mechanik

| Anz. | Teil | Wozu | Status | Hinweis |
|---|---|---|---|---|
| 1 | Alu-Rundrohr (Blende) + Alu-Vierkantrohr + Gewindestange + Einpressgewinde | Stab zum Modell | ✅ | Kabel im Spalt zwischen Rund- und Vierkantrohr |
| – | Walnuss 3 mm, Hartwachsöl | Außenhülle | 🛒 | |
| – | PETG schwarz | Display-Blende, Träger, Gestell | ✅ | 3D-Druck, Sichtteile 100 % Infill |
| 1 | **PETG transluzent grau** (getönt, z. B. Anycubic „Transluzent Grau“) | durchgehende Frontschicht der Blende (Dead-Front) | 🛒 | Stärke mit `5_testkachel.3mf` festlegen (0,4–1,2 mm) |
| 1 | PETG naturfarben oder transparent | Kern von Schrift und Kappen der Schriftleiste | ❓ | naturfarben streut das Licht gleichmäßiger |
| 2 + 2 | **Flachstahl 10 × 1 mm**, 2 × ca. 222 mm + 2 × ca. 14 mm | in Blende und Schriftleiste eingedruckt (Druckpause bei 3,8 mm) | 🛒 | Gegenstück zu den Magneten im Holz |
| 10 | **Magnete Ø 6 × 2 mm** | im Holz, halten Blende und Leiste | ❓ | vorhandene Magnete ausmessen, Maß im Skript anpassen |
| 8 | Holzschrauben ca. 3,5 mm (Senkkopf) | Display-Träger an die Holzrückseite | ❓ | |
| – | Holzplatte für die Front | Display-Ausschnitt 211,5 × 127,3 mm | ❓ | Stärke noch offen (Skript rechnet mit 8 mm) |
| – | M3-Linsenkopfschrauben (ISO 7380, M3 × 8) + Messing-Einschmelzmuttern M3 | Verschraubung | ✅ | |
| ➖ | Poti B10K + ADS1115 | Lautstärkeknopf | ➖ | Idee, ESPHome-Seite fehlt noch |

---

## Anschlüsse am CrowPanel (Überblick)

| Anschluss | Belegung |
|---|---|
| SPK-L / SPK-R (PH2.0) | Lautsprecher (Onboard-Verstärker NS4168) |
| UART3 (IO33/IO34) | LD2410B |
| I²C (IO45/IO46) | PCA9685 × 2 (Modell) |
| J7 Pin 9/11/13 (IO2/IO3/IO4) | I²S zu PCM5102A (BCLK/WS/Daten) |
| J7 Pin 15/17 (IO5/IO25) | frei (früher UART zur Bluetooth-Brücke) |
| J7 Pin 2 (5 V), Pin 7 (GND) | Strom für den DAC |
| J7 IO49 | PWM für DIM des TV-Netzteils (Backlight-Helligkeit) |
| J7 IO50 | BL_ON des TV-Netzteils bzw. Akzent-Licht Schriftleiste (offen) |

Freie Pins an J7 danach: IO51–IO54.

## 7. Display-Halter

Gedruckte Teile, Bohrlehre und Holzschablone für das CrowPanel in der Holzfront:
[`hardware/projects/enterprise/stl/display_halter/`](../../hardware/projects/enterprise/stl/display_halter/)
(PR #28). Einbau von hinten, Blende vorne mit Schriftleiste „1701 D“ links und 30 mm breitem unterem Rand für den
Präsenzsensor.
