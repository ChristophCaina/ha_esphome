# Enterprise-D – Stückliste (BOM)

Alles, was für den Nachbau der Konsole im Fuß und der Beleuchtung im Modell gebraucht wird.
Die Spalte **Status** ist Christophs Stand. Wer nachbaut, ignoriert sie.

Status: ✅ vorhanden · 🛒 fehlt / bestellen · ❓ prüfen · ➖ optional / später

Stand: 09.12.2026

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
| 1 | **I²S-DAC PCM5102A** mit Cinch + 3,5-mm-Klinke (z. B. „PCM5102MK 2.0“) | Musik mit voller Qualität, Line-Out zur Anlage, Eingang für den Verstärker | 🛒 | an J7 (IO2/IO3/IO4) |
| 1 | **Stereo-Verstärker 24 V**, z. B. TPA3116D2 oder TPA3118 (2 × 30–50 W) | Lautsprecher mit voller Leistung (statt Onboard-Verstärker) | ➖ | nur falls der Onboard-Verstärker zu leise ist; läuft am 24-V-Netzteil, z. B. FiMix-Board mit Lautstärkeregler (als Obergrenze) |
| 1 | klassischer **ESP32** (WROOM, z. B. DevKit oder D1 Mini ESP32) | Bluetooth-Brücke zu Kopfhörern (A2DP) | ✅ | Firmware `tools/bt_bruecke/`, hängt am selben I²S wie der DAC |
| 1 | Jabra-Link-Dongle | Headset per USB | ➖ | USB am CrowPanel liefert keinen Strom → Bluetooth-Brücke, oder Hub mit Netzteil (siehe unten) |
| 1 | Seeed reSpeaker Flex XVF3800 Linear-4 (SKU 100099135) | mehrere Mikros + Echounterdrückung | ➖ | Idee, noch nicht entschieden |
| 1 | **Kopfhörerverstärker-Modul**, 5 V (z. B. mit PAM8908 oder TPA6132) | eigener Kopfhörer-Ausgang mit genug Lautstärke | ➖ | erst testen, ob Kopfhörer direkt am DAC reichen; Eingang an die Ausgangs-Lötpunkte des DAC |
| 1 Paar | **Cinch-Einbaubuchsen** (rot/weiß) | Line-Out in der Rückwand | 🛒 | per Kabel von den Cinch-Buchsen des DAC |
| 2 | **Klinken-Einbaubuchse 3,5 mm stereo** | Line-Out und Kopfhörer in der Rückwand | 🛒 | Kopfhörer-Buchse beschriften, damit niemand Boxen an den falschen Ausgang hängt |
| ➖ | USB-Hub mit eigenem Netzteil (oder 5 V vom Wandler auf die USB-Stromleitung) | Jabra-Dongle doch am CrowPanel | ➖ | USB am CrowPanel liefert keinen Strom; der Treiber ist seit usb_host_uac 1.5.1 fertig |

**Ton-Weg (Plan):**

```
CrowPanel ─ SPK-L/SPK-R (fest verdrahtet) ─► interne Lautsprecher
CrowPanel ─ I²S an J7 ─┬─► DAC PCM5102A ─┬─ Cinch  ─► Line-Out (Rückwand)
                       │                 ├─ Klinke ─► Line-Out (Rückwand)
                       │                 └─ Lötpunkte ─► Kopfhörerverstärker ─► Klinke „Phones“ (Rückwand)
                       └─► Bluetooth-Brücke ─► kabellose Kopfhörer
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

**Prinzip:** Direkt von hinten beleuchtet (Direct-Lit), wie im Denver-TV. Der Stab zum Modell geht mitten durch
den Leuchtkasten; Licht von der Kante würde an ihm einen Schatten werfen. Aufbau von hinten nach vorne:
Rückwand mit Reflektorfolie → COB-Streifen in parallelen Reihen → Luftraum → Diffusorplatte aus dem TV →
Diffusorfolie(n) → LCARS-Folie → Dead Front.

| Anz. | Teil | Wozu | Status | Hinweis |
|---|---|---|---|---|
| 1 | **Innenleben Denver-TV** (Diffusorplatte, Diffusor- und Prismenfolien, Reflektorfolie) | gleichmäßiges Licht hinter der Folie | ✅ | Folien liegend lagern, nur an den Kanten anfassen; Reihenfolge der Folien beim Ausbau notieren |
| 1 | **LCARS-Folie** „Master Systems Display“, ca. 70 cm | Oberseite | ✅ | |
| ? m | **COB-LED-Streifen 24 V, neutralweiß 4000 K, CRI ≥ 90**, ca. 10 W/m | Lichtquelle, in Reihen auf der Rückwand | 🛒 | Länge = Anzahl Reihen × Länge einer Reihe, siehe Faustregel unten |
| – | Alu-Flachprofil oder Alu-Blech als Träger für die Reihen | Wärme ableiten, Streifen gerade halten | 🛒 | bei 10 W/m und gedimmtem Betrieb reicht auch die Reflektorfolie auf einer Platte |
| – | Abstandshalter (gedruckt) zwischen Rückwand und Diffusorplatte | gleicher Abstand überall | 🛒 | um den Stab herum eine Hülse, innen mit Reflektorfolie beklebt |
| 1 | **MOSFET** AO3400A (SOT-23) oder fertiges Modul, das ab 3,3 V schaltet | COB-Streifen dimmen | 🛒 | IRLZ44N und IRF520-Module schalten an 3,3 V nicht sauber durch; dazu 100 Ω in die Gate-Leitung, 10 kΩ Gate → GND |
| 0,5 m | **COB-Streifen 24 V** (Rest vom selben Streifen) | Akzente: Amethyst-Streifen und „1701-D“ (bernstein) am Rahmen | ➖ | zweiter PWM-Kanal + zweiter MOSFET, damit die Akzente getrennt dimmbar sind |
| 1 | LED-Acryl schwarz (gegossen) | Dead Front über der Folie | 🛒 | erst Muster bestellen |
| – | Litze 0,5 mm² | Reihen parallel verdrahten | 🛒 | jede Reihe einzeln an die 24-V-Schiene, nicht hintereinander durchschleifen |

**Faustregel für gleichmäßiges Licht:** Abstand zwischen zwei Reihen höchstens so groß wie der Abstand
LED → Diffusorplatte. Bei 30 mm Luft also Reihen alle 30 mm. Mehr Luft gibt gleichmäßigeres Licht,
braucht aber mehr Bauhöhe. COB-Streifen eignen sich dafür gut, weil sie keine Lichtpunkte bilden.

**Beispiel:** Leuchtfläche 70 × 15 cm, 30 mm Luft → 5 Reihen à 70 cm = 3,5 m Streifen, rund 35 W bei voller
Helligkeit. Hinter einer Folie und einer Dead Front reicht meist ein Bruchteil davon.

**Offen:** Größe der Leuchtfläche und mögliche Bauhöhe (Luftraum) festlegen, dann stehen Anzahl der Reihen
und Meter fest. Alternative: die originalen LED-Leisten des Denver-TV mit ihren Streulinsen weiterverwenden.
Die sind genau dafür gebaut und kommen mit weniger Bauhöhe aus, brauchen aber einen Konstantstrom-Treiber.

**Ansteuerung in ESPHome:** `output: ledc` auf dem Pin, Frequenz etwa 20 kHz (kein Flimmern, kein Pfeifen),
darüber `light: monochromatic` mit Gamma-Korrektur.

## 5. Stromversorgung

| Anz. | Teil | Wozu | Status | Hinweis |
|---|---|---|---|---|
| 1 | **Netzteil 24 V, 90 W**, z. B. Mean Well GST90A24-P1M (3,75 A) | COB-Streifen, Verstärker, 5-V-Wandler | 🛒 | Tischnetzteil mit Kaltgerätestecker, Hohlstecker 5,5/2,5 mm; Rechnung siehe unten |
| 1 | **Abwärtswandler 24 V → 5 V**, mindestens 5 A Dauerstrom (z. B. vergossenes Modul 5 V/8–10 A) | CrowPanel, Modell-LEDs, Bluetooth-Brücke | 🛒 | billige XL4015-Platinen schaffen 5 A nur mit Kühlkörper; lieber Reserve |
| 1 | **Sicherung 24 V** (Flachsicherung 5 A mit Halter) | Schutz der 24-V-Leitung | 🛒 | direkt hinter der Einbaubuchse |
| 1 | Sicherung + Elko (≥ 470 µF) am 5-V-Ausgang | Schutz, Spannungsspitzen | 🛒 | Elko auch an jedem Modul im Modell |
| 1 | Einbaubuchse Netzteil (Hohlstecker 5,5/2,5 mm) | Rückwand | 🛒 | |
| – | Litze 0,75 mm² (24 V), 0,5 mm² (5 V) | Verkabelung | 🛒 | |

**Leistung (Schätzung):**

| Verbraucher | Leistung |
|---|---|
| COB-Streifen Leuchtkasten (Beispiel 3,5 m, gedimmt auf ca. 50 %) | 18 W |
| COB-Akzente (ca. 0,5 m) | 5 W |
| Verstärker, Lautsprecher normal laut / Spitzen | 10 W / 25 W |
| 5-V-Seite (CrowPanel, Modell, Brücke ca. 3,5 A) über den Wandler | 20 W |
| **Summe** | **ca. 55 W normal, 80 W Spitze** → 90 W reicht knapp; bei mehr Streifen oder voller Helligkeit 120 W nehmen (z. B. GST120A24, 5 A) |

## 6. Gehäuse und Mechanik

| Anz. | Teil | Wozu | Status | Hinweis |
|---|---|---|---|---|
| 1 | Alu-Rundrohr (Blende) + Alu-Vierkantrohr + Gewindestange + Einpressgewinde | Stab zum Modell | ✅ | Kabel im Spalt zwischen Rund- und Vierkantrohr |
| – | Walnuss 3 mm, Hartwachsöl | Außenhülle | 🛒 | |
| – | PETG-CF / ASA | Gestell, Rahmen | ✅ | 3D-Druck |
| – | M3-Linsenkopfschrauben (ISO 7380, M3 × 8) + Messing-Einschmelzmuttern M3 | Verschraubung | ✅ | |
| ➖ | Poti B10K + ADS1115 | Lautstärkeknopf | ➖ | Idee, ESPHome-Seite fehlt noch |

---

## Anschlüsse am CrowPanel (Überblick)

| Anschluss | Belegung |
|---|---|
| SPK-L / SPK-R (PH2.0) | Lautsprecher (Onboard-Verstärker NS4168) |
| UART3 (IO33/IO34) | LD2410B |
| I²C (IO45/IO46) | PCA9685 × 2 (Modell) |
| J7 Pin 9/11/13 (IO2/IO3/IO4) | I²S zu PCM5102A und Bluetooth-Brücke (BCLK/WS/Daten) |
| J7 Pin 15/17 (IO5/IO25) | UART zur Bluetooth-Brücke (Befehle/Meldungen) |
| J7 Pin 2 (5 V), Pin 7 (GND) | Strom für die Bluetooth-Brücke |
| J7 IO49 | PWM für die COB-Streifen im Leuchtkasten (MOSFET) |
| J7 IO50 | PWM für die COB-Akzente (MOSFET, optional) |

Freie Pins an J7 danach: IO51–IO54.
