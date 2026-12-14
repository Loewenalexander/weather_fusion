# Weather Fusion

Wetter-Integration für Home Assistant (HACS), die **die eigene Wetterstation mit mehreren Vorhersage-Anbietern verrechnet**, damit die Vorhersage zu dem passt, was bei dir vor der Tür wirklich gemessen wird. Dazu eine eigene Lovelace-Karte im Stil der [weather-chart-card-ha](https://github.com/w4mhi/weather-chart-card-ha) (nur die Idee, kein Code und keine Grafiken übernommen).

> **Status: 0.4.0, ungetestet in einer echten Home-Assistant-Installation.**
> Getestet wurde nur mit der Test-Umgebung von HA 2026.2.3 (103 automatische Tests, darunter eine Karten-Matrix mit rund 1160 Darstellungs-Konfigurationen in einem Headless-Browser). Die Anbieter-APIs wurden nicht live abgefragt. Siehe „Bekannte Grenzen“.

## Was sie macht

- **2–3 Anbieter parallel**: Open-Meteo (Modelle ICON, ECMWF, „best match“), Bright Sky (DWD MOSMIX), MET Norway und beliebige vorhandene `weather.*`-Entitäten.
- **Bester Anbieter wird automatisch gewichtet**: je Messgröße nach dem Fehler gegenüber deiner Station (Modus `auto`, `equal` oder `best`).
- **Abweichung Station ↔ Vorhersage** (Temperatur, Feuchte, Luftdruck, Wind, Regen, Einstrahlung) wird in die Vorhersage eingerechnet. Kurzfristig voll, mit der Zeit klingt sie ab, ein langsam lernender Dauer-Versatz bleibt.
- **Plausibilitätsprüfung** für Station und Anbieter: Wertebereich, veraltete Messwerte, Sprünge, Ausreißer gegen die anderen Anbieter, Böen ≥ Wind, Luftdruck absolut/auf Meereshöhe.
- **Ausfallsicher**: Station weg → nur Anbieter. Anbieter weg → Station + zuletzt gespeicherte Vorhersage. Alles weg → `unavailable`. Zustand überlebt einen Neustart ohne Internet. Fehlerhafte Anbieter werden mit steigender Pause erneut versucht.
- **Einrichtungs-Assistent**: Willkommen → Standort → Anbieter („Automatisch“ oder selbst wählen) → automatisch erkannte Stationssensoren (Zigbee, WLAN, Matter … alles, was als normale Sensor-Entität in HA vorhanden ist) → Zuordnung mit Vorschlägen.
- **Alles später änderbar**: Zahnrad der Integration → *Konfigurieren* (Anbieter, Station, Feinabstimmung, Plausibilität).
- **Viele Werte**: Temperatur, gefühlte Temperatur, Taupunkt, Luftfeuchte, Luftdruck, Wind/Böen/Richtung, Bewölkung, Sichtweite, **UV-Index**, Niederschlag und -wahrscheinlichkeit, Strahlung, **Sonnenaufgang/-untergang**, Tageslichtdauer, **Mondphase**, Regen der letzten 24 h (gemessen).
- **Zwei Wetter-Entitäten**: `weather.<name>` (Station + Prognose verrechnet) und „Online-Prognose“ (Entity-ID je nach HA-Sprache z. B. `weather.<name>_online_prognose`; reiner Mittelwert der Anbieter, **ohne** Stationsabgleich). Die Karte nutzt beide für den Regler „Eigene Station / Beides / Online-Prognose“.
- **Für fremde Stationen gedacht**: Die Zuordnung der Sensoren erkennt Einheiten (°F, inHg, mph, in, in/h, m/s, Knoten, kPa …) und typische Namen von Ecowitt, WeatherFlow Tempest und Netatmo (siehe „Andere Stationen“). Alles lässt sich unter *Konfigurieren → Station* von Hand ändern.
- **Karten-Editor mit Assistent und Vorschaubildern**: Layout, Datenquelle, Symbol-Pakete (hell und dunkel nebeneinander), Wolken-, Sonnen- und Linienformen werden als Bilder zum Anklicken gezeigt. Dazu eigener Standard speichern, laden und alles zurücksetzen (siehe „Karten-Editor“).
- **Karte stark einstellbar**: Anzeige-Pakete, Hell/Dunkel, Wochentag und/oder Datum in der Tagesvorhersage und für jedes Element einzeln Größe, Schrift, Farbe, Ausrichtung, Reihenfolge und Ein-/Ausblenden (siehe „Einzelne Elemente“).
- **Fehlersuche eingebaut**: Sensor „Stationseingänge“ (zeigt je Wert, welcher Sensor gelesen wird und ob er „ok“ ist) und Diagnose-Download (Zahnrad → *Diagnose herunterladen*, Standort wird geschwärzt).
- **Schnittstelle für Weiterverarbeitung** (z. B. PV-Prognose): Sensoren und ein Dienst, siehe unten.

## Installation

### Über HACS („Marktplatz“)

1. HACS → ⋮ → *Benutzerdefinierte Repositories* → `https://github.com/Loewenalexander/weather_fusion` einfügen → Typ **Integration**.
2. *Weather Fusion* herunterladen, Home Assistant neu starten.

**Wichtig bei Updates:** HACS lädt die neueste **Release** (Tag) von GitHub, nicht den Stand von `main`. Nach dem Hochladen neuer Dateien muss auf GitHub unter *Releases → Draft a new release* eine **neue** Release mit **neuem Tag** (z. B. `0.4.1`) veröffentlicht werden. Sonst installiert HACS weiter die alte Release, auch wenn `main` neuer ist. Danach in HACS ⋮ → *Informationen neu laden* und *Aktualisieren*.

### Manuell

Ordner `custom_components/weather_fusion` nach `/config/custom_components/` kopieren, neu starten.

### Einrichten

*Einstellungen → Geräte & Dienste → Integration hinzufügen → Weather Fusion.*

1. **Willkommen**: Kurzbeschreibung, was die Integration macht.
2. **Standort**: Name, Standort, Höhe über NN.
3. **Online-Anbieter**: *Automatisch* (empfohlen, keine weitere Eingabe nötig) oder *Selbst auswählen* (Anbieter, eigene `weather.*`-Entitäten, Gewichtung nach Genauigkeit / gleich / bester). Für **MET Norway** ist eine Kontakt-Adresse Pflicht (Nutzungsbedingungen verlangen sie im User-Agent).
4. **Station**: Stationsgeräte werden gefunden und vorgeschlagen. Zuordnung prüfen.
5. Fertig. Die Karte ist automatisch registriert.

Automatisch heißt: ICON + ECMWF + (Bright Sky bei Land „DE“, sonst Open-Meteo best match), Gewichtung nach Genauigkeit.

## Karte

Karte hinzufügen → **Weather Fusion Card** (Editor mit allen Optionen), oder YAML:

```yaml
type: custom:weather-fusion-card
entity: weather.wetterstation_bebra
layout: chart          # chart | compact | tiles | minimal
```

### Karten-Editor

Reiter oben im Editor:

| Reiter | Inhalt |
|---|---|
| **Assistent** | 6 Schritte: Willkommen (kurze Beschreibung) → Quelle → Ansicht → Werte → Design → Zusammenfassung |
| **Ansicht** | Datenquelle (Bilder: Station / Beides / Online) mit Statusanzeige, Layout (4 Skizzen), Vorhersage |
| **Werte** | Schnellauswahl Wenig / Standard / Viel / Alles, Bereiche ein-/ausblenden, einzelne Werte |
| **Design** | Symbol-Pakete mit Vorschau in Hell und Dunkel, Hell/Dunkel, Wolken-, Sonnen-, Linienform (je als Vorschaubild), Hintergrund, Animation |
| **Feinschliff** | Schrift, Größen, Farben und „Einzelne Elemente“ |
| **Standard** | Alles zurücksetzen (mit Rückfrage), eigenen Standard speichern / anwenden / löschen |

Die Statusanzeige zeigt, wie viele Werte von deiner Station kommen und wie viele Online-Anbieter aktiv sind. **Station und Anbieter selbst** wählst du nicht in der Karte, sondern in der Integration (*Einstellungen → Geräte & Dienste → Weather Fusion → Konfigurieren*). Die Karte verlinkt dorthin.

**Eigener Standard:** „Aktuelle Einstellungen als meinen Standard speichern“ legt alle Karten-Einstellungen **außer** Wetter-Entität und Strahlungs-Sensor ab. Er wird in Home Assistant gespeichert (gilt auf allen Geräten, Speichern nur als Administrator). Neue Karten starten damit. Ist der Server nicht erreichbar, wird nur im Browser gespeichert und der Editor sagt das. „Alles zurücksetzen“ stellt die Werkseinstellungen wieder her und behält die Wetter-Entität. Der Standard wird über zwei WebSocket-Befehle gelesen und geschrieben: `weather_fusion/defaults_get` (jeder Benutzer) und `weather_fusion/defaults_set` (nur Administratoren).

### Regler „Eigene Station / Beides / Online-Prognose“

Oben auf der Karte (Option `show_source_slider`, Start-Stufe `source_mode`). Die Karte findet die Online-Entität selbst (gleiche Integration, Attribut `source_mode: online`).

| Stufe | Aktuelle Werte | Verlauf / Vorhersage |
|---|---|---|
| **Eigene Station** | nur was die Station wirklich misst, sonst „–“ | gemessener Stundenverlauf der letzten Stunden (keine Prognose) |
| **Beides** (Mitte) | Station + Prognose verrechnet, daneben „Online …“ zum Vergleich | verrechnete Prognose, gestrichelt die reine Online-Prognose |
| **Online-Prognose** | reine Anbieter-Werte | reine Online-Prognose |

Sonnenaufgang, Sonnenuntergang, Tageslicht und Mondphase werden unabhängig von der Stufe berechnet.
Die gewählte Stufe gilt, bis die Seite neu geladen wird (danach gilt wieder `source_mode`).
Mit einer fremden Wetter-Entität (ohne Weather-Fusion) gibt es keinen Regler, die Karte zeigt dann einfach deren Werte.

### Zusatzwerte (`attributes`, im Editor wählbar)

`apparent_temperature` (gefühlt), `humidity`, `dew_point` (Taupunkt), `pressure`, `wind`, `wind_gust`, `cloud_coverage`, `visibility` (Sicht), `uv_index`, `precip_prob` (Regenrisiko), `rain_rate`, `rain_last_24h` (gemessen), `rain_next_24h` (Prognose), `irradiance`, `temp_range` (Max/Min), `sunrise`, `sunset`, `daylight_hours`, `moon_phase`.

Dazu kommen `wind_bearing` (Richtung als Himmelsrichtung), `pressure_trend`, `temp_trend` (Tendenz aus dem Stationsverlauf), `sun_next` (nächstes Sonnenereignis) und `last_update` (Alter der Daten).

In der Tagesvorhersage zeigt `daily_label` (`weekday` / `date` / `both`, Standard `both`) Wochentag und/oder Datum.

Bei vielen Werten bricht die Karte sauber um: `attr_position` (`auto` = bei mehr als 4 Werten unter dem Hauptwert in voller Breite, `side`, `below`), `attr_style` (`list`, `stacked`, `chips`), `attr_columns` (0 = automatisch). Ist ein UV-Wert nur geschätzt, steht davor „~“.
Unter der Vorhersage lassen sich Zeilen einblenden (`forecast_rows`: `wind`, `precip_prob`, `humidity`, `uv_index`, `cloud_coverage`, `pressure`, `dew_point`). Zu schmale Spalten blenden Beschriftungen aus, statt sie zu überlappen.

### Designs

| Option | Werte (Standard) |
|---|---|
| `pack` | Anzeige-Paket der Symbole: `classic`, `gradient` (Verläufe), `flat` (flach), `line` (Linien), `glyph` (reduzierte Zeichen). Jedes Paket hat eigene Formen für Sonne, Wolken, Regen, Schnee, Blitz, Nebel und Wind |
| `scheme` | `auto` (folgt dem Home-Assistant-Thema), `light`, `dark` (erzwingt helle/dunkle Karte und passende Symbolfarben) |
| `cloud_style` | `puffy` (rund), `fluffy` (Quellwolke), `flat` (Schichten), `wisps` (Schleier) |
| `sun_style` | `rays` (8 Strahlen), `burst` (12), `glow` (Glühen), `rings` (Ringe), `disc` (Scheibe) |
| `icon_design` | `color` (farbig), `outline` (Linien), `mono` (einfarbig) |
| `animations` | `off`, `subtle`, `normal`, `lively` (`normal`; alt `true/false` wird übernommen) |
| `clouds`, `cloud_opacity`, `sun_bg` | Wolken im Hintergrund, Deckkraft 0–1, große Sonne/Mond im Hintergrund |
| `background` | `theme` / `sky` (Himmelsverlauf nach Wetter und Tageszeit) |
| `show_sun_arc` | Sonnenbogen mit Auf-/Untergang und aktueller Sonnenposition |

### Größen, Schrift, Layout

| Option | Werte (Standard) |
|---|---|
| `layout` | `chart` (Verlauf), `compact`, `tiles`, `minimal` (`chart`) |
| `forecast_type` | `hourly` / `daily` (`hourly`) |
| `forecast_count`, `hourly_step` | 3–24 Einträge (8), Stunden pro Spalte 1–12 (3) |
| `icon_size`, `forecast_icon_size` | Symbol oben (56 px), in der Vorhersage (0 = automatisch) |
| `temp_scale`, `chart_height` | Größe der Temperatur (1), Höhe des Diagramms in px (118) |
| `font`, `font_scale`, `spacing`, `radius` | Schrift, Schriftgröße 0.6–2, `tight`/`normal`/`airy`, Ecken in px |
| `accent_color`, `rain_color` | Farben |
| `irradiance_entity` | optionaler eigener Strahlungssensor |
| `show_current`, `show_attributes`, `show_forecast`, `show_quality`, `show_toggle` | je `true`/`false` |

### Einzelne Elemente

Im Karten-Editor unter „Einzelne Elemente“ (oder per YAML `elements:`) lässt sich jedes Teil getrennt einstellen. Es gelten nur Werte, die du setzt; alles andere bleibt Standard.

```yaml
elements:
  temp: { size: 1.4, color: "#ff9800", weight: bold }
  fc_label: { font: serif, caps: true }
  val:uv_index: { show: false }        # einzelnen Zusatzwert ausblenden
  s_footer: { order: 15 }              # Bereich weiter nach oben schieben
```

| Gruppe | Elemente |
|---|---|
| Kopf | `icon`, `temp`, `cond`, `online_temp`, `now` |
| Werte | `attrs`, `attr_label`, `attr_value`, `attr_sub` und je Zusatzwert `val:<name>` (z. B. `val:uv_index`) |
| Vorhersage | `fc_label`, `fc_icon`, `fc_temp`, `fc_low`, `fc_precip`, `fc_rows`, `chart` |
| Bedienung | `toggle`, `legend`, `sun_times` |
| Bereiche (Reihenfolge) | `s_slider`, `s_head`, `s_sunarc`, `s_ctl`, `s_forecast`, `s_footer` |

Je nach Art gibt es: `show`, `size` (0,4–3), `font`, `weight` (`light`/`normal`/`medium`/`bold`), `color` (nur Hex, Farbname, `rgb()`/`hsl()` oder `var(--name)`), `align`, `caps`, `order` (1–99), bei Symbolen zusätzlich `pack` und `design`. Ungültige Eingaben werden verworfen, nicht angezeigt. Die Größen nutzen CSS `zoom` (Firefox erst ab Version 126).

Das Layout `minimal` hat keinen Regler; die Stufe wird dort über `source_mode` gesetzt.
Aus Version 0.1.x werden `rain_24h` (heißt jetzt `rain_next_24h`, es war immer die Prognose) und `show_wind: false` übernommen.

## Entitäten

- `weather.<name>`: aktuelle Werte (inkl. UV-Index, Sichtweite, Taupunkt, gefühlte Temperatur), Vorhersage stündlich und täglich. Zusatzattribute: `quality`, `sources`, `providers_used`, `best_provider`, `rain_last_24h`, `rain_rate`, `irradiance`, `sunrise`, `sunset`, `daylight_hours`, `moon_phase`, `moon_phase_fraction`, `station_history` (Stundenwerte der Station, 24 h; wird nicht in die Datenbank geschrieben).
- „Online-Prognose“ (`weather.<name>_online_prognose` bzw. `_online_forecast`, je nach Sprache): dieselben Anbieter, aber ohne Stationsabgleich (für den Vergleich in der Karte).
- Sensoren (Diagnose und Auswertung):
  - Datenqualität (`full`, `degraded`, `providers_only`, `station_only`, `unavailable`), bester Anbieter, aktive Anbieter
  - **Stationseingänge** (Zustand „n/m“ = n von m zugeordneten Werten sind in Ordnung; Attribut `inputs` zeigt je Wert Sensor und Status, `condition_source` ob das Symbol gemessen oder aus der Prognose ist)
  - Abweichung Temperatur / Luftfeuchte / Luftdruck / Wind, Regen-Faktor (Station/Modell)
  - Niederschlag nächste 24 h
  - UV-Index, Taupunkt, gefühlte Temperatur, Sichtweite, Sonnenaufgang, Sonnenuntergang
  - Globalstrahlung jetzt und nächste Stunde (W/m²)
  - Einstrahlung heute, heute (Rest), morgen (kWh/m²), mit Stundenwerten im Attribut `forecast`

**„Regen erkannt“**: Hat die Station einen Regen-Schalter (`binary_sensor`, z. B. „Rain state“) oder einen Text-Sensor für die Niederschlagsart (`none` / `rain` / `hail` / `rain_hail`), steht er unter *Konfigurieren → Station* als „Regen erkannt“ zur Wahl. „Ein“ setzt das Symbol auf Regen (bei ≤ 0,5 °C Schnee), „Aus“ behauptet nichts. Eine Regenrate in mm/h hat immer Vorrang.

**UV-Sensor der Station**: Wird ein UV-Sensor erkannt, steht er unter *Konfigurieren → Station* als eigene Zuordnung („UV-Index“) zur Wahl. Ohne Zuordnung nimmt Weather Fusion den UV-Wert der Anbieter. Liefert keiner einen, wird er aus Sonnenstand und Bewölkung **geschätzt** (Quelle `estimate`, in der Karte mit „~“).

## Andere Stationen

Die automatische Zuordnung arbeitet mit Geräteklasse, Einheit und Namen. Bei der Prüfung gegen die Dokumentation auf home-assistant.io (Stand 14.12.2026) ist aufgefallen, wo Stationen leicht verwechselt werden. Das ist abgefangen:

- **Dampfdruck, Feuchtkugeltemperatur, Windflaute („lull“), Boden-/Pooltemperatur, Blitzentfernung** werden nie als Hauptwert genommen.
- **Regenmengen, die kein Zähler sind** (Stunden-, Tages-, Wochen-Summen, 1-Minuten-Menge, Sensoren mit `state_class: measurement`) werden nicht als Regenzähler vorgeschlagen. Setzt ein zugeordneter „Zähler“ innerhalb von 24 Stunden mehr als dreimal zurück, behandelt Weather Fusion ihn nicht als Zähler (keine abgeleitete Regenrate, kein 24-h-Wert, kein Stundenverlauf daraus).
- **Einheiten**: °F, K, inHg, kPa, Pa, mmHg, mph, m/s, Knoten, in, cm, in/h, kW/m², klx werden umgerechnet.
- **Luftdruck**: Stationsdruck (absolut) oder auf Meereshöhe reduziert wird automatisch erkannt (`pressure_mode`), die Höhe stellst du bei der Einrichtung ein.

Was die Dokumentation für die Kernintegrationen hergibt (Namen, nicht die genauen Entity-IDs):

| Station | Laut Doku vorhanden | Hinweis |
|---|---|---|
| Ecowitt | Regenrate (mm/h oder in/h), Gesamtregen („Rainfall“), Tages-/Wochen-/Monats-/Jahresregen, „Rain state“ (binary), Wind/Böe/Richtung, Druck, Strahlung (W/m²), Licht (lx), UV | Gesamtregen wird Zähler, Tages-/Wochenwerte nicht |
| WeatherFlow (Tempest) | „Precipitation intensity“ (Rate), „Precipitation“ (Menge der letzten Minute), „Precipitation type“, Wind/Böe/Flaute, Druck auf Stationshöhe, UV, Irradiance, Illuminance | Intensität wird Regenrate, Niederschlagsart wird „Regen erkannt“, die 1-Minuten-Menge bleibt außen vor |
| Netatmo | Regen, Regen letzte Stunde (`sum_rain_1`), Regen Tag (`sum_rain_24`), Wind/Böe/Richtung (nur nach alter Doku) | Stunden-/Tagessummen werden nicht als Zähler genommen. Die aktuelle HA-Doku-Seite zu Netatmo nennt die Sensoren nicht, die Namen sind daher nicht bestätigt |

Nicht geprüft: Davis/WeatherLink, Ambient, ESPHome-Eigenbauten und alles, was nicht in der Tabelle steht. Dort bleibt die manuelle Zuordnung unter *Konfigurieren → Station*. Die Tests (`tests/test_stations.py`) nutzen Sensor-Sätze, die aus den Namen der Dokumentation abgeleitet sind, **nicht** von echten Geräten abgelesen.

## Schnittstelle für z. B. PV-Prognose

Dienst `weather_fusion.get_forecast` (liefert eine Antwort, ändert nichts):

```yaml
action: weather_fusion.get_forecast
data:
  type: hourly      # oder daily
  hours: 48
response_variable: wf
```

Antwort: `quality`, `best_provider`, `providers_used`, `forecast` (Liste). Stündlich je Eintrag u. a. `temperature_c`, `humidity_pct`, `pressure_hpa`, `wind_speed_kmh`, `wind_gust_kmh`, `cloud_cover_pct`, `precipitation_mm`, `precipitation_probability`, **`ghi_wm2`** (Globalstrahlung), `uv_index`, `dew_point_c`, `apparent_temperature_c`, `visibility_km`, `condition`. Täglich u. a. `ghi_kwh_m2`, `uv_index_max`.

Die Globalstrahlung kommt aus den Anbietern, wird mit einem Strahlungssensor der Station abgeglichen (falls vorhanden) und sonst aus Clear-Sky-Modell × Bewölkung geschätzt. Für eine PV-Prognose musst du daraus mit Neigung, Ausrichtung und Anlagenleistung selbst die Erzeugung berechnen (diese Umrechnung ist **nicht** enthalten).

## Wie die Verrechnung funktioniert (Kurzfassung)

- Alle Anbieter werden auf °C, hPa (Meereshöhe), km/h, mm, W/m² und volle Stunden gebracht.
- Gewicht je Anbieter und Größe = 1 / (Fehler + Konstante), Fehler gegen die Station, mindestens 12 Messpunkte nötig, Ausreißer per MAD-Filter (bei nur 2 Anbietern entscheidet die Station).
- Korrektur = Dauer-Versatz P + (aktuelle Abweichung D − P) · e^(−Vorlaufzeit/τ). τ: Temperatur 12 h, Feuchte 6 h, Wind 3 h, Luftdruck 48 h (einstellbar).
- Regen: kurzfristig aus der Regenrate der Station, danach Faktor Station/Modell der letzten 24 h (auf 0,5–2 begrenzt, klingt ab).
- UV-Index: gewichteter Mittelwert der Anbieter; Stations-UV-Sensor (falls zugeordnet) skaliert ihn kurzfristig. Ohne Anbieterwert: Clear-Sky-Modell (12,5·sin(Sonnenhöhe)^2,42) × Wolkenfaktor (Kasten-Czeplak).
- Taupunkt (Magnus) und gefühlte Temperatur (Steadman) werden nach der Korrektur aus Temperatur, Feuchte und Wind berechnet. Sonnenzeiten und Mondphase werden lokal berechnet (NOAA-Verfahren, mittlere Mondphase), ohne Internet.
- Wettersymbol: Mehrheitsentscheid der Anbieter, abgeglichen mit gemessenem Regen, Tag/Nacht über den Sonnenstand. Regen/Schnee erkennt die Station über die Regenrate (mm/h). Fehlt sie oder steht sie auf 0, wird die Rate aus dem Regenzähler der letzten ca. 30 Minuten abgeleitet (ab ca. 0,1 mm/h = „es regnet“). Ob das Symbol gemessen oder aus der Prognose ist, steht unten in der Karte („Symbol: gemessen / Prognose“) und im Attribut `sources.condition`.

## Bekannte Grenzen (ehrlich)

- **Nicht in einer echten HA-Installation getestet**, auch nicht in 2026.11. Die Anbieter-Parser wurden nur mit selbst erstellten Beispieldaten nach der veröffentlichten API-Beschreibung geprüft.
- Nicht überprüft: Bright-Sky-Niederschlagsfenster und Feld `precipitation_probability`; die genaue Wirkung der Open-Meteo-Parameter `elevation` und `models`; ob `weather.get_forecasts` fremder Entitäten immer in deren Anzeigeeinheit liefert (es wird anhand der Entity-Attribute umgerechnet).
- Lux → W/m² nutzt den Näherungsfaktor 126,7 (Lux pro W/m²). Ein echter Strahlungssensor ist deutlich besser.
- Der Dauer-Versatz lernt langsam (Halbwertszeit 72 h) und kennt keinen Tagesgang. Die Anbieter-Fehler (MAE) werden gegen den aktuellen Anbieter-Wert gemessen, nicht gegen die echte Vorhersagegüte nach Vorlaufzeit.
- Die Pakete sind auf Aussehen und Fehlerfreiheit geprüft (Screenshots, 1160 Konfigurationen ohne Fehler), nicht auf Geschmack. Ob 5 Pakete in Hell und Dunkel auf deinem Gerät gut aussehen, siehst nur du.
- Karten-Editor nur gegen eine Attrappe von `ha-form` getestet, nicht im echten Frontend (Vorschaubilder, Assistent und Standard-Funktionen wurden in einem Headless-Browser durchgeklickt, die Bilder als Screenshot geprüft). Auch Regler, Animationen und Designs wurden nur in einem Headless-Browser geprüft.
- UV-Index: Anbieter-Werte nicht live geprüft (Open-Meteo `uv_index`, MET Norway nur stündlich über `/complete`, nicht in 6-Stunden-Schritten). Die Schätzung ohne Anbieter ist eine Näherung, kein Messwert.
- Regen-Erkennung: Es zählt eine Regenrate (mm/h), ein „Regen erkannt“-Schalter oder die Ableitung aus einem Regenzähler (mm). Aus dem Zähler lässt sich Regen erst nach ca. 10–20 Minuten erkennen, und sehr leichter Nieselregen unter der Kippmenge der Station bleibt unsichtbar. „Trocken“ wird aus dem Zähler nie behauptet.
- Ob der Regen-Fehler auf deinem System wirklich daran lag, dass nur ein Zähler zugeordnet war, ist eine Vermutung. Der Sensor „Stationseingänge“ und die Fußzeile der Karte zeigen, woher das Symbol kommt.
- „Eigene Station“ zeigt nur Werte, die die Station liefert. Wettersymbol und Bewölkung kommen aus der Prognose, außer die Station liefert Regen oder Strahlung (dann wird daraus ein Symbol abgeleitet). Der Stationsverlauf füllt sich erst nach dem Einrichten stündlich.
- Sonnenzeiten: Abweichung zur Referenz (`astral`) im Test höchstens ca. 3 Minuten; in Polarregionen ohne Auf-/Untergang gibt es keine Werte.
- Mondphase: Näherung (mittlerer synodischer Monat), kann um einige Stunden abweichen. Auf der Südhalbkugel wird das Symbol gespiegelt.
- Die Wolken-/Sonnen-/Symbol-Designs sind eigene Zeichnungen; nicht alle Kombinationen wurden in allen Themen von Home Assistant geprüft.
- Keine Marken-Icons (HACS/HA-Brands) enthalten.
- Open-Meteo ist für nicht-kommerzielle Nutzung kostenlos. Bei kommerzieller Nutzung die Bedingungen des Anbieters prüfen.

## Entwickeln

```bash
pip install pytest pytest-asyncio pytest-homeassistant-custom-component home-assistant-frontend
pytest tests
```

## Lizenz

MIT, siehe `LICENSE`.
