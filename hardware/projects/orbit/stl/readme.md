# Orbit – Gehäuse (Entwurf, ungetestet)

3D-Modell und Änderungen: [Orbit Gehäuse](https://claude.ai/artifact/Etw47B4mVo4hETw7WGBAn3).
Konzept: [docs/orbit/konzept.md](../../../../docs/orbit/konzept.md).

250 × 110 × 110 mm, PETG.

Front, Seiten, Rückwand, Boden und Deckel sind flache Platten und lassen sich auch aus 4-mm-Holz lasern.
Alles mit Funktion sitzt in gedruckten Modulen dahinter.

| Datei | Anzahl | Hinweis |
|---|---|---|
| `orbit_front.stl` | 1 | Sichtseite nach unten (oder aus Holz); Display-Öffnung Ø 50 mm (nur die runde Rückseite des Displays geht durch, das Display sitzt davor); umlaufende Nut (3,6 mm breit, 1,8 mm tief) für die Stifte der Stoffabdeckungen (beim Lasern gravieren); je Abdeckung 6 Löcher Ø 3,2 mm für deren Stifte |
| `orbit_mittelmodul.stl` | 1 | Trennwände + Display-Aufnahme in einem Teil, Öffnung im Steg Ø 50 mm wie in der Front, mit fest angeformtem Display-Halter für das CrowPanel mit **J10 und USB-5V unten, RESET/BOOT oben** (Platte an den 3 Abstandshaltern, 3 × M2,5 von hinten; vier Arme zwischen Steckern und Tastern hindurch, auf einer Seite ein durchgehender Block bis in die Trennwand; Display von vorne durch die Front stecken; drucken mit dem Steg aufs Bett, Platte und Arme mit Stützen), steht in den Leisten von Boden und Deckel; innen rechts eine offene Klammer für das Flachbandkabel zum Mikrofon-Ring (seitlich einhängen); je Trennwand ein Kabel-Ausschnitt für I²S und 5 V zu den Verstärkern. Lage von Steckern und Tastern aus einem Foto des Boards geschätzt; Platte, Arme und Löcher sind um 2,5° im Uhrzeigersinn gedreht (von vorne gesehen), weil das Display sonst schief steht |
| `orbit_lautsprecher_halter_2x.stl` | 2 | Schienen (stehen ganz auf der Platte, liegend drucken; Schlitz für den Lautsprecherrand 5,5 mm) + Bassrohr, unten je 2 × M3 × 10 Senkkopf von vorne (unter der Stoffabdeckung); oben frei zum Einschieben; vorne 6 flache Mulden (Ø 5,5 mm, 1,5 mm tief) für die breitgedrückten Stiftköpfe der Stoffabdeckung |
| `orbit_lautsprecher_riegel_2x.stl` | 2 | nach dem Einschieben oben hinter den Halter, je 2 × M3 × 12 Senkkopf von vorne durch Front und Halter; die Zunge (16 mm breit) liegt ohne Luft auf dem Lautsprecherrand und ist unten rund wie der Rand, ihre Lippe greift 3,5 mm über den Rand; mit der ebenen Seite der Lippe aufs Bett |
| `orbit_stoffabdeckung_2x.stl` | 2 | Lautsprecherstoff darüber spannen, hinten umschlagen, auf die 14 Stifte (Ø 2,9 mm) in der Nut stechen und beim Anschrauben zwischen Rahmen und Front einklemmen (kein Kleber, kein Breitdrücken); zuerst eine lange Seite, dann gegenüber unter Zug, dann die kurzen Seiten; Ecken diagonal einschneiden; 6 Stifte (4 Ecken + Mitte der langen Seiten) gehen durch die Front und stehen hinten 1,5 mm über – vor dem Einsetzen des Lautsprecher-Halters dort ebenfalls breitdrücken; liegt in der Datei schon flach, Sichtseite nach unten |
| `orbit_rueckwand.stl` | 1 | |
| `orbit_seitenwand_2x.stl` | 2 | |
| `orbit_eckpfosten_4x.stl` | 4 | |
| `orbit_boden.stl` | 1 | Stützleiste hinter dem Display-Steg; Dome für USB-C und 2 × MAX98357A (je einer in der Lautsprecher-Kammer, hinter dem Lautsprecher); 4 Stehbolzen für das Mainboard (Einschmelzmuttern M3) |
| `orbit_deckel.stl` | 1 | Oberseite nach unten drucken; innen 3 Dome für den Mikrofon-Ring (M3 × 6 von unten durch das Board), Dichtringe um die 4 Mikrofonlöcher, Stützleiste hinter dem Display-Steg |
| `orbit_fuss_4x.stl` | 4 | konisch, oben Ø 18 mm (bündig mit der Ecke), unten Ø 22 mm; unter die Eckschrauben des Bodens; unten Mulde Ø 18,3 mm für ein Klebe-Pad Ø 18 mm; schmale Oberseite aufs Bett |

Schrauben: 4 × M3 × 12 Senkkopf (Blechschraube) für den Deckel, 4 × M3 × 16 Zylinderkopf für Boden + Füße, 4 × M3 × 10 Senkkopf für die Lautsprecher-Halter (unten), 4 × M3 × 12 Senkkopf für die Riegel (oben), 3 × M3 × 6 für den Mikrofon-Ring, 4 × M3 × 6 für das Mainboard (reSpeaker Flex) in 4 Einschmelzmuttern M3.

Reihenfolge je Lautsprecher: Halter unten an die Front schrauben → Lautsprecher von oben einschieben → Riegel oben hinter den Halter legen und von vorne festschrauben.

Offen (vor dem Druck am echten Board nachmessen): Lochabstand des Mainboards (geschätzt 65 × 46 mm), Löcher von USB-C-Platine und MAX98357A, Lochbild des Mikrofon-Rings (aus dem Produktfoto: 3 × M3 auf Ø 62,2 mm bei 60°/180°/300°, FPC-Stecker zeigt nach rechts).
