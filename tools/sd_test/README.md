# SD-Karten-Test (ohne ESPHome)

Kleine ESP-IDF-Firmware für das CrowPanel P4, um die microSD-Karte unabhängig von ESPHome zu prüfen.

1. **Teil 1 – nur SD-Karte:** Steckplatz 0, 1-Bit, GPIO43/44/39, 10 MHz. Zeigt Kartendaten, schreibt/liest
   `sd_test.txt`, listet das Hauptverzeichnis, misst die Lesegeschwindigkeit an `/video/test.mjpeg`.
2. **Teil 2 – mit WLAN:** startet den C6 (SDIO, Steckplatz 1, wie in unserer ESPHome-Konfiguration) und macht
   10 Runden SD-Test, während gleichzeitig ein WLAN-Scan läuft.

Am Ende steht `ALLES OK`, sonst sieht man, wo es hängt oder abstürzt.

## Flashen
- Firmware: Actions → „SD-Test-Firmware“ → Artefakt `sd_test_firmware` (`sd_test_merged.bin`)
- CrowPanel per USB an den PC, im Browser (Chrome/Edge) <https://espressif.github.io/esptool-js/> öffnen:
  Connect → Adresse **0x0** → `sd_test_merged.bin` → Program
- Danach „Console“ (115200 Baud) öffnen und Reset drücken – die Ausgabe erscheint dort
- Zurück zu ESPHome: Konsole wie gewohnt per USB mit ESPHome neu flashen (OTA geht dann nicht)
