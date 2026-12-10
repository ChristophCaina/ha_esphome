# tools/teelicht

| Datei | Zweck | Aufruf |
|---|---|---|
| `teelicht-bootloader.cmd` | Doppelklick: schickt das angeschlossene Teelicht in den Bootloader (UF2-Laufwerk erscheint) | Doppelklick, oder `teelicht-bootloader.cmd -Neustart` |
| `teelicht-bootloader.ps1` | Das eigentliche Skript: öffnet den COM-Port kurz mit 1200 Baud (Bootloader) bzw. 2001 Baud (Neustart) | `.\teelicht-bootloader.ps1 [-Port COM12] [-Neustart]` |

Voraussetzung: Firmware mit `nrf52: dfu: true` (in `esphome/boards/xiao_nrf52840.yaml`)
und der normale Logger (USB-CDC). Das erste Flashen mit dieser Option geht noch per Doppel-Reset.

Ablauf für ein Update:
1. Teelicht per USB-C anschließen
2. `teelicht-bootloader.cmd` doppelklicken
3. `zephyr.uf2` auf das erscheinende Laufwerk ziehen

Alle Teelichter haben dieselbe USB-Kennung (`VID_2FE3&PID_0100`). Ist mehr als eins angesteckt,
listet das Skript sie auf und fragt, welches gemeint ist; mit `-Port COMxx` geht es direkt.

Nur unter Windows; das Skript läuft lokal und nicht auf dem Build-Server.
