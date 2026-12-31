# Orbit – Gehäuse (Entwurf, ungetestet)

3D-Modell und Änderungen: [Orbit Gehäuse](https://claude.ai/artifact/Etw47B4mVo4hETw7WGBAn3).
Konzept: [docs/orbit/konzept.md](../../../../docs/orbit/konzept.md).

250 × 110 × 110 mm, PETG.

Front, Seiten, Rückwand, Boden und Deckel sind flache Platten und lassen sich auch aus 4-mm-Holz lasern.
Alles mit Funktion sitzt in gedruckten Modulen dahinter.

| Datei | Anzahl | Hinweis |
|---|---|---|
| `orbit_front.stl` | 1 | Sichtseite nach unten (oder aus Holz); Display-Öffnung Ø 50 mm (nur die runde Rückseite des Displays geht durch, das Display sitzt davor); flache Gegennut für die Köpfe der Schmelzstifte (beim Lasern 1,8 mm tief gravieren) |
| `orbit_mittelmodul.stl` | 1 | Trennwände + Display-Aufnahme in einem Teil, Öffnung im Steg Ø 50 mm wie in der Front, mit fest angeformtem Display-Halter (Nabe + Kreuz aus vier diagonalen Armen, 6 mm dick, jeder Arm mit einer Rippe zum Steg; Display von vorne durch die Front stecken, von hinten 3 × M2,5 in die Abstandshalter; drucken mit dem Steg aufs Bett, Nabe und Arme mit Stützen), steht in den Leisten von Boden und Deckel; innen rechts eine offene Klammer für das Flachbandkabel zum Mikrofon-Ring (seitlich einhängen); je Trennwand ein Kabel-Ausschnitt für I²S und 5 V zu den Verstärkern |
| `orbit_lautsprecher_halter_2x.stl` | 2 | Schienen (stehen ganz auf der Platte, liegend drucken; Schlitz für den Lautsprecherrand 5,5 mm) + Bassrohr, unten je 2 × M3 × 10 Senkkopf von vorne (unter der Stoffabdeckung); oben frei zum Einschieben |
| `orbit_lautsprecher_riegel_2x.stl` | 2 | nach dem Einschieben oben hinter den Halter, je 2 × M3 × 12 Senkkopf von vorne durch Front und Halter; die Zunge greift mit einer Lippe über den Lautsprecherrand (wie die Schienen); mit der ebenen Seite der Lippe aufs Bett |
| `orbit_display_einsatz.stl` | 1 | Muster: Display-Dummy, auf die Dome des Mittelmoduls stecken |
| `orbit_display_halter.stl` | 1 | für das echte CrowPanel (3 × M2,5, 2 × M3 × 8); Lochkreis Ø 11,9 mm aus der Elecrow-STEP, Arm 9 mm breit (geht an den Steckern vorbei) |
| `orbit_stoffabdeckung_2x.stl` | 2 | Lautsprecherstoff darüber spannen, hinten umschlagen, über die 16 Schmelzstifte in der Nut stechen und die Köpfe mit der Lötspitze breitdrücken (kein Kleber); Ecken diagonal einschneiden |
| `orbit_rueckwand.stl` | 1 | |
| `orbit_seitenwand_2x.stl` | 2 | |
| `orbit_eckpfosten_4x.stl` | 4 | |
| `orbit_boden.stl` | 1 | Stützleiste hinter dem Display-Steg; Dome für USB-C und 2 × MAX98357A (je einer in der Lautsprecher-Kammer, hinter dem Lautsprecher); 4 Stehbolzen für das Mainboard (Einschmelzmuttern M3) |
| `orbit_deckel.stl` | 1 | Oberseite nach unten drucken; innen 3 Dome für den Mikrofon-Ring (M3 × 6 von unten durch das Board), Dichtringe um die 4 Mikrofonlöcher, Stützleiste hinter dem Display-Steg |
| `orbit_fuss_4x.stl` | 4 | konisch, oben Ø 18 mm (bündig mit der Ecke), unten Ø 22 mm; unter die Eckschrauben des Bodens; unten Mulde Ø 18,3 mm für ein Klebe-Pad Ø 18 mm; schmale Oberseite aufs Bett |

Schrauben: 4 × M3 × 12 Senkkopf (Blechschraube) für den Deckel, 4 × M3 × 16 Zylinderkopf für Boden + Füße, 4 × M3 × 10 Senkkopf für die Lautsprecher-Halter (unten), 4 × M3 × 12 Senkkopf für die Riegel (oben), 3 × M3 × 6 für den Mikrofon-Ring, 4 × M3 × 6 für das Mainboard (reSpeaker Flex) in 4 Einschmelzmuttern M3.

Reihenfolge je Lautsprecher: Halter unten an die Front schrauben → Lautsprecher von oben einschieben → Riegel oben hinter den Halter legen und von vorne festschrauben.

Offen (vor dem Druck am echten Board nachmessen): Lochabstand des Mainboards (geschätzt 65 × 46 mm), Löcher von USB-C-Platine und MAX98357A, Lochbild des Mikrofon-Rings (aus dem Produktfoto: 3 × M3 auf Ø 62,2 mm bei 60°/180°/300°, FPC-Stecker zeigt nach rechts).
