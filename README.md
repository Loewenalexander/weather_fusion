# Weather Fusion

Wetter-Integration für Home Assistant (HACS), die **die eigene Wetterstation mit mehreren Vorhersage-Anbietern verrechnet**, damit die Vorhersage zu dem passt, was bei dir vor der Tür wirklich gemessen wird. Dazu eine eigene Lovelace-Karte im Stil der [weather-chart-card-ha](https://github.com/w4mhi/weather-chart-card-ha) (nur die Idee, kein Code und keine Grafiken übernommen).

> **Status: 0.1.0, ungetestet in einer echten Home-Assistant-Installation.**
> Getestet wurde nur mit der Test-Umgebung von HA 2026.2.3 (49 automatische Tests) und die Karte in einem Headless-Browser. Die Anbieter-APIs wurden nicht live abgefragt. Siehe „Bekannte Grenzen“.

## Was sie macht

- **2–3 Anbieter parallel**: Open-Meteo (Modelle ICON, ECMWF, „best match“), Bright Sky (DWD MOSMIX), MET Norway und beliebige vorhandene `weather.*`-Entitäten.
- **Bester Anbieter wird automatisch gewichtet**: je Messgröße nach dem Fehler gegenüber deiner Station (Modus `auto`, `equal` oder `best`).
- **Abweichung Station ↔ Vorhersage** (Temperatur, Feuchte, Luftdruck, Wind, Regen, Einstrahlung) wird in die Vorhersage eingerechnet. Kurzfristig voll, mit der Zeit klingt sie ab, ein langsam lernender Dauer-Versatz bleibt.
- **Plausibilitätsprüfung** für Station und Anbieter: Wertebereich, veraltete Messwerte, Sprünge, Ausreißer gegen die anderen Anbieter, Böen ≥ Wind, Luftdruck absolut/auf Meereshöhe.
- **Ausfallsicher**: Station weg → nur Anbieter. Anbieter weg → Station + zuletzt gespeicherte Vorhersage. Alles weg → `unavailable`. Zustand überlebt einen Neustart ohne Internet. Fehlerhafte Anbieter werden mit steigender Pause erneut versucht.
- **Einrichtung per Oberfläche**: Standort, Anbieter, automatisch erkannte Stationssensoren (Zigbee, WLAN, Matter … alles, was als normale Sensor-Entität in HA vorhanden ist), Zuordnung mit Vorschlägen.
- **Alles später änderbar**: Zahnrad der Integration → *Konfigurieren* (Anbieter, Station, Feinabstimmung, Plausibilität).
- **Schnittstelle für Weiterverarbeitung** (z. B. PV-Prognose): Sensoren und ein Dienst, siehe unten.

## Installation

### Über den Marketplace (HACS)

1. Repository `Loewenalexander/weather_fusion` auf GitHub anlegen und den **Inhalt dieses Ordners** ganz oben im Repository hochladen (*Add file → Upload files*), nicht in einen Unterordner. Auch den versteckten Ordner `.github` mitnehmen.
2. Das Release entsteht automatisch (`.github/workflows/release.yml`), sobald du hochlädst und die Versionsnummer in `custom_components/weather_fusion/manifest.json` neu ist. Unter *Actions* siehst du den Ablauf.
3. In Home Assistant: Marketplace → ⋮ → *Benutzerdefinierte Repositories* → URL einfügen → Typ **Integration**.
4. *Weather Fusion* herunterladen, Home Assistant neu starten.

### Manuell

Ordner `custom_components/weather_fusion` nach `/config/custom_components/` kopieren, neu starten.

### Einrichten

*Einstellungen → Geräte & Dienste → Integration hinzufügen → Weather Fusion.*

1. Name, Standort, Höhe über NN, Anbieter. Für **MET Norway** ist eine Kontakt-Adresse Pflicht (Nutzungsbedingungen verlangen sie im User-Agent).
2. Stationsgeräte werden gefunden und vorgeschlagen. Zuordnung prüfen.
3. Fertig. Die Karte ist automatisch registriert.

Standard-Anbieter: ICON + ECMWF + (Bright Sky bei Land „DE“, sonst Open-Meteo best match).

### Einstellungen später ändern

*Einstellungen → Geräte & Dienste → Weather Fusion → Zahnrad.* Alles ist grafisch änderbar:

| Menüpunkt | Was du ändern kannst |
|---|---|
| Standort & Höhe | Ort und Höhe der Station |
| Anbieter & Gewichtung | Anbieter, zusätzliche Wetter-Entitäten, Abruf-Intervall, Gewichtung |
| Wetterstation (Sensoren) | welcher Sensor welchen Wert liefert, Bezug des Luftdrucks |
| Vorhersage & Rechentakt | Länge der stündlichen Vorhersage (12–168 h), Neuberechnung alle 1–60 Minuten |
| Korrektur-Feinabstimmung | Abklingzeiten, Regen-Korrektur |
| Plausibilitätsgrenzen | ab welcher Abweichung ein Stationswert verworfen wird |
| Zurücksetzen | gelernte Abweichungen löschen oder Feinabstimmung auf Standard |

### Robust bei neuen Home-Assistant-Versionen

Die Dashboard-Karte wird beim Start abgesichert eingebunden. Ändert eine neue HA-Version dort etwas, fehlt höchstens die Karte, Wetter-Entität und Sensoren laufen weiter. Ein Hinweis steht dann im Protokoll.

## Karte

Karte hinzufügen → **Weather Fusion Card** (Editor mit allen Optionen), oder YAML:

```yaml
type: custom:weather-fusion-card
entity: weather.wetterstation_bebra
layout: chart          # chart | compact | tiles | minimal
```

| Option | Werte (Standard) |
|---|---|
| `layout` | `chart` (Verlauf), `compact`, `tiles`, `minimal` (`chart`) |
| `forecast_type` | `hourly` / `daily` (`hourly`) |
| `forecast_count` | 3–24 (8) |
| `hourly_step` | Stunden pro Spalte, 1–12 (3) |
| `background` | `theme` / `sky` (Himmelsverlauf nach Wetter und Tageszeit) |
| `clouds`, `cloud_opacity`, `animations` | Wolken an/aus, Deckkraft 0–1, Animationen |
| `font` | `ha`, `system`, `rounded`, `serif`, `mono`, `condensed` |
| `font_scale` | 0.6–2 (1) |
| `spacing` | `tight` / `normal` / `airy` |
| `icon_size`, `radius` | Pixel (56 / 12) |
| `accent_color`, `rain_color` | Farben |
| `attributes` | Liste aus `humidity`, `pressure`, `wind`, `wind_gust`, `rain_24h` … (siehe Editor) |
| `irradiance_entity` | optionaler Strahlungssensor |
| `show_current`, `show_attributes`, `show_forecast`, `show_quality`, `show_wind`, `show_toggle` | je `true`/`false` |

## Entitäten

- `weather.<name>`: aktuelle Werte, Vorhersage stündlich und täglich, Zusatzattribute `quality`, `sources`, `providers_used`, `best_provider`.
- Sensoren (Diagnose und Auswertung):
  - Datenqualität (`full`, `degraded`, `providers_only`, `station_only`, `unavailable`), bester Anbieter, aktive Anbieter
  - Abweichung Temperatur / Luftfeuchte / Luftdruck / Wind, Regen-Faktor (Station/Modell)
  - Niederschlag nächste 24 h
  - Globalstrahlung jetzt und nächste Stunde (W/m²)
  - Einstrahlung heute, heute (Rest), morgen (kWh/m²), mit Stundenwerten im Attribut `forecast`

## Schnittstelle für z. B. PV-Prognose

Dienst `weather_fusion.get_forecast` (liefert eine Antwort, ändert nichts):

```yaml
action: weather_fusion.get_forecast
data:
  type: hourly      # oder daily
  hours: 48
response_variable: wf
```

Antwort: `quality`, `best_provider`, `providers_used`, `forecast` (Liste). Stündlich je Eintrag u. a. `temperature_c`, `humidity_pct`, `pressure_hpa`, `wind_speed_kmh`, `wind_gust_kmh`, `cloud_cover_pct`, `precipitation_mm`, `precipitation_probability`, **`ghi_wm2`** (Globalstrahlung), `condition`. Täglich u. a. `ghi_kwh_m2`.

Die Globalstrahlung kommt aus den Anbietern, wird mit einem Strahlungssensor der Station abgeglichen (falls vorhanden) und sonst aus Clear-Sky-Modell × Bewölkung geschätzt. Für eine PV-Prognose musst du daraus mit Neigung, Ausrichtung und Anlagenleistung selbst die Erzeugung berechnen (diese Umrechnung ist **nicht** enthalten).

## Wie die Verrechnung funktioniert (Kurzfassung)

- Alle Anbieter werden auf °C, hPa (Meereshöhe), km/h, mm, W/m² und volle Stunden gebracht.
- Gewicht je Anbieter und Größe = 1 / (Fehler + Konstante), Fehler gegen die Station, mindestens 12 Messpunkte nötig, Ausreißer per MAD-Filter (bei nur 2 Anbietern entscheidet die Station).
- Korrektur = Dauer-Versatz P + (aktuelle Abweichung D − P) · e^(−Vorlaufzeit/τ). τ: Temperatur 12 h, Feuchte 6 h, Wind 3 h, Luftdruck 48 h (einstellbar).
- Regen: kurzfristig aus der Regenrate der Station, danach Faktor Station/Modell der letzten 24 h (auf 0,5–2 begrenzt, klingt ab).
- Wettersymbol: Mehrheitsentscheid der Anbieter, abgeglichen mit gemessenem Regen, Tag/Nacht über den Sonnenstand.

## Bekannte Grenzen (ehrlich)

- **Nicht in einer echten HA-Installation getestet**, auch nicht in 2026.11. Die Anbieter-Parser wurden nur mit selbst erstellten Beispieldaten nach der veröffentlichten API-Beschreibung geprüft.
- Nicht überprüft: Bright-Sky-Niederschlagsfenster und Feld `precipitation_probability`; die genaue Wirkung der Open-Meteo-Parameter `elevation` und `models`; ob `weather.get_forecasts` fremder Entitäten immer in deren Anzeigeeinheit liefert (es wird anhand der Entity-Attribute umgerechnet).
- Lux → W/m² nutzt den Näherungsfaktor 126,7 (Lux pro W/m²). Ein echter Strahlungssensor ist deutlich besser.
- Der Dauer-Versatz lernt langsam (Halbwertszeit 72 h) und kennt keinen Tagesgang. Die Anbieter-Fehler (MAE) werden gegen den aktuellen Anbieter-Wert gemessen, nicht gegen die echte Vorhersagegüte nach Vorlaufzeit.
- Karten-Editor nur gegen eine Attrappe von `ha-form` getestet, nicht im echten Frontend.
- Keine Marken-Icons (HACS/HA-Brands) enthalten.
- Open-Meteo ist für nicht-kommerzielle Nutzung kostenlos. Bei kommerzieller Nutzung die Bedingungen des Anbieters prüfen.

## Entwickeln

```bash
pip install pytest pytest-asyncio pytest-homeassistant-custom-component home-assistant-frontend
pytest tests
```

## Lizenz

MIT, siehe `LICENSE`.
