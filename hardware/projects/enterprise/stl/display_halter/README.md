# Display-Halter CrowPanel 9" (Enterprise-Fuß)

Halter für das CrowPanel Advanced 9" (ESP32-P4) in der Holzfront des Enterprise-Fußes.
Das Display wird **von hinten** eingesetzt: Glas und Panel stecken durch den Ausschnitt im Holz,
die Platine liegt an der Holzrückseite an.

| Datei | Teil | Status |
|---|---|---|
| `1_traeger.stl` | Träger hinten: hält die Platine, 4 Stifte in den Platinenlöchern, 8 Holzschrauben | ✅ gedruckt, passt |
| `2_blende_mehrfarbig.3mf` | Blende vorne: Teile „Hülle“ (getönt: Front 1,2 mm + 1,6 mm Wand an allen sichtbaren Kanten) + „Kern“ (schwarz, innen); Nuten für Flachstahl (Magnete im Holz), 2 Passstifte, Löcher für die Steckpins der Leiste | ⏳ Testdruck einfarbig ok |
| `2_blende.stl` | dieselbe Blende einfarbig | ⏳ |
| `3_leiste_mehrfarbig.3mf` | Schriftleiste „1701 D“ links: Teile Hülle (getönt, wie bei der Blende), Rahmen (schwarzer Kern), Schrift, Kappe oben, Kappe unten | ✅ gedruckt 19.12., Dead-Front funktioniert |
| `3_leiste_einfach.3mf` | Schriftleiste ohne getönte Frontschicht | ⏳ Testdruck ok |
| `5_testkachel.3mf` | 4 Felder mit 0,4 / 0,6 / 0,8 / 1,2 mm getönter Front (Punkte hinten = Feld 1–4) | ⏳ |
| `5_testkachel_rauchglas.3mf` | dieselben 4 Felder, nur Rauchglas (Front und Fenster) + Schwarz (Rahmen) | ✅ erledigt, Ergebnis siehe „Bewährte Einstellung“ |
| `holz_schablone.svg` | Bohr-/Ausschnitt-Schablone fürs Holz, Ansicht von vorne, 1:1 (Papier, A3) | ⏳ |
| `4_lehre_links.stl`, `4_lehre_rechts.stl` | Anriss- und Bohrlehre, 2 Hälften mit Schwalbenschwanz | ⏳ noch nicht getestet |

Alle Dateien in diesem Ordner werden gedruckt. `einzelteile/` enthält nur die Bausteine, aus denen die 3MF-Dateien zusammengesetzt werden.

## Lehre benutzen

- Hälften zusammenstecken, Mittellinien aufs Holz zeichnen, Lehre über die Kerben ausrichten und festklemmen.
- **Vorderseite** (Schrift „VORNE oben“ lesbar): Ausschnitt an der Innenkante anreißen, Passstifte Ø 3,2 und
  Magnete Ø 6 bohren, Lichtschlitz der Schriftleiste anreißen.
- **Rückseite**: Lehre um die senkrechte Achse umdrehen (oben bleibt oben), an denselben Linien ausrichten.
  Löcher für die Trägerschrauben mit 2 mm vorbohren, die kleinen Fenster am Ausschnitt als Taschen anreißen.
- Ausschnitt mit Stichsäge und Führungsschiene sägen.


## Drucken

- Material: PETG.
- Träger: liegt so, wie er exportiert ist.
- Blende und Schriftleiste: Vorderseite auf dem Bett (glatte Sichtfläche).
- Mehrfarbig (Dead-Front): Filament 1 = getönt transluzent (Hülle: Front und alle sichtbaren Kanten, von außen kein Schwarz), 2 = schwarz (Kern innen),
  3 = Schrift-Kern naturfarben oder transparent, 4/5 = Kappen. Kein Weiß hinter der Schrift: das schimmerte ausgeschaltet durch (Testkachel 18.12.); gestreut wird am LED-Streifen. Ausgeschaltet wirkt alles dunkel,
  die LED dahinter lässt nur Schrift und Kappen leuchten. Stärke der Front: `FRONT_SCHICHT`, Wandstärke der Hülle: `WAND`.
- Der Flachstahl (10 × 1 mm) liegt **eingeschlossen** im Teil: im Slicer eine **Pause vor der Schicht bei 3,8 mm**
  einfügen (Schichthöhe 0,2 mm), Stahl in die offenen Taschen legen, weiterdrucken. Darüber kommen 2 Schichten.

## Bewährte Einstellung (Druck 19.12.)

- Front 1,2 mm Rauchglas-PETG (`FRONT_SCHICHT = 1.2`), Hülle aus Rauchglas mit 1,6 mm Wand (`WAND = 1.6`), Kern schwarz
- Kein weißer Streuer hinter der Schrift
- Ergebnis: ausgeschaltet einheitlich dunkel, kein Farbunterschied zwischen Rahmen und Kern; eingeschaltet leuchten Schrift und Kappen klar
- Leichtes Durchscheinen an den Rändern kommt vom Rauchglas-Rahmen, wenn der LED-Streifen dahinter länger ist als das Bauteil – liegt am Testaufbau, keine Änderung nötig

## Maße

Alle Maße des Displays stammen aus der STEP-Datei von Elecrow (`tools/enterprise/display_halter/crow9_bauteile.json` = Quader der Bauteile).
Achtung: In der STEP-Datei zeigt das Glas nach −z, von vorne gesehen ist +x also **links**.
Das Skript konstruiert in der Vorderansicht und spiegelt beim Export zurück.

- Einbaulage: Display 180° gedreht gegenüber der STEP-Datei, der breite schwarze Glasrand liegt unten
- Blende: links Schriftleiste, unten 30 mm (Platz für den Präsenzsensor dahinter), oben und rechts 15 mm
- Holzausschnitt: 211,5 × 127,3 mm (Glas + 0,4 mm Luft je Seite)
- Platine sitzt 7,6 mm hinter der Glasvorderseite; Holz angenommen 8 mm (`HOLZ` im Skript)
- Bauteile, die in echt größer sind als im STEP-Modell (UART3-Stecker, SD-Slot), stehen in `KOLLISION_EXTRA`

## Neu erzeugen

Die Skripte liegen in [`tools/enterprise/display_halter/`](../../../../../tools/enterprise/display_halter/),
zusammen mit den Bauteil-Maßen aus der STEP-Datei und der Schrift. Aufruf aus dem Repo-Stamm:

```bash
pip install manifold3d trimesh shapely matplotlib numpy
python3 tools/enterprise/display_halter/display_halter.py   # STL + Schablone in diesen Ordner
python3 tools/enterprise/display_halter/leiste_3mf.py       # 3MF-Dateien
```

Schrift: Antonio Bold (SIL Open Font License).
