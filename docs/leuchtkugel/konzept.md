# Leuchtkugel – Konzept und Bauplan

LED-Fuß für eine Glaskugel mit Innengravur, dimmbar über Home Assistant. Der vorhandene Holzfuß leuchtet bisher nur
an oder aus, sobald USB-Strom anliegt.

Stand: 01.01.2027 – Konzept. Noch nichts gemessen oder gebaut. Mit **≈** markierte Maße sind aus Fotos geschätzt und
**nicht** zum Drucken geeignet.

## Ziel

- Dimmbares, warmweißes Licht mit weichem Ein- und Ausblenden, keine Farb-LEDs
- Elektronik unsichtbar im Fuß, Versorgung weiter über USB (5 V)
- Erst ein gedruckter Testfuß, später ein Holzfuß mit demselben Innenleben

## Entscheidungen

| Thema | Stand | Begründung |
|---|---|---|
| **Lichtfarbe** | nur Weiß | Farb-LEDs nicht gewünscht |
| **LED-Platine** | vorhandene weiterverwenden (Vorschlag) | passt, ist hell, führt Wärme gut ab; eigene Platine nur, wenn das Licht nicht gefällt |
| **Board** | XIAO nRF52840 über Thread (Vorschlag) | wie die Teelichter, ein PWM-Kanal genügt |
| **Ersatz-Board** | XIAO ESP32-C3 mit externer Antenne | falls der Empfang unter der Aluplatine nicht reicht |
| **Aufbau** | gedrucktes Inlay, das in Testfuß **und** Holzfuß passt | Elektronik muss beim Umzug nicht angefasst werden |

## Vorhandene Teile

Runde LED-Platine aus **Aluminium**, Aufdruck `A15343`:

- 6 weiße LEDs, 3 Vorwiderstände mit Aufdruck `430` (= 43 Ω)
- Rot = +, Schwarz = −, direkt am USB-Kabel (5 V)
- Strom geschätzt 100–150 mA, also 0,5–0,7 W

## Schaltung

Die LED-Platine darf **nicht** direkt an einen Pin: Sie zieht zu viel Strom, und 3,3 V reichen für weiße LEDs kaum.
Ein Transistor schaltet deshalb die Minus-Leitung.

```text
USB-C am XIAO
   │
   ├─ 5V ───────────────────────── LED + (rot)
   │
   │                               LED − (schwarz)
   │                                  │
   │                                Drain
   └─ D0 (P0.02) ── 100 Ω ──┬────── Gate    AO3400
                          10 kΩ     Source
                            │         │
GND ────────────────────────┴─────────┘
```

| Teil | Menge | Hinweis |
|---|---|---|
| XIAO nRF52840 | 1 | Versorgung und Flashen über die eigene USB-C-Buchse |
| AO3400 (SOT-23) | 1 | Ersatz: SS8050 (D0 → 470 Ω → Basis, LED − an Kollektor, Emitter an GND; 100 Ω und 10 kΩ entfallen) |
| Widerstand 100 Ω / 10 kΩ | je 1 | der 10 kΩ hält die LEDs beim Start aus |
| Kaptonband | – | Isolierung unter der Aluplatine |

Die Vorwiderstände auf der LED-Platine bleiben. Das alte USB-Kabel entfällt.

## Mechanik

```text
            Glaskugel
          ╲___________╱
   ┌─────┐             ┌─────┐
   │Holz │  Öffnung wie│     │   Rand oben trägt die Kugel
   │  ┌──┘  im Original└──┐  │
   │  │ LED-Platine (Alu) │  │   auf Absatz im Inlay
   │  │ ≥ 3 mm Luft       │  │
   │  │ XIAO + Transistor ═══╪══ USB-C, Nut im Fuß
   │  └── Boden, lösbar ──┘  │
   └─────────────────────────┘
```

- **Fuß:** Bohrung von unten für das Inlay (Vorschlag Ø 40 mm, Forstnerbohrer). Oben bleibt ein Rand mit der
  **Originalöffnung** stehen, damit die Kugel sitzt wie bisher. Die Dicke des Randes bestimmt den Abstand Kugel–LED.
- **Inlay (PETG):** außen etwa 0,3 mm kleiner als die Bohrung, Innenraum ≈ 30 mm, Absatz für die LED-Platine,
  abnehmbarer Boden. Höhe bis zur LED-Platine ≈ 11–12 mm.
- **LED-Platine befestigen:** vorhandene Schraublöcher (≈ 20 mm Abstand) über Stege oberhalb des XIAO oder die Kerben
  am Rand. Entscheiden, sobald die Maße da sind.
- **USB-C:** Buchse zeigt nach außen. Im Fuß unten eine Nut (≈ 13 × 8 mm), damit der Stecker bis zur Buchse kommt.
- **Standfläche:** Der Fuß wird höher als das Original, deshalb unten eher breiter machen.

Die Kugel ragt in die Öffnung hinein. Eintauchtiefe bei Kugelradius `R` und Öffnungsradius `r`:
`t = R − √(R² − r²)`. Beispiel: Kugel Ø 80 mm, Öffnung Ø 37 mm → 4,5 mm. Der Rand muss dicker sein als dieser Wert,
sonst liegt die Kugel auf den LEDs.

### Funk unter der Aluplatine

Aluminium schirmt nach oben ab, zur Seite gehen Holz und PETG gut durch. Der nRF hat nur die Antenne auf der Platine:

- Antennenende an den Rand, möglichst viel Abstand zum Alu
- Empfang **vor** dem Konstruieren testen (Schritt 2)

## Software

Entwurf, geprüft nur mit `esphome config`, noch nicht auf dem Gerät. Wird erst als Gerät angelegt, wenn der
Tischaufbau läuft.

```yaml
substitutions:
  name: leuchtkugel
  friendly_name: Leuchtkugel
  comment: LED-Fuß für Glaskugel (XIAO nRF52840, Thread)

packages:
  board: !include boards/xiao_nrf52840.yaml
  base: !include common/base.yaml

ota: !remove                        # wie Teelicht: flashen per USB

network:
  enable_ipv6: true

openthread:
  device_type: MTD
  tlv: !secret thread_tlv
  force_dataset: true

# Kein Akku verbaut
binary_sensor:
  - id: !remove laedt
sensor:
  - id: !remove akku_prozent
  - id: !remove akku_spannung

output:
  - platform: zephyr_pwm
    id: led_pwm
    pin: P0.02                      # D0 → Gate AO3400
    frequency: 5kHz
    max_power: 70%

light:
  - platform: monochromatic
    id: kugel
    name: Licht
    output: led_pwm
    restore_mode: RESTORE_DEFAULT_OFF
    default_transition_length: 1500ms
    effects:
      - pulse:
          name: Atmen
          transition_length: 5s
          update_interval: 5s
          min_brightness: 70%
          max_brightness: 100%
```

- Kein Schlafmodus nötig (USB-Strom), deshalb kein `poll_period` und keine verzögerte Reaktion.
- `boards/xiao_nrf52840.yaml` bringt Akku-Entitäten mit, die hier ohne Akku sinnlos sind und deshalb entfernt werden.
- `max_power: 70%` begrenzt zum Start die Wärme, nach dem Wärmetest anpassen.
- Flashen per USB-C, Thread-OTA ist wie bei den Teelichtern nicht aktiv.
- Braucht den laufenden Thread-Border-Router (`thread-border-router.yaml`).

## Plan

### 1. Messen

- [ ] LED-Platine: Durchmesser und Dicke
- [ ] LED-Platine: Abstand der Schraublöcher (Mitte zu Mitte), Lage der Kerben
- [ ] LED-Platine: Strom an 5 V
- [ ] Fuß: Außendurchmesser und Höhe
- [ ] Fuß: Durchmesser der Öffnung, Tiefe bis zur LED-Platine
- [ ] Kugel: Durchmesser und Gewicht

### 2. Tischaufbau

- [ ] XIAO flashen, Schaltung auf dem Steckbrett, in HA dimmbar
- [ ] Empfangstest am Aufstellort, Aluplatine 3–5 mm über dem XIAO

**IO:** 24 h ohne Verbindungsabbruch, Schalten und Dimmen reagieren sofort.
**NIO:** Abbrüche oder spürbare Verzögerung → XIAO ESP32-C3 mit externer Antenne.

### 3. Lichttest

- [ ] Kugel auf den alten Fuß stellen, LEDs einzeln abdecken: Wirkt die Gravur mit Licht nur aus der Mitte klarer?

**Nein** → vorhandene Platine bleibt. **Ja** → eigene Platine mit wenigen LEDs in der Mitte prüfen.

### 4. Inlay und Testfuß drucken

- [ ] Inlay, Boden und Testfuß konstruieren, erst wenn alle Maße aus Schritt 1 da sind
- [ ] In PETG drucken, Passung von LED-Platine, XIAO und USB-Stecker prüfen
- [ ] Kugel sitzt sicher und berührt die LEDs nicht
- [ ] Dateien nach `hardware/projects/leuchtkugel/`

### 5. Einbau und Wärmetest

- [ ] Rückseite der Aluplatine mit Kapton isolieren, mindestens 3 mm Luft zum XIAO
- [ ] 2 h bei maximaler Helligkeit laufen lassen, Temperatur an der LED-Platine messen

**IO:** unter 60 °C, Inlay nicht verformt, Verbindung stabil.
**NIO:** `max_power` senken und wiederholen.

### 6. Holzfuß

- [ ] Fuß mit den Maßen des Testfußes fertigen, Inlay umsetzen
- [ ] Gerätedatei `esphome/leuchtkugel.yaml` als eigener PR

## Sicherheit

- Glaskugeln können Sonnenlicht wie eine Lupe bündeln (**Brandgefahr**): nicht in direkte Sonne stellen, auch nicht
  im ausgeschalteten Zustand.

## Offene Punkte

- [ ] Vorhandene LED-Platine endgültig bestätigen (Schritt 3)
- [ ] nRF52840 oder ESP32-C3 (Schritt 2)
- [ ] Befestigung der LED-Platine: Stege oder Randkerben
- [ ] Gewünschte Automation in HA (z. B. Dämmerung, Uhrzeit)
