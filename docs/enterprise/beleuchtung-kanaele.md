# Enterprise-D – Lichtkanäle im Modell

Stand: 29.12.2026 – Entwurf für eigene Platinen (ohne die EasyEDA-Quellen von badbooger).

## Grundsatz

- **Kein ESP im Modell.** Die Konsole (CrowPanel, Anschluss I²C1) steuert alle Lichter über zwei **PCA9685**:
  einer im Stardrive, einer in der Untertasse.
- Kabel: CrowPanel → Fuß → Stab → **Stardrive-Platine** → durch den Hals → **Untertassen-Platine**.
  Vier Adern: 5 V, GND, SDA, SCL (bei 100 kHz und < 1 m Kabel unproblematisch).
- Alle Effekte laufen in **einer** Firmware und damit exakt synchron (Warpsprung, Einschalten Gruppe für Gruppe).
- Gruppen und Pins von badbooger dienen als Vorlage (`HARDWARE.md` im Fork
  ChristophCaina/Enterprise-D-lighting-effects), damit die Verkabelung im Modell zu seiner Aufteilung passt.

## PCA9685 Stardrive (Adresse 0x40)

| Kanal | Gruppe | Effekte | bei badbooger | Strom (Schätzung) |
|---|---|---|---|---|
| 0 | Fenster Hals (Rückseite Hals + beide Kampfbrücken) | an/aus, einblenden, Flackern | GPIO 20 | ~35 mA |
| 1 | Fenster Maschinenraum oben | an/aus, einblenden, Flackern | GPIO 7 | ~20 mA |
| 2 | Fenster Maschinenraum unten | an/aus, einblenden, Flackern | GPIO 21 | ~20 mA |
| 3 | Warpgondel links | Warpsprung, Ausfall/Flackern | GPIO 8 | ~10 mA (COB: messen) |
| 4 | Warpgondel rechts | Warpsprung, Ausfall/Flackern | GPIO 3 | ~10 mA (COB: messen) |
| 5 | Deflektor | an/aus, Pulsieren | GPIO 6 | ~10 mA (COB-Streifen: ~50–100 mA) |
| 6 | Impuls Stardrive | an/aus, Hochfahren | GPIO 10 | ~5 mA |
| 7 | Photonentorpedo vorne | Laden + Abschuss | GPIO 4 | ~5 mA |
| 8 | Photonentorpedo achtern (optional) | Laden + Abschuss | GPIO 9 („Photon 2x“) | ~5 mA |
| 9 | **NAV – ganzes Schiff** (Stardrive, Hals, Gondeln, Untertasse, eigenes Positionslicht an der Brücke) | Dauerlicht oder Blinken | GPIO 5 | ~15–25 mA |
| 10 | Beacon oben (LED im Stardrive, Licht per LWL nach oben) | Blitzen | – | ~5 mA |
| 11 | Beacon unten (74G – Beacon oder Positionslicht? am Modell klären) | Blitzen, Versatz zu oben einstellbar | – | ~5 mA |
| 12–15 | Reserve (weitere Fenstergruppen für Flackern, eigene Lichter) | | | |

## PCA9685 Untertasse (Adresse 0x41)

| Kanal | Gruppe | Effekte | bei badbooger | Strom (Schätzung) |
|---|---|---|---|---|
| 0–14 | Fenstergruppen G01–G15 (wie badbooger; Fenster zufällig verteilt) | einblenden Gruppe für Gruppe, Flackern, Energieausfall | GPIO 6, 7, 35, 5, 15, 21, 16, 14, 13, 12, 11, 10, 8, 3, 9 | je ~20 mA |
| 15 | Impuls Untertasse links + rechts (ein Kanal) | an/aus, Hochfahren | GPIO 36 + 37 | ~10 mA |

Keine Reserve auf der Untertasse. Neue Lichter dort bekommen einen Kanal am Stardrive-Chip und ein Kabel nach oben
(wie NAV und Beacon).

Einschaltreihenfolge der Fenster bei badbooger (als Ausgangspunkt):
`G15 → G14 → G02 → G01+G02 → G09 → G08+G10 → G07+G11 → G06+G12 → G06+G13`.

## Strom

- badbooger: Untertasse 170 LEDs (85 Paare), Stardrive 50 LEDs (25 Paare), etwa 3,5 mA pro Paar.
- Bei 5 V: **Untertasse ≈ 300 mA, Stardrive ≈ 90–130 mA, zusammen < 0,5 A** (ohne COB-Streifen).
- LED-Vorwiderstände für 5 V: **≈ 510 Ω** (bei badbooger berechnet, nicht getestet) → vor der Bestellung an einer
  Gruppe ausprobieren.
- Netzteil im Fuß: 5 V, mindestens 2 A (Reserve für COB-Streifen und Einschaltstrom).

## Schaltung pro Kanal

Ein PCA9685-Ausgang liefert nur wenige mA, eine Fenstergruppe braucht ~20 mA. Darum schaltet jeder Kanal über einen
kleinen MOSFET:

```
5 V ── Vorwiderstand ── LED(s) ──┐
                                 Drain
PCA9685-Ausgang ── 100 Ω ── Gate   AO3400A (N-MOSFET, SOT-23)
                      └─ 100 kΩ ─ GND   Source ── GND
```

- **PCA9685 an 3,3 V**, nicht an 5 V: Das CrowPanel spricht I²C mit 3,3 V, bei 5 V Versorgung erkennt der PCA9685 das
  nicht sicher als „High“. 3,3 V liefert ein kleiner Spannungsregler auf jeder Platine (z. B. AP2112K-3.3).
- AO3400A schaltet schon mit 3,3 V am Gate voll durch.
- Ausgänge im Totem-Pole-Modus (ESPHome-Standard), `OE` fest an GND.
- 100 kΩ halten die MOSFETs beim Einschalten aus, damit nichts aufblitzt.

## Bauteile pro Platine

| Teil | Anzahl | Hinweis |
|---|---|---|
| PCA9685PW (TSSOP-28) | 1 | |
| AO3400A (SOT-23) | 16 | ein MOSFET pro Kanal |
| Widerstand 100 Ω (0603) | 16 | Gate |
| Widerstand 100 kΩ (0603) | 16 | Gate nach GND |
| Spannungsregler 3,3 V (AP2112K-3.3, SOT-23-5) | 1 | + 2 × 1 µF |
| Kondensatoren 100 nF + 10 µF | je 1 | am PCA9685 |
| Pull-ups 4,7 kΩ für SDA/SCL | 2 | **nur auf der Stardrive-Platine** bestücken |
| Lötbrücken A0–A5 | – | Untertasse: A0 geschlossen → 0x41 |
| Stecker Bus (JST-PH, 4-polig) | 2 | Stardrive: rein + weiter zur Untertasse; Untertasse: nur rein |
| Stecker LED-Gruppen | 16 | Typ passend zur Verkabelung im Modell (am Modell klären) |

Die LED-Vorwiderstände sitzen dort, wo sie heute sitzen (Original- bzw. Verteiler-Platinen in Hals und Gondeln).

## Programm für den Schaltplan

**EasyEDA (Pro)** statt KiCad:

- läuft im Browser, kein Installieren
- Bauteile mit Gehäuse und Lötbild direkt aus dem JLCPCB-Katalog, Bestellung mit Bestückung aus dem Programm heraus
- badbooger hat in EasyEDA gearbeitet – kommen seine Quellen doch noch, lassen sie sich direkt öffnen
- KiCad kann mehr, ist für den Einstieg aber deutlich steiler

## Offen

- [ ] Verkabelung im Modell: welche Stecker/Leitungen kommen an welcher Stelle an (Fotos der Original-Platinen)?
- [ ] Platinen-Umriss und Bohrungen: aus den Gerbern im Fork übernehmen (`enterprise documentation/PCB Design/`)
- [ ] Strom pro Gruppe bei 5 V messen, 510 Ω an einer Gruppe testen
- [ ] 74G: Beacon oder Positionslicht?
- [ ] Gondeln: Original-LEDs oder COB-Streifen (dann Strom neu rechnen)
- [ ] Gesamtstrom → Netzteil im Fuß festlegen
