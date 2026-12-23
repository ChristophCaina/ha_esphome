# Enterprise-Konsole – bekannte Einschränkungen

Dinge, die so funktionieren wie beschrieben, aber eine bekannte Schwäche haben. Mit Ursache und möglicher Lösung,
falls es später stört.

## Line-Out (PCM5102A) im Akkubetrieb

Stand: 20.12.2026 – bewusst so gelassen.

**Verhalten**
- Beim Abstecken von USB (Wechsel auf Akku) setzt die Musik am Line-Out kurz aus.
- Danach knackt es im Akkubetrieb leicht bei der Wiedergabe.
- Mit USB läuft der Line-Out sauber; die eingebauten Lautsprecher sind nicht betroffen.

**Ursache (vermutet)**
- Der DAC hängt an J7 Pin 2 (5 V). Im Akkubetrieb erzeugt das Board die 5 V aus dem Akku; die Spannung sackt
  beim Umschalten kurz ein und bleibt danach niedriger.
- Auf dem DAC-Modul sitzen AMS1117-Spannungsregler (5 V → 3,3 V). Die brauchen gut 1 V Reserve; liegen die
  5 V bei etwa 4,3 V, kommen Lastspitzen (z. B. WLAN) als Knacken im Ton an.
- Noch nicht gemessen. Prüfen: Spannung an J7 Pin 2 gegen GND im Akkubetrieb bei laufender Musik – unter
  etwa 4,5 V bestätigt das die Ursache.

**Mögliche Lösung (nicht umgesetzt)**
- DAC aus den 3,3 V des Panels versorgen (J7 Pin 1/3/5) – **hinter** den Reglern, also an den 3,3-V-Ausgang
  des AMS1117 auf dem Modul, VCC dann frei lassen. Nicht einfach VCC an 3,3 V legen (dann bekommt der Chip zu
  wenig Spannung). Kleiner Lötumbau am Modul.
- Alternativ eine kräftigere Zelle (z. B. 18650) statt der 700-mAh-Zelle.

Siehe auch: `esphome/projects/enterprise/audio_line_out.yaml` (Verkabelung).

## Musik-Pause ohne Präsenz: Konsole als Hauptgerät einer Gruppe

Stand: 23.12.2026 – Grenze von Music Assistant.

**Verhalten**
- Ist die Konsole das Hauptgerät einer Gruppe (die Gruppe wurde von ihr aus gestartet) und verlässt sie die
  Wiedergabe, weil niemand die Rückfrage bestätigt, endet die Wiedergabe für die ganze Gruppe.
- Ist ein anderer Player das Hauptgerät, verlässt nur die Konsole die Gruppe, die anderen spielen weiter.

**Ursache**
- Music Assistant hängt die Gruppe am Hauptgerät auf. Verlässt das Hauptgerät die Gruppe, gibt es keinen Player
  mehr, der sie weiterführt. Die Firmware kann das nicht ändern.

**Umgehen**
- Die Gruppe von dem Player aus starten, der sicher weiterlaufen soll (oder von einem Player ohne Präsenz-Pause).
- Gilt genauso für den TWOTW-Player.
