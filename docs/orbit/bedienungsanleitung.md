# Orbit – Bedienungsanleitung

<p class="titel"><img src="bilder/orbit_start.png" width="300" alt="Orbit, Startseite mit Uhrzeit"></p>

Der Orbit ist ein Musik-Player mit Wecker und Sprachassistentin. Bedient wird er über das runde Display mit Touch
und über den Drehring um das Display.

> Stand: Januar 2027. Musik, Weckton und Sprachassistenz brauchen das Audio-Board, das noch folgt. Bis dahin
> zeigen die Seiten schon, was kommt, Ton gibt es aber noch nicht.

<!-- nur-github -->
**Inhalt:** [Bedienelemente](#bedienelemente) · [Regeln](#die-regeln--auf-jeder-seite-gleich) · [Uhr](#die-uhr) · [Menü](#das-menü) ·
[Schnellfeld](#schnellfeld) · [Timer](#timer) · [Wecker](#wecker) · [Luna](#luna-die-sprachassistentin) ·
[Einstellungen](#einstellungen-und-diagnose) · [Nachtmodus](#nachtmodus) · [Home Assistant](#einstellungen-in-home-assistant) ·
[Kurzübersicht](#kurzübersicht)
<!-- /nur-github -->

## Bedienelemente

| Bedienung | So geht's |
|---|---|
| **Drehen** | Drehring nach rechts oder links drehen. Stellt den Wert der Seite, die gerade zu sehen ist |
| **Drücken** | Den Drehknopf mit dem Display kurz eindrücken, bis es klickt |
| **Halten** | Gedrückt halten. Nach gut einer halben Sekunde startet die **Sprachassistenz**, Luna erscheint sofort – man muss nicht loslassen |
| **Tippen** | Mit dem Finger auf einen Knopf oder Eintrag tippen |
| **Wischen** | Mit dem Finger über das Display streichen: nach links, rechts, oben oder unten |

### Die Regeln – auf jeder Seite gleich

| Geste | Bedeutung |
|---|---|
| **Drücken** oder **Tippen** | eine Ebene **tiefer**: öffnen, auswählen. Gibt es keine tiefere Ebene, die Hauptaktion der Seite (z. B. Timer starten) |
| **Nach rechts wischen** oder **„‹“** am linken Rand antippen | eine Ebene **zurück** |
| **Drehen** oder **nach oben/unten wischen** | blättern oder einen Wert ändern. Ausnahme: Helligkeit und Lautstärke nur mit dem Drehring oder am Bogen, damit Wischen nichts verstellt |
| **Gedrückt halten** | **Sprachassistenz** (klingelt der Wecker: Wecker aus) |

Die Seiten kehren von selbst zur Uhr zurück, wenn eine Weile niemand etwas tut.

```
Uhr
├── Drücken, nach oben/unten wischen  →  Menü
│     ├── Medien  →  Läuft gerade (Player-Seite), Radio, Alben, Künstler, Playlists
│     ├── Wecker  →  Wecker bearbeiten
│     ├── Timer
│     └── Einstellungen
└── nach links wischen  →  Schnellfeld
```

## Die Uhr

<table class="bilder"><tr>
<td><img src="bilder/orbit_start.png" width="220" alt="Uhr"><br>Uhr mit Datum und nächstem Wecker</td>
</tr></table>

Die Uhr ist die Startseite. Sie zeigt Uhrzeit und Datum, darunter den nächsten Wecker in den kommenden 24 Stunden
(„WECKER 06:45“). Läuft ein Timer, steht die Restzeit klein oben. Der Bogen am Rand zeigt die Lautstärke. Ist das Mikrofon stumm geschaltet,
steht unten ein durchgestrichenes Mikrofon.

| Auf der Uhr | Was passiert |
|---|---|
| Drehen | **Helligkeit** des Displays. Läuft Musik oder spricht Luna, stellt das Drehen die **Lautstärke** |
| Drücken | Öffnet das **Menü** |
| Nach oben oder unten wischen | Öffnet das **Menü** |
| Nach links wischen | Öffnet das **Schnellfeld** |
| Gedrückt halten | **Sprachassistenz** |

**Feineinstellung:** Beim Drehen erscheint der Wert groß in der Mitte, in Schritten von 5 %. Drückt man, solange
der Wert zu sehen ist, geht es in 1-%-Schritten weiter (die Zahl wird heller). Nochmal drücken schaltet zurück.

## Das Menü

<table class="bilder"><tr>
<td><img src="bilder/orbit_menue.png" width="220" alt="Menü"><br>Menü, „Medien“ gewählt</td>
<td><img src="bilder/orbit_menue_einstellungen.png" width="220" alt="Menü Einstellungen"><br>„Einstellungen“ gewählt</td>
</tr></table>

Die Einträge laufen im Kreis durch die Mitte. Der gewählte Eintrag liegt auf dem goldenen Band.

| Im Menü | Was passiert |
|---|---|
| Drehen oder nach oben/unten wischen | Blättern |
| Drücken oder auf das Band tippen | Eintrag öffnen |
| Nach rechts wischen, „‹“ | Zurück zur Uhr (von selbst nach 30 s) |

| Eintrag | Öffnet |
|---|---|
| **Medien** | Läuft gerade (Player-Seite), Radio-Favoriten und Bibliothek aus Music Assistant |
| **Wecker** | Wecker einstellen |
| **Timer** | Eieruhr |
| **Einstellungen** | Helligkeit und Diagnose |

## Schnellfeld

<table class="bilder"><tr>
<td><img src="bilder/orbit_schnellfeld.png" width="220" alt="Schnellfeld"><br>Schnellfeld mit Helligkeit</td>
</tr></table>

Das Schnellfeld öffnet sich mit **Wischen nach links** auf der Uhr. Es stellt Helligkeit oder Lautstärke ein,
ohne lange zu suchen.

- **Drehen** oder am Bogen **ziehen**: Wert ändern
- **Drücken** oder den rechten Knopf antippen: zwischen Helligkeit und Lautstärke wechseln
- **Linker Knopf:** Mikrofon stumm schalten (durchgestrichenes Mikrofon = stumm)
- Zurück: nach rechts wischen, „‹“ oder 10 s warten

## Medien

<table class="bilder"><tr>
<td><img src="bilder/orbit_medien.png" width="220" alt="Medien"><br>Medien</td>
<td><img src="bilder/orbit_medien_liste.png" width="220" alt="Radio-Favoriten"><br>Radio-Favoriten</td>
</tr></table>

Menü → **Medien**: eine Liste wie das Menü.

- **Läuft gerade** öffnet die Player-Seite.
- **Radio** zeigt die Radio-Favoriten aus Music Assistant. Was du in Music Assistant als Favorit markierst,
  erscheint hier.
- **Alben**, **Künstler**, **Playlists**: die Bibliothek von Music Assistant. Künstler (mit „›“) öffnen erst
  ihre Alben.
- **Drehen** oder Wischen blättert, **Drücken** oder Tippen spielt ab, danach kommt die Player-Seite.
  „Weitere ...“ am Ende lädt die nächsten Einträge.
- Zurück: nach rechts wischen oder „‹“ (eine Ebene hoch, oben zurück ins Menü), nach 60 s von selbst zur Uhr.

Dafür muss der Orbit in Home Assistant Aktionen ausführen dürfen (ESPHome-Integration → Orbit → Optionen), und
das Skript „MA Bibliothek“ muss in HA angelegt sein (siehe `HomeAssistant/music_assistant/`).

## Player

<table class="bilder"><tr>
<td><img src="bilder/orbit_player.png" width="220" alt="Player"><br>Musik läuft</td>
</tr></table>

Startet Musik (zum Beispiel über Music Assistant), während die Uhr zu sehen ist, kommt die Player-Seite nach
vorne. Startet sie, während du im Menü oder in den Einstellungen bist, kommt die Player-Seite, sobald du zur Uhr
zurückkehrst. Verlässt du die Player-Seite selbst (nach rechts wischen oder „‹“), bleibt die Uhr stehen, bis die
nächste Wiedergabe beginnt. Über Menü → **Medien** → **Läuft gerade** lässt sie sich auch von Hand öffnen.

- Oben die Uhrzeit, in der Mitte **Titel** und darunter **Interpret · Album** (lange Namen laufen durch), der Bogen
  zeigt den **Fortschritt** des Titels.
- **Cover:** Schickt Music Assistant ein Album-Cover, erscheint es rund oben; Text und Knöpfe rücken darunter.
  Die Uhr ist dann ausgeblendet – ein Tipp aufs Cover zeigt sie 5 Sekunden lang groß über dem Cover (noch ein Tipp blendet sie aus).
  Abschalten lässt es sich in den Einstellungen („Cover“) oder in Home Assistant („Orbit Cover zeigen“).
- Knöpfe: **zurück**, **Wiedergabe/Pause**, **weiter**.
- **Drehen** stellt die **Lautstärke**, **Drücken** hält die Wiedergabe an, erneutes Drücken spielt weiter – auch direkt nach dem Drehen.
- Nach rechts wischen oder „‹“ → Uhr. Die Musik läuft weiter.
- Ist die Wiedergabe zu Ende, geht der Orbit von selbst zurück zur Uhr. Bei Pause bleibt die Seite stehen.

## Timer

<table class="bilder"><tr>
<td><img src="bilder/orbit_timer.png" width="220" alt="Timer"><br>Timer läuft</td>
<td><img src="bilder/orbit_timer_angehalten.png" width="220" alt="Timer angehalten"><br>Angehalten: Weiter oder Zurücksetzen</td>
</tr></table>

Menü → **Timer**. Es können mehrere Timer gleichzeitig laufen – am Gerät gestellt oder per Sprache
(„Stelle einen Timer für die Nudeln auf 8 Minuten“).

**Neuen Timer stellen**

1. Gibt es noch keinen Timer, ist die Seite gleich zum Stellen bereit. Sonst zu **„Neuer Timer“** drehen und drücken.
2. **Drehen** oder nach oben/unten wischen stellt die Minuten (1–120).
3. **Drücken** oder auf die Zeit **tippen** startet den Timer. Der Bogen zeigt die Restzeit.

**Laufende Timer**

- **Drehen** blättert durch die Timer, oben steht der Name und z. B. „1/2“.
- Einen am Gerät gestellten Timer **hält Drücken an**. Nochmal drücken zeigt **„Weiter“** und **„Zurücksetzen“**:
  drehen wählt, drücken (oder antippen) führt aus. Zurücksetzen entfernt den Timer und stellt seine Minuten
  für einen neuen Start bereit.
- Per Sprache gestellte Timer führt Home Assistant: anhalten oder abbrechen per Sprache
  („Brich den Nudel-Timer ab“).
- Ist die Zeit um, kommt die Seite nach vorne: „Zeit ist um“ mit dem Namen. Drücken oder Tippen bestätigt.

Verlassen: nach rechts wischen, „‹“ oder **„Zurück“** antippen (→ Menü). Die Timer laufen weiter; der nächste
steht klein auf der Uhr, „+1“ heißt: noch ein weiterer läuft.

## Wecker

Der Orbit hat zwei Wecker, jeder mit eigener Zeit und eigenen Wochentagen.

### Wecker-Liste

<table class="bilder"><tr>
<td><img src="bilder/orbit_wecker.png" width="220" alt="Wecker-Liste"><br>Menü → Wecker</td>
</tr></table>

- Jede Zeile zeigt Weckzeit, Wochentage und einen **Schalter** (Ein/Aus). Ein ausgeschalteter Wecker ist grau.
- **Drehen** oder nach oben/unten wischen wählt die Zeile (goldener Rahmen), **Drücken** oder **Tippen** öffnet sie.
- Den Schalter direkt antippen schaltet den Wecker ein oder aus.
- **„Schlummern … min“**: Drücken oder Tippen wechselt die Schlummerdauer: 5, 9, 10, 15 oder 20 Minuten.

### Wecker bearbeiten

<table class="bilder"><tr>
<td><img src="bilder/orbit_wecker_bearbeiten.png" width="220" alt="Wecker bearbeiten"><br>Minute gewählt (gold)</td>
</tr></table>

- **Drücken** geht weiter: Stunde → Minute → Tage. Die gewählte Stelle ist gold.
- **Drehen** (oder nach oben/unten wischen) stellt die Stunde in 1er-, die Minute in 5er-Schritten.
- Bei den **Tagen** wählt Drehen einen Tag (Rahmen), **Drücken** schaltet ihn: gold = an diesem Tag wecken.
- Direkt geht es auch mit **Tippen**: auf die Stunde, die Minute oder einen Tag.
- **Schalter oben:** Wecker ein oder aus.
- Jede Änderung gilt sofort. Wer eine Zeit stellt, schaltet den Wecker damit auch ein.
- Zurück: nach rechts wischen, „‹“ oder **„Zurück“** (→ Liste).

### Wenn der Wecker klingelt

<table class="bilder"><tr>
<td><img src="bilder/orbit_wecker_klingelt.png" width="220" alt="Wecker klingelt"><br>Wecker klingelt</td>
</tr></table>

| Aktion | So geht's |
|---|---|
| **Schlummern** | „Schlummern“ antippen oder **drücken**. Es klingelt nach der Schlummerdauer wieder, die Seite zeigt „Schlummern bis 06:54“ |
| **Aus** | „Aus“ antippen oder **gedrückt halten**. Danach erscheint wieder die Uhr |

Der Ton wird langsam lauter, bis zur eingestellten Wecker-Lautstärke. Ohne Reaktion hört er nach einer Stunde
von selbst auf.

## Luna, die Sprachassistentin

Luna erscheint nur, solange die Sprachassistenz arbeitet, und geht danach von selbst zurück zur Uhr. Starten lässt
sie sich mit dem Aufwachwort **„Hey Luna“** oder durch **Gedrückthalten** auf jeder Seite: Nach gut einer halben Sekunde hört sie zu.

<table class="bilder"><tr>
<td><img src="bilder/orbit_luna_zuhoeren.png" width="150" alt="Zuhören"><br>Zuhören</td>
<td><img src="bilder/orbit_luna_denken.png" width="150" alt="Denken"><br>Denken</td>
<td><img src="bilder/orbit_luna_sprechen.png" width="150" alt="Sprechen"><br>Sprechen</td>
</tr><tr>
<td><img src="bilder/orbit_luna_bereit.png" width="150" alt="Bereit"><br>Fertig</td>
<td><img src="bilder/orbit_luna_fehler.png" width="150" alt="Fehler"><br>Fehler</td>
<td><img src="bilder/orbit_luna_durchsage.png" width="150" alt="Durchsage"><br>Durchsage</td>
</tr></table>

| Luna | Bedeutet |
|---|---|
| Helle, große Augen, Schnurrhaare aufgestellt | Sie **hört zu**: jetzt die Frage stellen |
| Schmale Augen, die Pupillen wandern hin und her | Sie **denkt** nach |
| Der Mund bewegt sich | Sie **antwortet** |
| Fröhliche Augen, nach 5 s wieder die Uhr | **Erledigt** |
| Müde Augen, trauriger Mund, Schnurrhaare hängen, nach 5 s die Uhr | Etwas hat **nicht geklappt** |
| Erst aufhorchen, dann sprechen, oben „DURCHSAGE“ | Eine **Durchsage** aus Home Assistant |

<table class="bilder"><tr>
<td><img src="bilder/orbit_luna_boop.png" width="150" alt="Boop"><br>„Boop“</td>
</tr></table>

Tippt man Luna auf die Nase, freut sie sich und wackelt mit den Schnurrhaaren.

Solange Luna spricht, stellt das **Drehen** die **Lautstärke**. Das Mikrofon schaltet man im Schnellfeld stumm.

## Einstellungen und Diagnose

<table class="bilder"><tr>
<td><img src="bilder/orbit_einstellungen.png" width="220" alt="Einstellungen"><br>Einstellungen</td>
</tr></table>

Menü → **Einstellungen**.

- **Helligkeit:** mit dem Schieber oder durch **Drehen**, 10 bis 100 %.
- **Cover:** Schalter, ob die Player-Seite das Album-Cover zeigt (auch in Home Assistant: „Orbit Cover zeigen“).
- **Diagnose:** Version der Software, ESPHome-Version mit Bauzeit, WLAN-Empfang, IP-Adresse und Laufzeit seit dem
  letzten Neustart. Die Werte frischen sich alle 5 Sekunden auf.
- Zurück: nach rechts wischen oder „‹“ (→ Menü), nach 60 s von selbst zur Uhr.

## Nachtmodus

Nachts wird das Display von selbst dunkler. Ab „Nacht ab“ (Standard 22:00) gilt die Nacht-Helligkeit, ab
„Nacht bis“ (Standard 06:30) wieder die Helligkeit von vorher. Stellt man nachts selbst eine Helligkeit ein, bleibt
sie bis zum nächsten Wechsel. Ein- und ausschalten sowie die Zeiten stellt man in Home Assistant ein.

## Einstellungen in Home Assistant

Der Orbit erscheint in Home Assistant als ESPHome-Gerät. Diese Einträge lassen sich dort ändern:

| Eintrag | Wozu |
|---|---|
| Orbit Lautstärke | Lautstärke (wie am Drehring) |
| Displayhelligkeit | Helligkeit (wie am Drehring und in den Einstellungen) |
| Orbit Mikrofon stumm | Sprachassistenz hört nicht zu |
| Orbit Cover zeigen | Album-Cover auf der Player-Seite an/aus |
| Titel, Interpret, Album | was gerade über Music Assistant läuft |
| Orbit Nachtmodus, Orbit Nacht ab, Orbit Nacht bis, Orbit Nacht-Helligkeit | Nachtmodus |
| Wecker 1 / Wecker 2 | Wecker ein oder aus |
| Wecker 1 Zeit / Wecker 2 Zeit | Weckzeit |
| Wecker 1 Tage / Wecker 2 Tage | Schnellauswahl: Jeden Tag, Mo–Fr, Wochenende, Eigene |
| Wecker 1 Mo … So | Einzelne Wochentage |
| Wecker Lautstärke | Lautstärke des Wecktons (10–100 %) |
| Wecker Schlummerdauer | Schlummerdauer in Minuten |
| Wecker klingelt | Zeigt, ob gerade ein Wecker klingelt oder schlummert |
| Wecker schlummern, Wecker aus | Tasten zum Schlummern und Ausschalten |

Läuft ein Timer ab, meldet der Orbit das Ereignis `esphome.orbit_timer` (mit `minuten` und `name`) an Home Assistant,
zum Beispiel für eine Benachrichtigung aufs Handy. Dafür muss beim Orbit „Aktionen ausführen erlauben“ eingeschaltet sein.

Der Sensor **„Timer“** zeigt alle laufenden Timer mit Endzeit („Nudeln bis 18:42 · Timer bis 18:50“). Per Sprache
gestellte Timer stehen zusätzlich in der Timer-Liste von Home Assistant; am Gerät gestellte nur im Sensor, denn
Home Assistant legt Sprach-Timer nur an, wenn auf dem Gerät gesprochen wurde.

Timer aus Home Assistant (Automation, Skript, Dashboard) stellen die Aktionen `esphome.orbit_timer_starten`
(`minuten`, `name`) und `esphome.orbit_timer_abbrechen` (`name`, leer = alle am Gerät gestellten).

## Kurzübersicht

| Ich will … | So geht's |
|---|---|
| eine Seite zurück | nach rechts wischen oder „‹“ antippen |
| die Sprachassistenz starten | gedrückt halten |
| das Menü öffnen | auf der Uhr drücken oder nach oben wischen |
| die Helligkeit ändern | auf der Uhr drehen |
| die Lautstärke ändern | bei Musik drehen, sonst Schnellfeld (nach links wischen) |
| das Mikrofon stumm schalten | Schnellfeld → linker Knopf |
| einen Timer stellen | Menü → Timer → „Neuer Timer“, drücken, drehen, drücken – oder per Sprache |
| einen Wecker stellen | Menü → Wecker, Zeile drücken, drehen |
| den Wecker ausschalten | „Aus“ antippen oder gedrückt halten |
| schlummern | „Schlummern“ antippen oder drücken |
| IP-Adresse oder Version sehen | Menü → Einstellungen |
