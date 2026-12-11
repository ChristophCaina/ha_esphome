# Wandtablet (Lenovo Tab M11, Flur)

Vorlagen fürs Wandtablet – werden **nicht automatisch** geladen.

| Datei | Wofür |
|---|---|
| `lcars_theme_automation.yaml` | Tablet-weit LCARS-Theme, solange das Enterprise-Modell an ist, sonst Alltags-Theme |

## Grundaufbau

- **Eigener HA-Benutzer** fürs Tablet (kein Admin). Dashboards/Karten über Sichtbarkeit
  (Benutzer, Bildschirmgröße) auf das Tablet zuschneiden.
- **Fully Kiosk** als Browser, immer **dieselbe Start-URL** verwenden.
- **Akku schonen:** Ladebegrenzung des Tablets nutzen oder über eine schaltbare Steckdose
  zwischen ca. 20 % und 80 % laden (Akkustand kommt über die Fully-Kiosk-Integration).

## LCARS nur auf dem Tablet – mit browser_mod

`frontend.set_theme` würde das Standard-Theme für **alle** Geräte auf „Vom Backend gewählt“ umstellen.
browser_mod setzt das Theme dagegen nur für einen Browser – dort aber für die ganze Oberfläche
(Seitenleiste, Kopfzeile, alle Dashboards).

1. browser_mod über HACS installieren, HA neu starten.
2. Auf dem Tablet die Start-URL in Fully Kiosk um eine feste Browser-ID ergänzen, z. B.
   `http://<ha>:8123/?BrowserID=wandtablet` – sonst kann bei anderer Adresse ein zweites Gerät entstehen.
3. Im browser_mod-Panel auf dem Tablet „Register“ aktivieren → das Tablet erscheint als Gerät.
4. LCARS-Theme installieren (z. B. ha-lcars über HACS) und den Theme-Namen notieren.
5. `lcars_theme_automation.yaml` einfügen, `ANPASSEN`-Stellen ausfüllen
   (Tablet-Gerät, Theme-Namen, Entität für „Modell aus“).

Normale Karten sehen im LCARS-Theme ordentlich aus, aber nicht ganz wie in der Serie –
dafür bräuchte es die speziellen LCARS-Kartenklassen.
