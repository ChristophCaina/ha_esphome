# Orbit – Bedienungsanleitung

<p class="titel"><img src="bilder/orbit_start.png" width="300" alt="Orbit, Startseite mit Uhrzeit"></p>

Der Orbit ist ein Musik-Player mit Wecker und Sprachassistentin. Bedient wird er über das runde Display mit Touch
und über den Drehring um das Display.

> Stand: Januar 2027. Musik, Weckton und Sprachassistenz brauchen das Audio-Board, das noch folgt. Bis dahin
> zeigen die Seiten schon, was kommt, Ton gibt es aber noch nicht.

<!-- nur-github -->
**Inhalt:** [Bedienelemente](#bedienelemente) · [Uhr](#die-uhr) · [Menü](#das-menü) ·
[Schnellfeld](#schnellfeld) · [Timer](#timer) · [Wecker](#wecker) · [Luna](#luna-die-sprachassistentin) ·
[Einstellungen](#einstellungen-und-diagnose) · [Nachtmodus](#nachtmodus) · [Home Assistant](#einstellungen-in-home-assistant) ·
[Kurzübersicht](#kurzübersicht)
<!-- /nur-github -->

## Bedienelemente

| Bedienung | So geht's |
|---|---|
| **Drehen** | Drehring nach rechts oder links drehen. Stellt den Wert der Seite, die gerade zu sehen ist |
| **Drücken** | Den Drehknopf mit dem Display kurz eindrücken, bis es klickt |
| **Halten** | 1 Sekunde gedrückt halten. Führt fast überall direkt zurück zur Uhr |
| **Tippen** | Mit dem Finger auf einen Knopf oder Eintrag tippen |
| **Wischen** | Mit dem Finger über das Display streichen: nach links, rechts, oben oder unten |

Die Seiten kehren von selbst zur Uhr zurück, wenn eine Weile niemand etwas tut.

## Die Uhr

<table class="bilder"><tr>
<td><img src="bilder/orbit_start.png" width="220" alt="Uhr"><br>Uhr mit Datum und nächstem Wecker</td>
</tr></table>

Die Uhr ist die Startseite. Sie zeigt Uhrzeit und Datum, darunter den nächsten Wecker in den kommenden 24 Stunden
(„WECKER 06:45“). Läuft ein Timer, steht die Restzeit klein oben. Der Bogen am Rand zeigt die Lautstärke.

| Auf der Uhr | Was passiert |
|---|---|
| Drehen | **Helligkeit** des Displays. Läuft Musik oder spricht Luna, stellt das Drehen die **Lautstärke** |
| Drücken | Öffnet das **Menü** |
| Nach oben oder unten wischen | Öffnet das **Menü** |
| Nach rechts wischen | Öffnet das **Schnellfeld** |
| Nach links wischen | Öffnet **Einstellungen und Diagnose** |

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
| Nach links wischen, 1 s halten | Zurück zur Uhr (von selbst nach 30 s) |

| Eintrag | Öffnet |
|---|---|
| **Medien** | Musik und Radio (folgt) |
| **Wecker** | Wecker einstellen |
| **Timer** | Eieruhr |
| **Einstellungen** | Helligkeit und Diagnose |

## Schnellfeld

<table class="bilder"><tr>
<td><img src="bilder/orbit_schnellfeld.png" width="220" alt="Schnellfeld"><br>Schnellfeld mit Helligkeit</td>
</tr></table>

Das Schnellfeld öffnet sich mit **Wischen nach rechts** auf der Uhr. Es stellt Helligkeit oder Lautstärke ein,
ohne lange zu suchen.

- **Drehen** oder am Bogen **ziehen**: Wert ändern
- **Drücken** oder den rechten Knopf antippen: zwischen Helligkeit und Lautstärke wechseln
- **Linker Knopf:** Mikrofon stumm schalten (durchgestrichenes Mikrofon = stumm)
- Zurück: nach links wischen, 1 s halten oder 10 s warten

## Timer

<table class="bilder"><tr>
<td><img src="bilder/orbit_timer.png" width="220" alt="Timer"><br>Timer läuft</td>
</tr></table>

Menü → **Timer**. Eine Eieruhr von 1 bis 120 Minuten.

1. **Drehen** stellt die Minuten.
2. **Drücken** oder auf die Zeit **tippen** startet den Timer. Der Bogen zeigt die Restzeit.
3. Nochmal drücken hält ihn an.
4. Ist die Zeit um, kommt die Seite nach vorne: „Zeit ist um“. Drücken oder Tippen bestätigt.

Verlassen, ohne zu starten oder während er läuft: **„Zurück“** antippen (→ Menü), nach rechts wischen (→ Menü),
nach links wischen oder 1 s halten (→ Uhr). Ein laufender Timer läuft dabei weiter, die Restzeit steht auf der Uhr.

## Wecker

Der Orbit hat zwei Wecker, jeder mit eigener Zeit und eigenen Wochentagen.

### Wecker-Liste

<table class="bilder"><tr>
<td><img src="bilder/orbit_wecker.png" width="220" alt="Wecker-Liste"><br>Menü → Wecker</td>
</tr></table>

- Jede Zeile zeigt Weckzeit, Wochentage und einen **Schalter** (Ein/Aus). Ein ausgeschalteter Wecker ist grau.
- **Drehen** wählt die Zeile (goldener Rahmen), **Drücken** oder **Tippen** öffnet sie.
- Den Schalter direkt antippen schaltet den Wecker ein oder aus.
- **„Schlummern … min“**: Drücken oder Tippen wechselt die Schlummerdauer: 5, 9, 10, 15 oder 20 Minuten.

### Wecker bearbeiten

<table class="bilder"><tr>
<td><img src="bilder/orbit_wecker_bearbeiten.png" width="220" alt="Wecker bearbeiten"><br>Minute gewählt (gold)</td>
</tr></table>

- Die goldene Zahl ist gewählt. **Drehen** stellt sie: Stunde in 1er-, Minute in 5er-Schritten.
- **Drücken** oder auf die andere Zahl **tippen** wechselt zwischen Stunde und Minute.
- **Wochentage** unten antippen: gold = an diesem Tag wecken.
- **Schalter oben:** Wecker ein oder aus.
- Jede Änderung gilt sofort. Wer eine Zeit stellt, schaltet den Wecker damit auch ein.
- Zurück: **„Zurück“** oder nach rechts wischen (→ Liste), 1 s halten (→ Uhr).

### Wenn der Wecker klingelt

<table class="bilder"><tr>
<td><img src="bilder/orbit_wecker_klingelt.png" width="220" alt="Wecker klingelt"><br>Wecker klingelt</td>
</tr></table>

| Aktion | So geht's |
|---|---|
| **Schlummern** | „Schlummern“ antippen oder **drücken**. Es klingelt nach der Schlummerdauer wieder, die Seite zeigt „Schlummern bis 06:54“ |
| **Aus** | „Aus“ antippen oder **1 s halten**. Danach erscheint wieder die Uhr |

Der Ton wird langsam lauter, bis zur eingestellten Wecker-Lautstärke. Ohne Reaktion hört er nach einer Stunde
von selbst auf.

## Luna, die Sprachassistentin

Luna erscheint nur, solange die Sprachassistenz arbeitet, und geht danach von selbst zurück zur Uhr.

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

Auf der Uhr **nach links wischen** oder Menü → **Einstellungen**.

- **Helligkeit:** mit dem Schieber oder durch **Drehen**, 10 bis 100 %.
- **Diagnose:** Version der Software, ESPHome-Version mit Bauzeit, WLAN-Empfang, IP-Adresse und Laufzeit seit dem
  letzten Neustart. Die Werte frischen sich alle 5 Sekunden auf.
- Zurück: nach rechts wischen oder 60 s warten.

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
| Orbit Nachtmodus, Orbit Nacht ab, Orbit Nacht bis, Orbit Nacht-Helligkeit | Nachtmodus |
| Wecker 1 / Wecker 2 | Wecker ein oder aus |
| Wecker 1 Zeit / Wecker 2 Zeit | Weckzeit |
| Wecker 1 Tage / Wecker 2 Tage | Schnellauswahl: Jeden Tag, Mo–Fr, Wochenende, Eigene |
| Wecker 1 Mo … So | Einzelne Wochentage |
| Wecker Lautstärke | Lautstärke des Wecktons (10–100 %) |
| Wecker Schlummerdauer | Schlummerdauer in Minuten |
| Wecker klingelt | Zeigt, ob gerade ein Wecker klingelt oder schlummert |
| Wecker schlummern, Wecker aus | Tasten zum Schlummern und Ausschalten |

Läuft ein Timer ab, meldet der Orbit das Ereignis `esphome.orbit_timer` an Home Assistant, zum Beispiel für eine
Benachrichtigung aufs Handy. Dafür muss beim Orbit „Aktionen ausführen erlauben“ eingeschaltet sein.

## Kurzübersicht

| Ich will … | So geht's |
|---|---|
| zurück zur Uhr | 1 s halten |
| das Menü öffnen | auf der Uhr drücken oder nach oben wischen |
| die Helligkeit ändern | auf der Uhr drehen |
| die Lautstärke ändern | bei Musik drehen, sonst Schnellfeld (nach rechts wischen) |
| das Mikrofon stumm schalten | Schnellfeld → linker Knopf |
| einen Timer stellen | Menü → Timer, drehen, drücken |
| einen Wecker stellen | Menü → Wecker, Zeile drücken, drehen |
| den Wecker ausschalten | „Aus“ antippen oder 1 s halten |
| schlummern | „Schlummern“ antippen oder drücken |
| IP-Adresse oder Version sehen | auf der Uhr nach links wischen |
