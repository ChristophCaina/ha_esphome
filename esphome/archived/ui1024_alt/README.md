# Archiv: alte 1024×600-Konsole (bis 30.11.2026)

Erster Versuch der Enterprise-Konsole auf 1024 × 600 (CrowPanel 9" und Waveshare P4 7").
Die Oberfläche wurde aus der 480er-UI hochgerechnet (`tools/enterprise/archived/make_ui_1024.py`),
die Hintergründe waren Bilder bzw. Kacheln (`enterprise/img/tiles1024/`).

Auf dem CrowPanel lief das nicht stabil (Watchdog beim Zeichnen, Lautsprecher startete nicht).
Deshalb Neuaufbau in kleinen Schritten: `esphome/enterprise_control_panel.yaml`
mit der von LVGL gezeichneten Oberfläche `esphome/projects/enterprise/ui_1024x600.yaml`.

Inhalt (Pfade wie früher unter `esphome/`):
- `enterprise_control_panel.yaml` – alte komplette Konsole (CrowPanel 9")
- `enterprise_p4.yaml` – Konsole für Waveshare P4 7" (nutzte dieselbe Oberfläche)
- `crowpanel_audiotest.yaml` + `test/audio/` – Audio-Test (Lautsprecher, Stereo, Mikrofon)
- `enterprise/ui_1024x600.yaml`, `enterprise/ui/lcars_dbl1024_*.yaml` – alte Oberfläche
- `enterprise/img/1024x600_bg_*.png`, `enterprise/img/tiles1024/` – Hintergründe
- `enterprise/img/1024x600_LCARS_standby.png` – Standby als ganzes Bild (die neue Standby-Seite wird gezeichnet; das Wappen `projects/enterprise/img/standby_wappen.png` ist daraus ausgeschnitten)

Nicht mehr baubar ohne Zurückkopieren an die alten Pfade.
