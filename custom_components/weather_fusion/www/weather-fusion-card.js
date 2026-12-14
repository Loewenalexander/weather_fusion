/*
 * Weather Fusion Card  –  gehört zur Integration "Weather Fusion"
 * Eigenständige Karte ohne externe Abhängigkeiten: 4 Layouts, Regler Station/Beides/Online,
 * wählbare Wolken-/Sonnen-/Symbol-Designs, grafischer Editor. Alle Grafiken sind eigens gezeichnet (SVG).
 */
const WF_VERSION = "0.4.0";

/* ------------------------------------------------------------------ Texte */
const WF_TXT = {
  de: {
    hourly: "Stündlich", daily: "Täglich", today: "Heute", no_data: "Keine Daten", no_entity: "Bitte eine Wetter-Entität wählen",
    no_fc: "Keine Vorhersage verfügbar", no_hist: "Noch keine Stationsdaten – der Verlauf füllt sich stündlich",
    q_full: "Station + Prognose", q_degraded: "Eingeschränkt", q_providers_only: "Nur Prognose (Station fehlt)",
    q_station_only: "Nur Station (Prognose fehlt)", q_unavailable: "Keine Daten", from_station: "Station", from_forecast: "Prognose", cond_src_station: "Symbol: gemessen", cond_src_forecast: "Symbol: Prognose",
    loading: "Lade Prognose …", feels: "Gefühlt", online: "Online", gust: "Böen",
    // Zusatzwerte
    humidity: "Luftfeuchte", pressure: "Luftdruck", wind: "Wind", wind_gust: "Böen", cloud_coverage: "Bewölkung", dew_point: "Taupunkt",
    apparent_temperature: "Gefühlt", visibility: "Sicht", uv_index: "UV-Index", precip_prob: "Regenrisiko", rain_rate: "Regenrate",
    rain_last_24h: "Regen letzte 24 h", rain_next_24h: "Regen nächste 24 h", irradiance: "Strahlung", temp_range: "Max / Min",
    sunrise: "Sonnenaufgang", sunset: "Sonnenuntergang", daylight_hours: "Tageslicht", moon_phase: "Mond", trend: "Trend 24 h", sun: "Sonne",
    wind_bearing: "Windrichtung", pressure_trend: "Drucktrend 3 h", temp_trend: "Temperaturtrend 1 h", sun_next: "Nächste Sonnenzeit", last_update: "Aktualisiert",
    steady: "stabil", in_: "in",
    uv_0: "niedrig", uv_1: "mäßig", uv_2: "hoch", uv_3: "sehr hoch", uv_4: "extrem",
    moon_new_moon: "Neumond", moon_waxing_crescent: "Zunehmende Sichel", moon_first_quarter: "Erstes Viertel", moon_waxing_gibbous: "Zunehmender Mond",
    moon_full_moon: "Vollmond", moon_waning_gibbous: "Abnehmender Mond", moon_last_quarter: "Letztes Viertel", moon_waning_crescent: "Abnehmende Sichel",
    // Quellen-Regler
    mode_station: "Eigene Station", mode_both: "Beides", mode_online: "Online-Prognose", src_label: "Datenquelle",
    lg_fused: "Station + Prognose", lg_online: "Online", lg_station: "Station (gemessen)",
    layout_chart: "Verlauf (Diagramm)", layout_compact: "Kompakt", layout_tiles: "Kacheln (Dashboard)", layout_minimal: "Minimal",
    // Editor: Abschnitte
    sec_show: "Anzeige & Werte", sec_design: "Design (Wolken, Sonne, Symbole)", sec_sizes: "Größen & Schrift",
    // Editor: Felder (e_<feldname>)
    e_entity: "Wetter-Entität", e_layout: "Layout", e_source_mode: "Datenquelle (Start)", e_show_source_slider: "Regler Station/Beides/Online anzeigen",
    e_forecast_type: "Start-Ansicht", e_daily_label: "Beschriftung Tagesprognose", dl_weekday: "Wochentag (Mo)", dl_date: "Datum (14.12.)", dl_both: "Wochentag + Datum",
    sec_source: "Datenquelle & Vorhersage", sec_elements: "Einzelne Elemente (Schrift, Größe, Farbe, Position)",
    el_hint: "Wähle ein Element und stelle es einzeln ein. Position: kleinere Zahl = weiter vorn (0 = Standard; Bereiche: Regler 10, Kopf 20, Sonnenbogen 30, Umschalter 40, Vorhersage 50, Fußzeile 60).",
    elg_head: "Aktuelle Werte", elg_values: "Zusatzwerte", elg_forecast: "Vorhersage", elg_controls: "Bedienung & Legende", elg_sections: "Bereiche", elg_single: "Einzelner Wert",
    el_icon: "Wettersymbol (groß)", el_temp: "Temperatur (groß)", el_cond: "Wettertext", el_online_temp: "Online-Vergleich im Kopf", el_now: "Kopfblock (Symbol + Temperatur)",
    el_attrs: "Zusatzwerte-Block", el_attr_label: "Zusatzwerte: Bezeichnung", el_attr_value: "Zusatzwerte: Wert", el_attr_sub: "Zusatzwerte: Online-Vergleich / Untertitel",
    el_fc_label: "Vorhersage: Uhrzeit / Tag", el_fc_icon: "Vorhersage: Symbole", el_fc_temp: "Vorhersage: Temperatur", el_fc_low: "Vorhersage: Tiefstwert",
    el_fc_precip: "Vorhersage: Niederschlag", el_fc_rows: "Vorhersage: Zusatzzeilen", el_chart: "Diagramm",
    el_toggle: "Umschalter Stündlich/Täglich", el_legend: "Legende", el_sun_times: "Sonnenbogen: Zeiten",
    el_s_slider: "Bereich: Quellen-Regler", el_s_head: "Bereich: Aktuelle Werte", el_s_sunarc: "Bereich: Sonnenbogen", el_s_ctl: "Bereich: Umschalter/Legende",
    el_s_forecast: "Bereich: Vorhersage", el_s_footer: "Bereich: Fußzeile",
    p_element: "Element", p_show: "Anzeigen", p_size: "Größe (Faktor)", p_font: "Schriftart", p_weight: "Schriftstärke", p_color: "Farbe (z. B. #ff0000)",
    p_align: "Ausrichtung", p_caps: "GROSSBUCHSTABEN", p_order: "Position (0 = Standard, kleiner = weiter vorn)", p_pack: "Symbol-Paket", p_design: "Symbol-Stil",
    p_reset: "Dieses Element auf Standard zurücksetzen",
    w_default: "Standard", w_light: "Dünn", w_normal: "Normal", w_medium: "Mittel", w_bold: "Fett",
    al_default: "Standard", al_left: "Links", al_center: "Zentriert", al_right: "Rechts", f_default: "Standard (wie Karte)",
    id_default: "Standard (wie Karte)", pk_default: "Standard (wie Karte)", cs_auto: "Automatisch (aus Paket)", ss_auto: "Automatisch (aus Paket)", id_auto: "Automatisch (aus Paket)",
    e_pack: "Symbol-Paket", e_scheme: "Hell / Dunkel", sc_auto: "Automatisch (wie Dashboard)", sc_light: "Hell", sc_dark: "Dunkel",
    pk_classic: "Klassisch (bunt)", pk_gradient: "Glanz (Verläufe)", pk_flat: "Flach (modern)", pk_line: "Linie (Umriss)", pk_glyph: "Glyphen (einfarbig, kräftig)", e_forecast_count: "Anzahl Einträge", e_hourly_step: "Stundenschritt",
    e_show_current: "Aktuelle Werte", e_show_attributes: "Zusatzwerte", e_show_forecast: "Vorhersage", e_show_quality: "Datenquelle/Qualität",
    e_show_toggle: "Umschalter Stündlich/Täglich", e_show_sun_arc: "Sonnenbogen (Auf-/Untergang)",
    e_attributes: "Zusatzwerte wählen", e_forecast_rows: "Zeilen unter der Vorhersage", e_irradiance_entity: "Strahlungs-Sensor (optional)",
    e_attr_style: "Darstellung der Zusatzwerte", e_attr_position: "Position der Zusatzwerte", e_attr_columns: "Spalten Zusatzwerte (0 = automatisch)",
    e_background: "Hintergrund", e_cloud_style: "Wolkenmuster", e_sun_style: "Sonnenmuster", e_icon_design: "Symbol-Design",
    e_clouds: "Wolken im Hintergrund", e_sun_bg: "Sonne/Mond im Hintergrund", e_cloud_opacity: "Deckkraft Hintergrund-Wolken", e_animations: "Animationen",
    e_accent_color: "Akzentfarbe (Temperatur)", e_rain_color: "Farbe Regen",
    e_font: "Schriftart", e_font_scale: "Schriftgröße", e_spacing: "Abstände", e_radius: "Eckenradius (px)", e_icon_size: "Symbolgröße oben (px)",
    e_forecast_icon_size: "Symbolgröße Vorhersage (px, 0 = automatisch)", e_temp_scale: "Größe der Temperatur", e_chart_height: "Höhe des Diagramms (px)",
    bg_theme: "Wie Dashboard-Thema", bg_sky: "Himmel (nach Wetter)",
    f_ha: "Wie Home Assistant", f_system: "System", f_rounded: "Rund", f_serif: "Serif", f_mono: "Monospace", f_condensed: "Schmal",
    s_tight: "Eng", s_normal: "Normal", s_airy: "Luftig",
    cs_puffy: "Rund & weich", cs_fluffy: "Quellwolke", cs_flat: "Flach (Schichten)", cs_wisps: "Schleier (Streifen)",
    ss_rays: "Strahlen (8)", ss_burst: "Strahlenkranz (12)", ss_glow: "Glühen (ohne Strahlen)", ss_rings: "Ringe", ss_disc: "Nur Scheibe",
    id_color: "Farbig", id_outline: "Linien (Umriss)", id_mono: "Einfarbig",
    an_off: "Aus", an_subtle: "Dezent", an_normal: "Normal", an_lively: "Lebhaft",
    ap_auto: "Automatisch", ap_side: "Neben dem Wert", ap_below: "Darunter (volle Breite)",
    as_list: "Liste (Name links, Wert rechts)", as_stacked: "Gestapelt (Name über Wert)", as_chips: "Kapseln",
    ed_tab_wizard: "Assistent",
    ed_tab_view: "Ansicht",
    ed_tab_values: "Werte",
    ed_tab_design: "Design",
    ed_tab_fine: "Feinschliff",
    ed_tab_std: "Standard",
    ed_step: "Schritt {n} von {m}",
    ed_back: "Zurück",
    ed_next: "Weiter",
    ed_start: "Los geht’s",
    ed_finish: "Fertig",
    ed_w0_t: "Willkommen",
    ed_w0_p1: "Diese Karte zeigt deine eigene Wetterstation zusammen mit Online-Vorhersagen.",
    ed_w0_p2: "Wo deine Station misst, gilt dein Messwert. Fehlt ein Wert, springt die Prognose ein.",
    ed_w0_p3: "In wenigen Schritten stellst du ein, was du sehen willst. Alles lässt sich später ändern.",
    ed_w0_steps: "Die Schritte: Quelle · Ansicht · Werte · Design",
    ed_s_source: "Quelle",
    ed_s_view: "Ansicht",
    ed_s_values: "Werte",
    ed_s_design: "Design",
    ed_s_done: "Fertig",
    ed_i_source: "Wähle die Wetter-Entität von Weather Fusion und lege fest, was die Karte zeigt: nur deine Station, beides oder nur die Online-Prognose.",
    ed_i_view: "Wähle das Layout und ob die Vorhersage stündlich oder täglich startet.",
    ed_i_values: "Wähle, wie viele Zusatzwerte die Karte zeigt. Die genaue Auswahl findest du später im Reiter „Werte“.",
    ed_i_design: "Wähle ein Symbol-Paket und ob die Karte hell, dunkel oder wie dein Dashboard aussieht.",
    ed_i_done: "Fertig. Die Karte ist eingerichtet. Alles Weitere findest du in den Reitern oben.",
    ed_i_fine: "Schrift, Größe und Farbe für alles gemeinsam oder für jedes Element einzeln.",
    ed_h_source: "Datenquelle",
    ed_h_layout: "Layout",
    ed_h_forecast: "Vorhersage",
    ed_h_presets: "Schnellauswahl",
    ed_h_show: "Bereiche ein-/ausblenden",
    ed_h_valuelist: "Einzelne Werte",
    ed_h_pack: "Symbol-Paket (oben hell, darunter dunkel)",
    ed_h_scheme: "Hell oder Dunkel",
    ed_h_cloud: "Wolken-Form",
    ed_h_sun: "Sonnen-Form",
    ed_h_icondesign: "Linienart der Symbole",
    ed_h_more: "Weitere Design-Optionen",
    ed_h_sizes: "Größen & Schrift",
    ed_h_elements: "Einzelne Elemente",
    ed_h_reset: "Zurücksetzen",
    ed_h_mine: "Mein Standard",
    ed_lyd_chart: "Temperaturverlauf und Regenbalken",
    ed_lyd_compact: "Platzsparend, Werte in Zeilen",
    ed_lyd_tiles: "Kacheln mit Wind, Luftdruck, UV",
    ed_lyd_minimal: "Nur Temperatur und Symbol",
    ed_md_station: "Nur gemessene Werte",
    ed_md_both: "Station und Prognose verrechnet",
    ed_md_online: "Nur Online-Prognose",
    ed_pr_few: "Wenig",
    ed_pr_standard: "Standard",
    ed_pr_many: "Viel",
    ed_pr_all: "Alles",
    ed_n_values: "{n} Werte",
    ed_pr_custom: "Eigene Auswahl: {n} Werte. Die genaue Liste änderst du im Reiter „Werte“.",
    ed_pr_hint: "Die genaue Liste änderst du jederzeit im Reiter „Werte“.",
    ed_pr_hint_tab: "Darunter wählst du einzelne Werte selbst aus.",
    ed_pr_custom_tab: "Eigene Auswahl: {n} Werte. Die Liste änderst du darunter.",
    ed_st_none: "Noch keine Wetter-Entität gewählt, oder sie ist nicht verfügbar.",
    ed_st_foreign: "Das ist keine Weather-Fusion-Entität. Die Karte zeigt dann nur deren Werte, ohne Regler.",
    ed_st_ok: "Datenquelle: {q}",
    ed_st_station: "{n} Werte kommen von deiner Station",
    ed_st_prov: "{n} Online-Anbieter aktiv",
    ed_st_best: "Bester Anbieter: {p}",
    ed_st_open: "Station und Anbieter ändern …",
    ed_st_hint: "Station und Online-Anbieter stellst du in der Integration ein: Einstellungen → Geräte & Dienste → Weather Fusion → Konfigurieren.",
    ed_sum_source: "Quelle",
    ed_sum_layout: "Layout",
    ed_sum_view: "Start-Ansicht",
    ed_sum_values: "Zusatzwerte",
    ed_sum_pack: "Symbole",
    ed_sum_scheme: "Darstellung",
    ed_std_intro: "Hier setzt du die Karte zurück oder speicherst deine Einstellungen als eigenen Standard. Neue Karten starten dann mit deinem Standard.",
    ed_std_factory_note: "Werkseinstellung heißt: die Voreinstellungen von Weather Fusion. Die gewählte Wetter-Entität bleibt erhalten.",
    ed_std_reset_all: "Alles auf Werkseinstellung zurücksetzen",
    ed_std_reset_el: "Nur „Einzelne Elemente“ zurücksetzen",
    ed_std_sure: "Wirklich zurücksetzen? Die Einstellungen dieser Karte gehen verloren.",
    ed_std_yes: "Ja, zurücksetzen",
    ed_std_no: "Abbrechen",
    ed_std_save: "Aktuelle Einstellungen als meinen Standard speichern",
    ed_std_load: "Meinen Standard auf diese Karte anwenden",
    ed_std_del: "Meinen Standard löschen",
    ed_std_have: "Ein eigener Standard ist gespeichert.",
    ed_std_none: "Noch kein eigener Standard gespeichert.",
    ed_std_saved: "Gespeichert. Gilt auf allen Geräten und für neue Karten.",
    ed_std_saved_local: "Nur in diesem Browser gespeichert, der Server war nicht erreichbar.",
    ed_std_loaded: "Standard angewendet.",
    ed_std_deleted: "Eigener Standard gelöscht.",
    ed_std_done_reset: "Zurückgesetzt.",
  },
  en: {
    hourly: "Hourly", daily: "Daily", today: "Today", no_data: "No data", no_entity: "Please choose a weather entity",
    no_fc: "No forecast available", no_hist: "No station data yet – the history fills up hourly",
    q_full: "Station + forecast", q_degraded: "Degraded", q_providers_only: "Forecast only (station missing)",
    q_station_only: "Station only (forecast missing)", q_unavailable: "No data", from_station: "Station", from_forecast: "Forecast", cond_src_station: "Icon: measured", cond_src_forecast: "Icon: forecast",
    loading: "Loading forecast …", feels: "Feels like", online: "Online", gust: "Gusts",
    humidity: "Humidity", pressure: "Pressure", wind: "Wind", wind_gust: "Gusts", cloud_coverage: "Cloud cover", dew_point: "Dew point",
    apparent_temperature: "Feels like", visibility: "Visibility", uv_index: "UV index", precip_prob: "Rain chance", rain_rate: "Rain rate",
    rain_last_24h: "Rain last 24 h", rain_next_24h: "Rain next 24 h", irradiance: "Irradiance", temp_range: "High / Low",
    sunrise: "Sunrise", sunset: "Sunset", daylight_hours: "Daylight", moon_phase: "Moon", trend: "24 h trend", sun: "Sun",
    wind_bearing: "Wind direction", pressure_trend: "Pressure trend 3 h", temp_trend: "Temperature trend 1 h", sun_next: "Next sun event", last_update: "Updated",
    steady: "steady", in_: "in",
    uv_0: "low", uv_1: "moderate", uv_2: "high", uv_3: "very high", uv_4: "extreme",
    moon_new_moon: "New moon", moon_waxing_crescent: "Waxing crescent", moon_first_quarter: "First quarter", moon_waxing_gibbous: "Waxing gibbous",
    moon_full_moon: "Full moon", moon_waning_gibbous: "Waning gibbous", moon_last_quarter: "Last quarter", moon_waning_crescent: "Waning crescent",
    mode_station: "Own station", mode_both: "Both", mode_online: "Online forecast", src_label: "Data source",
    lg_fused: "Station + forecast", lg_online: "Online", lg_station: "Station (measured)",
    layout_chart: "Chart", layout_compact: "Compact", layout_tiles: "Tiles (dashboard)", layout_minimal: "Minimal",
    sec_show: "Display & values", sec_design: "Design (clouds, sun, icons)", sec_sizes: "Sizes & font",
    e_entity: "Weather entity", e_layout: "Layout", e_source_mode: "Data source (initial)", e_show_source_slider: "Show Station/Both/Online slider",
    e_forecast_type: "Initial view", e_daily_label: "Daily forecast labels", dl_weekday: "Weekday (Mon)", dl_date: "Date (12/14)", dl_both: "Weekday + date",
    sec_source: "Data source & forecast", sec_elements: "Single elements (font, size, colour, position)",
    el_hint: "Pick an element and style it on its own. Position: lower number = further forward (0 = default; sections: slider 10, header 20, sun arc 30, switch 40, forecast 50, footer 60).",
    elg_head: "Current values", elg_values: "Extra values", elg_forecast: "Forecast", elg_controls: "Controls & legend", elg_sections: "Sections", elg_single: "Single value",
    el_icon: "Weather icon (large)", el_temp: "Temperature (large)", el_cond: "Weather text", el_online_temp: "Online comparison in header", el_now: "Header block (icon + temperature)",
    el_attrs: "Extra values block", el_attr_label: "Extra values: label", el_attr_value: "Extra values: value", el_attr_sub: "Extra values: online comparison / subtitle",
    el_fc_label: "Forecast: time / day", el_fc_icon: "Forecast: icons", el_fc_temp: "Forecast: temperature", el_fc_low: "Forecast: low",
    el_fc_precip: "Forecast: precipitation", el_fc_rows: "Forecast: extra rows", el_chart: "Chart",
    el_toggle: "Hourly/daily switch", el_legend: "Legend", el_sun_times: "Sun arc: times",
    el_s_slider: "Section: source slider", el_s_head: "Section: current values", el_s_sunarc: "Section: sun arc", el_s_ctl: "Section: switch/legend",
    el_s_forecast: "Section: forecast", el_s_footer: "Section: footer",
    p_element: "Element", p_show: "Show", p_size: "Size (factor)", p_font: "Font", p_weight: "Font weight", p_color: "Colour (e.g. #ff0000)",
    p_align: "Alignment", p_caps: "UPPERCASE", p_order: "Position (0 = default, lower = further forward)", p_pack: "Icon pack", p_design: "Icon style",
    p_reset: "Reset this element to default",
    w_default: "Default", w_light: "Light", w_normal: "Normal", w_medium: "Medium", w_bold: "Bold",
    al_default: "Default", al_left: "Left", al_center: "Centre", al_right: "Right", f_default: "Default (as card)",
    id_default: "Default (as card)", pk_default: "Default (as card)", cs_auto: "Automatic (from pack)", ss_auto: "Automatic (from pack)", id_auto: "Automatic (from pack)",
    e_pack: "Icon pack", e_scheme: "Light / dark", sc_auto: "Automatic (like dashboard)", sc_light: "Light", sc_dark: "Dark",
    pk_classic: "Classic (colourful)", pk_gradient: "Gloss (gradients)", pk_flat: "Flat (modern)", pk_line: "Line (outline)", pk_glyph: "Glyphs (single colour, bold)", e_forecast_count: "Number of entries", e_hourly_step: "Hour step",
    e_show_current: "Current values", e_show_attributes: "Extra values", e_show_forecast: "Forecast", e_show_quality: "Data source/quality",
    e_show_toggle: "Hourly/Daily switch", e_show_sun_arc: "Sun arc (sunrise/sunset)",
    e_attributes: "Choose extra values", e_forecast_rows: "Rows below the forecast", e_irradiance_entity: "Irradiance sensor (optional)",
    e_attr_style: "Style of extra values", e_attr_position: "Position of extra values", e_attr_columns: "Columns for extra values (0 = auto)",
    e_background: "Background", e_cloud_style: "Cloud pattern", e_sun_style: "Sun pattern", e_icon_design: "Icon design",
    e_clouds: "Clouds in background", e_sun_bg: "Sun/moon in background", e_cloud_opacity: "Background cloud opacity", e_animations: "Animations",
    e_accent_color: "Accent colour (temperature)", e_rain_color: "Rain colour",
    e_font: "Font", e_font_scale: "Font size", e_spacing: "Spacing", e_radius: "Corner radius (px)", e_icon_size: "Top icon size (px)",
    e_forecast_icon_size: "Forecast icon size (px, 0 = auto)", e_temp_scale: "Temperature size", e_chart_height: "Chart height (px)",
    bg_theme: "Like dashboard theme", bg_sky: "Sky (by weather)",
    f_ha: "Like Home Assistant", f_system: "System", f_rounded: "Rounded", f_serif: "Serif", f_mono: "Monospace", f_condensed: "Condensed",
    s_tight: "Tight", s_normal: "Normal", s_airy: "Airy",
    cs_puffy: "Round & soft", cs_fluffy: "Cumulus", cs_flat: "Flat (layers)", cs_wisps: "Wisps (streaks)",
    ss_rays: "Rays (8)", ss_burst: "Starburst (12)", ss_glow: "Glow (no rays)", ss_rings: "Rings", ss_disc: "Disc only",
    id_color: "Colour", id_outline: "Lines (outline)", id_mono: "Single colour",
    an_off: "Off", an_subtle: "Subtle", an_normal: "Normal", an_lively: "Lively",
    ap_auto: "Automatic", ap_side: "Beside the temperature", ap_below: "Below (full width)",
    as_list: "List (name left, value right)", as_stacked: "Stacked (name over value)", as_chips: "Chips",
    ed_tab_wizard: "Assistant",
    ed_tab_view: "View",
    ed_tab_values: "Values",
    ed_tab_design: "Design",
    ed_tab_fine: "Fine-tuning",
    ed_tab_std: "Defaults",
    ed_step: "Step {n} of {m}",
    ed_back: "Back",
    ed_next: "Next",
    ed_start: "Let’s go",
    ed_finish: "Done",
    ed_w0_t: "Welcome",
    ed_w0_p1: "This card shows your own weather station together with online forecasts.",
    ed_w0_p2: "Where your station measures, your reading counts. If a value is missing, the forecast fills in.",
    ed_w0_p3: "A few steps set up what you want to see. You can change everything later.",
    ed_w0_steps: "The steps: Source · View · Values · Design",
    ed_s_source: "Source",
    ed_s_view: "View",
    ed_s_values: "Values",
    ed_s_design: "Design",
    ed_s_done: "Done",
    ed_i_source: "Pick the Weather Fusion entity and choose what the card shows: only your station, both, or only the online forecast.",
    ed_i_view: "Pick the layout and whether the forecast starts hourly or daily.",
    ed_i_values: "Choose how many extra values the card shows. The exact selection is in the “Values” tab later.",
    ed_i_design: "Pick an icon pack and whether the card is light, dark or follows your dashboard.",
    ed_i_done: "Done. The card is set up. Everything else is in the tabs above.",
    ed_i_fine: "Font, size and colour for everything, or for each element on its own.",
    ed_h_source: "Data source",
    ed_h_layout: "Layout",
    ed_h_forecast: "Forecast",
    ed_h_presets: "Quick choice",
    ed_h_show: "Show / hide sections",
    ed_h_valuelist: "Single values",
    ed_h_pack: "Icon pack (light on top, dark below)",
    ed_h_scheme: "Light or dark",
    ed_h_cloud: "Cloud shape",
    ed_h_sun: "Sun shape",
    ed_h_icondesign: "Line style of the icons",
    ed_h_more: "More design options",
    ed_h_sizes: "Sizes & font",
    ed_h_elements: "Single elements",
    ed_h_reset: "Reset",
    ed_h_mine: "My default",
    ed_lyd_chart: "Temperature curve and rain bars",
    ed_lyd_compact: "Space-saving, values in rows",
    ed_lyd_tiles: "Tiles with wind, pressure, UV",
    ed_lyd_minimal: "Temperature and icon only",
    ed_md_station: "Measured values only",
    ed_md_both: "Station and forecast merged",
    ed_md_online: "Online forecast only",
    ed_pr_few: "Few",
    ed_pr_standard: "Standard",
    ed_pr_many: "Many",
    ed_pr_all: "All",
    ed_n_values: "{n} values",
    ed_pr_custom: "Own selection: {n} values. Change the exact list in the “Values” tab.",
    ed_pr_hint: "You can change the exact list any time in the “Values” tab.",
    ed_pr_hint_tab: "Below you pick single values yourself.",
    ed_pr_custom_tab: "Own selection: {n} values. Change the list below.",
    ed_st_none: "No weather entity chosen yet, or it is unavailable.",
    ed_st_foreign: "This is not a Weather Fusion entity. The card then shows its values only, without the slider.",
    ed_st_ok: "Data source: {q}",
    ed_st_station: "{n} values come from your station",
    ed_st_prov: "{n} online providers active",
    ed_st_best: "Best provider: {p}",
    ed_st_open: "Change station and providers …",
    ed_st_hint: "Station and online providers are set in the integration: Settings → Devices & services → Weather Fusion → Configure.",
    ed_sum_source: "Source",
    ed_sum_layout: "Layout",
    ed_sum_view: "Start view",
    ed_sum_values: "Extra values",
    ed_sum_pack: "Icons",
    ed_sum_scheme: "Appearance",
    ed_std_intro: "Reset the card here or save your settings as your own default. New cards then start with your default.",
    ed_std_factory_note: "Factory settings are the presets of Weather Fusion. The chosen weather entity is kept.",
    ed_std_reset_all: "Reset everything to factory settings",
    ed_std_reset_el: "Reset only “Single elements”",
    ed_std_sure: "Really reset? This card’s settings will be lost.",
    ed_std_yes: "Yes, reset",
    ed_std_no: "Cancel",
    ed_std_save: "Save current settings as my default",
    ed_std_load: "Apply my default to this card",
    ed_std_del: "Delete my default",
    ed_std_have: "An own default is saved.",
    ed_std_none: "No own default saved yet.",
    ed_std_saved: "Saved. Applies on all devices and to new cards.",
    ed_std_saved_local: "Saved in this browser only, the server could not be reached.",
    ed_std_loaded: "Default applied.",
    ed_std_deleted: "Own default deleted.",
    ed_std_done_reset: "Reset.",
  },
};
const WF_COND = {
  de: { sunny: "Sonnig", "clear-night": "Klar", partlycloudy: "Teilweise bewölkt", cloudy: "Bewölkt", rainy: "Regen", pouring: "Starkregen",
        snowy: "Schnee", "snowy-rainy": "Schneeregen", fog: "Nebel", lightning: "Gewitter", "lightning-rainy": "Gewitter mit Regen",
        hail: "Hagel", windy: "Windig", "windy-variant": "Windig", exceptional: "Außergewöhnlich" },
  en: { sunny: "Sunny", "clear-night": "Clear", partlycloudy: "Partly cloudy", cloudy: "Cloudy", rainy: "Rain", pouring: "Pouring",
        snowy: "Snow", "snowy-rainy": "Sleet", fog: "Fog", lightning: "Thunderstorm", "lightning-rainy": "Thunderstorm with rain",
        hail: "Hail", windy: "Windy", "windy-variant": "Windy", exceptional: "Exceptional" },
};
const WF_FONTS = {
  ha: "inherit",
  system: "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif",
  rounded: "ui-rounded, 'SF Pro Rounded', 'Varela Round', 'Nunito', system-ui, sans-serif",
  serif: "Georgia, 'Times New Roman', serif",
  mono: "ui-monospace, 'SF Mono', Menlo, Consolas, monospace",
  condensed: "'Arial Narrow', 'Roboto Condensed', 'Helvetica Neue', Arial, sans-serif",
};
const WF_GAP = { tight: 6, normal: 12, airy: 20 };
// Alle wählbaren Zusatzwerte (Reihenfolge = Anzeigereihenfolge)
const WF_ATTRS = ["apparent_temperature", "humidity", "dew_point", "pressure", "wind", "wind_gust", "cloud_coverage", "visibility", "uv_index",
  "precip_prob", "rain_rate", "rain_last_24h", "rain_next_24h", "irradiance", "temp_range", "sunrise", "sunset", "daylight_hours", "moon_phase",
  "wind_bearing", "pressure_trend", "temp_trend", "sun_next", "last_update"];
// Zeilen unter der Vorhersage (je Zeitschritt)
const WF_FC_ROWS = ["wind", "precip_prob", "humidity", "uv_index", "cloud_coverage", "pressure", "dew_point"];
/* Einzeln einstellbare Elemente.
 * g = Gruppe im Editor · k = Art (text | icon | box) · sel = CSS-Selektoren (HTML) · svg = Selektoren innerhalb der Diagramm-SVG
 * flex = Ausrichtung wirkt per justify-content · Standardreihenfolge der Bereiche siehe .s-* im Stylesheet */
const WF_ELEMENTS = {
  icon: { g: "head", k: "icon", sel: ".wf-main-icon", ord: true },
  temp: { g: "head", k: "text", sel: ".temp" },
  cond: { g: "head", k: "text", sel: ".cond" },
  online_temp: { g: "head", k: "text", sel: ".now .sub, .big .sub" },
  now: { g: "head", k: "box", sel: ".now", ord: true, flex: true },
  attrs: { g: "values", k: "box", sel: ".attrs", ord: true },
  attr_label: { g: "values", k: "text", sel: ".attrs .k, .tile .k" },
  attr_value: { g: "values", k: "text", sel: ".attrs .v, .tile .v" },
  attr_sub: { g: "values", k: "text", sel: ".attrs .cmp, .tile .sub, .tile .cmp" },
  fc_label: { g: "forecast", k: "text", sel: ".col .lbl", ord: true },
  fc_icon: { g: "forecast", k: "icon", sel: ".wf-fc-icon", ord: true },
  fc_temp: { g: "forecast", k: "text", sel: ".col .hi", svg: "text.fct", ord: true },
  fc_low: { g: "forecast", k: "text", sel: ".col .lo", svg: "text.fcl", ord: true },
  fc_precip: { g: "forecast", k: "text", sel: ".col .pr", ord: true },
  fc_rows: { g: "forecast", k: "text", sel: ".rowt, .cols .col.sub, .ex", ord: true },
  chart: { g: "forecast", k: "box", sel: "svg.chart" },
  toggle: { g: "controls", k: "text", sel: ".chips" },
  legend: { g: "controls", k: "text", sel: ".lg" },
  sun_times: { g: "controls", k: "text", sel: ".sunt" },
  s_slider: { g: "sections", k: "box", sel: ".s-slider", ord: true },
  s_head: { g: "sections", k: "box", sel: ".s-head", ord: true },
  s_sunarc: { g: "sections", k: "box", sel: ".s-sunarc", ord: true, flex: true },
  s_ctl: { g: "sections", k: "box", sel: ".s-ctl", ord: true },
  s_forecast: { g: "sections", k: "box", sel: ".s-forecast", ord: true },
  s_footer: { g: "sections", k: "box", sel: ".s-footer", ord: true },
};
const WF_EL_GROUPS = ["head", "values", "forecast", "controls", "sections"];
const WF_EL_PROPS = {
  text: ["show", "size", "font", "weight", "color", "align", "caps", "order"],
  icon: ["show", "size", "pack", "design", "order"],
  box: ["show", "size", "font", "color", "align", "order"],
};
const WF_WEIGHTS = { light: 300, normal: 400, medium: 500, bold: 700 };
const wfValSel = (k) => `.attrs .a[data-k="${k}"], .tile[data-k="${k}"]`;
const WF_CLOUD_STYLES = ["puffy", "fluffy", "flat", "wisps"];
const WF_SUN_STYLES = ["rays", "burst", "glow", "rings", "disc"];
const WF_ICON_DESIGNS = ["color", "outline", "mono"];
const WF_ANIM = ["off", "subtle", "normal", "lively"];
const WF_DEFAULTS = {
  layout: "chart", source_mode: "both", show_source_slider: true,
  forecast_type: "hourly", daily_label: "both", forecast_count: 8, hourly_step: 3,
  show_current: true, show_attributes: true, show_forecast: true, show_quality: true, show_toggle: true, show_sun_arc: false,
  attributes: ["humidity", "pressure", "wind", "wind_gust", "dew_point", "uv_index", "sunrise", "sunset", "rain_next_24h"],
  forecast_rows: ["wind"],
  attr_style: "list", attr_position: "auto", attr_columns: 0,
  elements: {},
  background: "theme", clouds: false, sun_bg: false, cloud_opacity: 0.5, animations: "normal",
  pack: "classic", scheme: "auto", cloud_style: "auto", sun_style: "auto", icon_design: "auto",
  font: "ha", font_scale: 1, spacing: "normal", radius: 12, icon_size: 56, forecast_icon_size: 0, temp_scale: 1, chart_height: 118,
  accent_color: "#f59e0b", rain_color: "#4d9ef5",
};
// Abbildung Kartenwert -> Attribut der Wetter-Entität / Schlüssel in `sources`
const WF_MAP = {
  temperature: { a: "temperature", s: "temperature" },
  humidity: { a: "humidity", s: "humidity" },
  pressure: { a: "pressure", s: "pressure" },
  wind: { a: "wind_speed", s: "wind_speed" },
  wind_gust: { a: "wind_gust_speed", s: "wind_gust" },
  wind_bearing: { a: "wind_bearing", s: "wind_bearing" },
  cloud_coverage: { a: "cloud_coverage", s: "cloud_cover" },
  dew_point: { a: "dew_point", s: "dew_point" },
  apparent_temperature: { a: "apparent_temperature", s: "apparent_temperature" },
  uv_index: { a: "uv_index", s: "uv_index" },
  visibility: { a: "visibility", s: "visibility" },
  irradiance: { a: "irradiance", s: "radiation", stOnly: true },
  rain_last_24h: { a: "rain_last_24h", s: "rain_24h", stOnly: true },
  rain_rate: { a: "rain_rate", s: null, stOnly: true },
};
const WF_UV_COL = ["#3fae49", "#f5c400", "#f57c00", "#e53935", "#8e24aa"];
const wfUvCat = (v) => (v < 3 ? 0 : v < 6 ? 1 : v < 8 ? 2 : v < 11 ? 3 : 4);

/* ------------------------------------------------------------- Hilfsfunktionen */
const wfEsc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const wfNum = (v) => (v === null || v === undefined || v === "" || isNaN(Number(v)) ? null : Number(v));
const wfAnimLevel = (a) => (a === true ? 2 : a === false || a === undefined || a === null ? 0 : Math.max(0, WF_ANIM.indexOf(a)));

function wfSunElevation(lat, lon, d) {
  const rad = Math.PI / 180;
  const start = Date.UTC(d.getUTCFullYear(), 0, 0);
  const doy = Math.floor((d.getTime() - start) / 86400000);
  const hours = d.getUTCHours() + d.getUTCMinutes() / 60;
  const g = (2 * Math.PI / 365) * (doy - 1 + (hours - 12) / 24);
  const eq = 229.18 * (0.000075 + 0.001868 * Math.cos(g) - 0.032077 * Math.sin(g) - 0.014615 * Math.cos(2 * g) - 0.040849 * Math.sin(2 * g));
  const decl = 0.006918 - 0.399912 * Math.cos(g) + 0.070257 * Math.sin(g) - 0.006758 * Math.cos(2 * g) + 0.000907 * Math.sin(2 * g) - 0.002697 * Math.cos(3 * g) + 0.00148 * Math.sin(3 * g);
  const tst = (hours * 60 + eq + 4 * lon + 1440) % 1440;
  const ha = (tst / 4 - 180) * rad;
  const cz = Math.sin(lat * rad) * Math.sin(decl) + Math.cos(lat * rad) * Math.cos(decl) * Math.cos(ha);
  return 90 - Math.acos(Math.max(-1, Math.min(1, cz))) / rad;
}

/* ----------------------------------------------------------------- Symbole */
// Wolkenformen als Primitive (g = Aufweitung, wird für Umriss-Maske gebraucht)
function wfCloudPrims(style, g = 0) {
  const c = (cx, cy, r) => `<circle cx="${cx}" cy="${cy}" r="${r + g}" stroke="none"/>`;
  const r = (x, y, w, h, rx) => `<rect x="${x - g}" y="${y - g}" width="${w + 2 * g}" height="${h + 2 * g}" rx="${rx + g}" stroke="none"/>`;
  const l = (x1, y1, x2, y2) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" fill="none" stroke-width="${7 + 2 * g}" stroke-linecap="round"/>`;
  switch (style) {
    case "fluffy": return c(17, 32, 7.5) + c(24, 25, 9) + c(34, 20, 10.5) + c(44, 26, 9.5) + c(49, 33, 6.5) + r(14, 29, 35, 12, 6);
    case "flat": return r(9, 30, 44, 11, 5.5) + r(18, 21, 26, 15, 7.5);
    case "wisps": return l(19, 19, 41, 19) + l(12, 28, 50, 28) + l(21, 37, 45, 37);
    default: return c(20, 30, 10) + c(32, 24, 13) + c(44, 31, 9) + r(18, 30, 26, 11, 5.5);
  }
}

/* ------------------------------------------------------------ Symbol-Pakete
 * Jedes Paket hat eigene Formen (Regentropfen, Flocken, Blitz, Nebel, Wind) und je eine Farbpalette für Hell und Dunkel.
 * Wolken-/Sonnenmuster und Symbol-Stil (Farbe/Umriss/einfarbig) sind Voreinstellungen des Pakets und einzeln überschreibbar. */
const WF_PACK_IDS = ["classic", "gradient", "flat", "line", "glyph"];
const WF_PACKS = {
  classic: {
    cloud: "puffy", sun: "rays", design: "color", drop: "line", flake: "dot", bolt: "sharp", fog: "lines", wind: "curl", grad: false,
    pal: {
      light: { c1: "#d5dbe3", c2: "#aab4c0", c3: "#7b8794", o1: "#93a1b3", o2: "#7b8794", o3: "#5b6673", sun: "#fbbf24", ray: "#f5b301", moon: "#b9c5d8", drop: "#4d9ef5", flake: "#9db9d8", bolt: "#fbbf24", fog: "#9aa5b1", hail: "#9cc4ea" },
      dark: { c1: "#e3e9f1", c2: "#b6c1cf", c3: "#8996a7", o1: "#aab6c6", o2: "#c6cfdb", o3: "#e0e5ed", sun: "#fbbf24", ray: "#f5b301", moon: "#cdd8ea", drop: "#6cb4ff", flake: "#dbe8f6", bolt: "#fcd34d", fog: "#aeb8c4", hail: "#d6e9fb" },
    },
  },
  gradient: {
    cloud: "fluffy", sun: "glow", design: "color", drop: "tear", flake: "star", bolt: "round", fog: "wave", wind: "curl", grad: true,
    pal: {
      light: { c1: "#cfdcec", c2: "#9db2cb", c3: "#6b829f", o1: "#7f95b0", o2: "#667c98", o3: "#4a607c", sun: "#ffb300", ray: "#ff9800", moon: "#aab9d4", drop: "#2f8cff", flake: "#6ea6e3", bolt: "#ffb300", fog: "#8fa3ba", hail: "#8fc2f0" },
      dark: { c1: "#e8f0fb", c2: "#b4c8e2", c3: "#7f97b6", o1: "#a9bdd6", o2: "#c3d3e6", o3: "#e1eaf5", sun: "#ffc933", ray: "#ffab1a", moon: "#c5d3ec", drop: "#5fb0ff", flake: "#cfe5fb", bolt: "#ffd23f", fog: "#a3b6cc", hail: "#bfe0fb" },
    },
  },
  flat: {
    cloud: "flat", sun: "rings", design: "color", drop: "bar", flake: "square", bolt: "flat", fog: "bars", wind: "bars", grad: false,
    pal: {
      light: { c1: "#cfd8dc", c2: "#b0bec5", c3: "#78909c", o1: "#90a4ae", o2: "#78909c", o3: "#546e7a", sun: "#ffc107", ray: "#ffb300", moon: "#b0bec5", drop: "#29b6f6", flake: "#29b6f6", bolt: "#ffca28", fog: "#90a4ae", hail: "#4fc3f7" },
      dark: { c1: "#eceff1", c2: "#cfd8dc", c3: "#90a4ae", o1: "#b0bec5", o2: "#cfd8dc", o3: "#eceff1", sun: "#ffd54f", ray: "#ffca28", moon: "#cfd8dc", drop: "#4fc3f7", flake: "#81d4fa", bolt: "#ffd54f", fog: "#b0bec5", hail: "#b3e5fc" },
    },
  },
  line: {
    cloud: "puffy", sun: "burst", design: "outline", drop: "dash", flake: "asterisk", bolt: "outline", fog: "thin", wind: "thin", grad: false,
    pal: {
      light: { c1: "#cdd6e0", c2: "#a3b0c0", c3: "#76859a", o1: "#7e8da1", o2: "#64748b", o3: "#475569", sun: "#f59e0b", ray: "#f59e0b", moon: "#64748b", drop: "#2f7be5", flake: "#3b82f6", bolt: "#e08a00", fog: "#7e8da1", hail: "#3b82f6" },
      dark: { c1: "#dbe3ec", c2: "#b3c0cf", c3: "#8a99ad", o1: "#b4c1d1", o2: "#d0d9e4", o3: "#eaeff5", sun: "#fbbf24", ray: "#fbbf24", moon: "#cbd5e1", drop: "#60a5fa", flake: "#93c5fd", bolt: "#fbbf24", fog: "#b4c1d1", hail: "#93c5fd" },
    },
  },
  glyph: {
    cloud: "flat", sun: "rays", design: "mono", drop: "tear", flake: "asterisk", bolt: "sharp", fog: "bars", wind: "bars", grad: false,
    pal: {
      light: { c1: "#cdd6e0", c2: "#a3b0c0", c3: "#76859a", o1: "#7e8da1", o2: "#64748b", o3: "#475569", sun: "#f59e0b", ray: "#f59e0b", moon: "#64748b", drop: "#2f7be5", flake: "#3b82f6", bolt: "#f59e0b", fog: "#7e8da1", hail: "#3b82f6" },
      dark: { c1: "#dbe3ec", c2: "#b3c0cf", c3: "#8a99ad", o1: "#b4c1d1", o2: "#d0d9e4", o3: "#eaeff5", sun: "#fbbf24", ray: "#fbbf24", moon: "#cbd5e1", drop: "#60a5fa", flake: "#93c5fd", bolt: "#fbbf24", fog: "#b4c1d1", hail: "#93c5fd" },
    },
  },
};
const wfMix = (a, b, t) => {
  const h = (x) => [1, 3, 5].map((i) => parseInt(x.slice(i, i + 2), 16));
  const A = h(a), B = h(b);
  return "#" + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, "0")).join("");
};

let wfUid = 0;
// cond: HA-Zustand · night: Nachtvariante · size: px (null = ohne Größe) · anim: 0..3
// o: { pack, scheme: "light"|"dark", cloud, sun, design ("auto" = aus dem Paket), cls }
function wfIcon(cond, night, size, anim, o) {
  o = o || {};
  const pk = WF_PACKS[o.pack] || WF_PACKS.classic, P = pk.pal[o.scheme === "dark" ? "dark" : "light"];
  const cs = WF_CLOUD_STYLES.includes(o.cloud) ? o.cloud : pk.cloud;
  const ss = WF_SUN_STYLES.includes(o.sun) ? o.sun : pk.sun;
  const dz = WF_ICON_DESIGNS.includes(o.design) ? o.design : pk.design;
  const lvl = Number(anim) || 0, a = lvl > 0 ? " wf-anim" : "", lively = lvl >= 3;
  const uid = "wf" + (wfUid++).toString(36);
  let defs = "", nid = 0;
  const MONO = "var(--wf-fg)";
  const grad = pk.grad && dz === "color";
  const TONE = { light: P.c1, grey: P.c2, dark: P.c3 };
  const TONE_OUT = { light: `var(--wf-ol-l,${P.o1})`, grey: `var(--wf-ol-m,${P.o2})`, dark: `var(--wf-ol-d,${P.o3})` };
  const TONE_MONO = { light: 0.5, grey: 0.7, dark: 0.95 };
  const toneFill = (tone) => {
    if (!grad) return TONE[tone];
    const id = `${uid}c${tone}`;
    if (!defs.includes(`id="${id}"`)) defs += `<linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="0" y1="8" x2="0" y2="42"><stop offset="0" stop-color="${wfMix(TONE[tone], "#ffffff", 0.55)}"/><stop offset="1" stop-color="${TONE[tone]}"/></linearGradient>`;
    return `url(#${id})`;
  };
  const paint = (tone) => dz === "mono"
    ? `style="fill:${MONO};stroke:${MONO}" opacity="${TONE_MONO[tone]}"`
    : dz === "outline" ? `fill="${TONE_OUT[tone]}" stroke="${TONE_OUT[tone]}"` : `fill="${toneFill(tone)}" stroke="${toneFill(tone)}"`;
  // Maske: schneidet das Objekt selbst aus (Umriss) und optional eine davor liegende Wolke
  const mask = (selfTr, selfPrims, front) => {
    const id = `${uid}m${nid++}`;
    const cut = front ? `<g transform="translate(${front[0]} ${front[1]}) scale(${front[2]})" fill="#000" stroke="#000">${wfCloudPrims(cs, 2.6 / front[2])}</g>` : "";
    const self = selfPrims ? `<g transform="${selfTr}" fill="#000" stroke="#000">${selfPrims}</g>` : "";
    defs += `<mask id="${id}" maskUnits="userSpaceOnUse" x="-10" y="-10" width="90" height="90"><rect x="-10" y="-10" width="90" height="90" fill="#fff"/>${self}${cut}</mask>`;
    return id;
  };
  const cloud = (x, y, s, tone, front) => {
    const tr = `translate(${x} ${y}) scale(${s})`;
    if (dz === "outline") {
      const id = mask(tr, wfCloudPrims(cs, 0), front);
      return `<g mask="url(#${id})"><g transform="${tr}" ${paint(tone)}>${wfCloudPrims(cs, 2.2 / s)}</g></g>`;
    }
    let body = `<g transform="${tr}" ${paint(tone)}>${wfCloudPrims(cs, 0)}</g>`;
    if (dz === "mono" && front) body = `<g mask="url(#${mask("", "", front)})">${body}</g>`;
    return lively ? `<g class="wf-bob wf-anim" style="animation-delay:${(-(nid++) * 1.3).toFixed(1)}s">${body}</g>` : body;
  };
  const RAY = dz === "mono" ? MONO : P.ray;
  const DISC = dz === "mono" ? MONO : P.sun;
  const sun = (cx, cy, r, front) => {
    const stroke = `stroke="${RAY}" stroke-width="3" stroke-linecap="round"`;
    const rays = (n, len) => {
      let q = "";
      for (let i = 0; i < n; i++) {
        const ang = (i * 2 * Math.PI) / n, r2 = r + len(i);
        q += `<line x1="${(cx + Math.cos(ang) * (r + 3.5)).toFixed(1)}" y1="${(cy + Math.sin(ang) * (r + 3.5)).toFixed(1)}" x2="${(cx + Math.cos(ang) * r2).toFixed(1)}" y2="${(cy + Math.sin(ang) * r2).toFixed(1)}"/>`;
      }
      return q;
    };
    const org = `style="transform-origin:${cx}px ${cy}px"`;
    let back = "", cls = "wf-sun";
    if (ss === "rays") { back = `<g ${stroke}>${rays(8, () => 8)}</g>`; cls += " wf-spin"; }
    else if (ss === "burst") { back = `<g ${stroke} stroke-width="2.4">${rays(12, (i) => (i % 2 ? 6.5 : 10))}</g>`; cls += " wf-spin"; }
    else if (ss === "glow") {
      defs += `<radialGradient id="${uid}g${nid}"><stop offset="0" style="stop-color:${DISC}" stop-opacity=".75"/><stop offset=".55" style="stop-color:${DISC}" stop-opacity=".28"/><stop offset="1" style="stop-color:${DISC}" stop-opacity="0"/></radialGradient>`;
      back = `<circle class="wf-halo${a}" ${org} cx="${cx}" cy="${cy}" r="${(r * 2.5).toFixed(1)}" fill="url(#${uid}g${nid++})"/>`;
    } else if (ss === "rings") {
      back = `<g fill="none" stroke="${RAY}"><circle class="wf-ring wf-r1${a}" ${org} cx="${cx}" cy="${cy}" r="${r + 5}" stroke-width="2.2" opacity=".6"/><circle class="wf-ring wf-r2${a}" ${org} cx="${cx}" cy="${cy}" r="${r + 10}" stroke-width="1.8" opacity=".32"/></g>`;
    }
    let discFill = DISC;
    if (grad) {
      const id = `${uid}s${nid++}`;
      defs += `<radialGradient id="${id}" cx=".4" cy=".35" r=".75"><stop offset="0" stop-color="${wfMix(P.sun, "#ffffff", 0.6)}"/><stop offset="1" stop-color="${P.ray}"/></radialGradient>`;
      discFill = `url(#${id})`;
    }
    const disc = dz === "outline" ? `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${RAY}" stroke-width="3"/>` : `<circle cx="${cx}" cy="${cy}" r="${r}" fill="${discFill}"/>`;
    const body = `<g class="${cls}${a}" ${org}>${back}</g>${disc}`;
    if (dz !== "color" && front) return `<g mask="url(#${mask("", "", front)})">${body}</g>`;
    return body;
  };
  const moon = (cx, cy, r, front) => {
    const d = `M${cx + r * 0.35} ${cy - r}a${r} ${r} 0 1 0 ${r * 0.9} ${r * 1.45}a${r * 0.85} ${r * 0.85} 0 0 1 -${r * 0.9} -${r * 1.45}z`;
    const col = dz === "mono" ? MONO : P.moon;
    const body = dz === "outline" ? `<path d="${d}" fill="none" stroke="var(--wf-ol-l,${P.o1})" stroke-width="2.6" stroke-linejoin="round"/>` : `<path d="${d}" fill="${col}"/>`;
    if (dz !== "color" && front) return `<g mask="url(#${mask("", "", front)})">${body}</g>`;
    return body;
  };
  // ---- Niederschlag & Co. (Formen je Paket)
  const xs = (n) => (n === 1 ? [32] : Array.from({ length: n }, (_, i) => 20 + i * (24 / (n - 1))));
  const DROP = dz === "mono" ? MONO : P.drop;
  let dropFill = DROP;
  if (grad) { const id = `${uid}d`; defs += `<linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${wfMix(P.drop, "#ffffff", 0.45)}"/><stop offset="1" stop-color="${P.drop}"/></linearGradient>`; dropFill = `url(#${id})`; }
  const drops = (n, long) => xs(n).map((x, i) => {
    const cls = `class="wf-drop${a}" style="animation-delay:${(i * 0.18).toFixed(2)}s"`;
    if (pk.drop === "tear") return `<path ${cls} d="M${x} 46c2.4 3 3.9 4.9 3.9 7a3.9 3.9 0 0 1-7.8 0c0-2.1 1.5-4 3.9-7z" fill="${dropFill}"/>`;
    if (pk.drop === "bar") return `<rect ${cls} x="${x - 1.8}" y="46" width="3.6" height="${long ? 11 : 8}" rx="1.8" fill="${DROP}"/>`;
    if (pk.drop === "dash") return `<line ${cls} x1="${x}" y1="46" x2="${x}" y2="${46 + (long ? 10 : 6.5)}" stroke="${DROP}" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="3.2 3.4"/>`;
    return `<line ${cls} x1="${x}" y1="46" x2="${x - 3}" y2="${46 + (long ? 11 : 7)}" stroke="${DROP}" stroke-width="3" stroke-linecap="round"/>`;
  }).join("");
  const FLAKE = dz === "mono" ? MONO : P.flake;
  const flakeStyle = dz === "outline" ? `fill="none" stroke="var(--wf-ol-l,${P.o1})" stroke-width="1.8"` : dz === "mono" ? `fill="${MONO}"` : `fill="${FLAKE}"`;
  const flakes = (n) => xs(n).map((x, i) => {
    const y = 50 + (i % 2) * 5, cls = `class="wf-flake${a}" style="animation-delay:${(i * 0.25).toFixed(2)}s"`;
    if (pk.flake === "star" || pk.flake === "asterisk") {
      const L = pk.flake === "star" ? 3.6 : 3.1, c = dz === "outline" ? `var(--wf-ol-l,${P.o1})` : FLAKE;
      const arms = [0, 60, 120].map((d) => `<line x1="${(-L * Math.cos((d * Math.PI) / 180)).toFixed(2)}" y1="${(-L * Math.sin((d * Math.PI) / 180)).toFixed(2)}" x2="${(L * Math.cos((d * Math.PI) / 180)).toFixed(2)}" y2="${(L * Math.sin((d * Math.PI) / 180)).toFixed(2)}"/>`).join("");
      return `<g ${cls} transform="translate(${x} ${y})" stroke="${c}" stroke-width="${pk.flake === "star" ? 1.5 : 1.8}" stroke-linecap="round" fill="none">${arms}</g>`;
    }
    if (pk.flake === "square") return `<rect ${cls} x="${x - 2.4}" y="${y - 2.4}" width="4.8" height="4.8" rx="1.2" ${flakeStyle}/>`;
    return `<circle ${cls} cx="${x}" cy="${y}" r="2.6" ${flakeStyle}/>`;
  }).join("");
  const BOLT = dz === "mono" ? MONO : P.bolt;
  const boltStyle = dz === "outline" || pk.bolt === "outline" ? `fill="none" stroke="${BOLT}" stroke-width="2.2" stroke-linejoin="round"` : `fill="${BOLT}"${pk.bolt === "round" ? ` stroke="${BOLT}" stroke-width="2.2" stroke-linejoin="round"` : ""}`;
  const boltPts = pk.bolt === "flat" ? "35,38 27,51 33,51 29,62 41,47 35,47 40,38" : "34,38 28,50 34,50 30,62 42,46 35,46 39,38";
  const bolt = `<polygon class="wf-bolt${a}" points="${boltPts}" ${boltStyle}/>`;
  const LINE = dz === "mono" ? MONO : P.fog;
  const fog = () => {
    if (pk.fog === "wave") return `<g fill="none" stroke="${LINE}" stroke-width="2.8" stroke-linecap="round"><path d="M10 46q5-3 10 0t10 0t10 0t10 0"/><path d="M16 53q5-3 10 0t10 0t10 0t10 0"/><path d="M10 60q5-3 10 0t10 0t10 0"/></g>`;
    if (pk.fog === "bars") return `<g fill="${LINE}"><rect x="10" y="43.5" width="42" height="5" rx="2.5"/><rect x="16" y="51" width="40" height="5" rx="2.5"/><rect x="10" y="58.5" width="34" height="5" rx="2.5"/></g>`;
    const w = pk.fog === "thin" ? 2 : 3;
    return `<g stroke="${LINE}" stroke-width="${w}" stroke-linecap="round"><line x1="12" y1="46" x2="52" y2="46"/><line x1="18" y1="53" x2="56" y2="53"/><line x1="10" y1="60" x2="46" y2="60"/></g>`;
  };
  const wind = () => {
    if (pk.wind === "bars") return `<g fill="${LINE}"><rect x="8" y="22" width="36" height="6" rx="3"/><rect x="14" y="35" width="42" height="6" rx="3"/><rect x="8" y="48" width="26" height="6" rx="3"/></g>`;
    const w = pk.wind === "thin" ? 2.6 : 3.5;
    return `<g fill="none" stroke="${LINE}" stroke-width="${w}" stroke-linecap="round"><path d="M10 26h30a6 6 0 1 0-6-6"/><path d="M10 38h40a6 6 0 1 1-6 6"/><path d="M10 50h22"/></g>`;
  };
  let body = "";
  switch (cond) {
    case "sunny": body = sun(32, 32, 11); break;
    case "clear-night": body = moon(30, 32, 14); break;
    case "partlycloudy": body = (night ? moon(22, 22, 10, [8, 14, 1]) : sun(24, 24, 8, [8, 14, 1])) + cloud(8, 14, 1, "light"); break;
    case "cloudy": body = cloud(14, 6, 0.85, "dark", [2, 16, 1]) + cloud(2, 16, 1, "light"); break;
    case "fog": body = cloud(4, 6, 1, "light") + fog(); break;
    case "rainy": body = cloud(4, 2, 1, "grey") + drops(3, false); break;
    case "pouring": body = cloud(4, 2, 1, "dark") + drops(4, true); break;
    case "snowy": body = cloud(4, 2, 1, "light") + flakes(4); break;
    case "snowy-rainy": body = cloud(4, 2, 1, "grey") + drops(2, false) + flakes(1); break;
    case "hail": {
      const HC = dz === "mono" ? MONO : P.hail, hs = dz === "outline" ? `fill="none" stroke="${HC}" stroke-width="1.8"` : `fill="${HC}"`;
      body = cloud(4, 2, 1, "grey") + `<g ${hs}><circle cx="22" cy="52" r="3"/><circle cx="34" cy="56" r="3"/><circle cx="46" cy="51" r="3"/></g>`; break;
    }
    case "lightning": body = cloud(4, 0, 1, "dark") + bolt; break;
    case "lightning-rainy": body = cloud(4, 0, 1, "dark") + bolt + drops(2, false); break;
    case "windy": case "windy-variant": body = wind(); break;
    default: { const W = dz === "mono" ? MONO : P.sun; body = `<g fill="none" stroke="${W}" stroke-width="4" stroke-linejoin="round"><path d="M32 8L58 54H6z"/></g><line x1="32" y1="24" x2="32" y2="38" stroke="${W}" stroke-width="4" stroke-linecap="round"/><circle cx="32" cy="46" r="2.5" fill="${W}"/>`; }
  }
  const dim = size === null || size === undefined ? "" : ` width="${size}" height="${size}"`;
  return `<svg class="wf-icon${o.cls ? " " + o.cls : ""}" viewBox="0 0 64 64"${dim} aria-hidden="true">${defs ? `<defs>${defs}</defs>` : ""}${body}</svg>`;
}

function wfWindArrow(bearing, size, color) {
  // Windrichtung = Herkunft; Pfeil zeigt dorthin, wohin der Wind weht
  const b = wfNum(bearing);
  if (b === null) return "";
  return `<svg viewBox="0 0 24 24" width="${size}" height="${size}" style="transform:rotate(${(b + 180) % 360}deg);flex:none" aria-hidden="true"><path d="M12 3l6 15-6-4-6 4z" fill="${color || "currentColor"}"/></svg>`;
}

// Mondphase als kleines Symbol (frac 0..1: 0 = Neumond, 0,5 = Vollmond); south = Südhalbkugel (gespiegelt)
function wfMoonSVG(frac, size, south) {
  const f = ((wfNum(frac) ?? 0) % 1 + 1) % 1, r = 13, cx = 16, cy = 16;
  const k = Math.cos(2 * Math.PI * f), rx = Math.abs(k) * r, waxing = f < 0.5;
  let lit;
  if (f < 0.012 || f > 0.988) lit = "";
  else if (Math.abs(f - 0.5) < 0.012) lit = `<circle cx="${cx}" cy="${cy}" r="${r}" fill="var(--wf-moon-lit, #f1d98a)"/>`;
  else {
    const limb = waxing ? 1 : 0, term = waxing ? (k > 0 ? 0 : 1) : (k > 0 ? 1 : 0);
    lit = `<path d="M${cx} ${cy - r}A${r} ${r} 0 0 ${limb} ${cx} ${cy + r}A${rx.toFixed(2)} ${r} 0 0 ${term} ${cx} ${cy - r}z" fill="var(--wf-moon-lit, #f1d98a)"/>`;
  }
  return `<svg viewBox="0 0 32 32" width="${size}" height="${size}" style="flex:none${south ? ";transform:scaleX(-1)" : ""}" aria-hidden="true"><circle cx="${cx}" cy="${cy}" r="${r}" style="fill:var(--wf-moon-dark, rgba(100,116,139,.45))" stroke="none"/>${lit}<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" style="stroke:var(--wf-fg2)" stroke-width="1" opacity=".6"/></svg>`;
}

const WF_COMPASS = ["N", "NNO", "NO", "ONO", "O", "OSO", "SO", "SSO", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"];
const WF_COMPASS_EN = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"];
const wfCompass = (deg, lang) => {
  const d = wfNum(deg);
  if (d === null) return "";
  return (lang === "de" ? WF_COMPASS : WF_COMPASS_EN)[Math.round((((d % 360) + 360) % 360) / 22.5) % 16];
};

/* Weiche Kurve durch Punkte (Catmull-Rom -> Bezier) */
function wfSmooth(pts) {
  if (pts.length < 2) return "";
  let d = `M${pts[0][0].toFixed(1)} ${pts[0][1].toFixed(1)}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[i - 1] || pts[i], p1 = pts[i], p2 = pts[i + 1], p3 = pts[i + 2] || p2;
    const c1x = p1[0] + (p2[0] - p0[0]) / 6, c1y = p1[1] + (p2[1] - p0[1]) / 6;
    const c2x = p2[0] - (p3[0] - p1[0]) / 6, c2y = p2[1] - (p3[1] - p1[1]) / 6;
    d += `C${c1x.toFixed(1)} ${c1y.toFixed(1)} ${c2x.toFixed(1)} ${c2y.toFixed(1)} ${p2[0].toFixed(1)} ${p2[1].toFixed(1)}`;
  }
  return d;
}
// erlaubt: #hex, Farbname, rgb()/hsl() mit Zahlen, var(--name) – nichts sonst
const WF_COLOR_RE = /^(#[0-9a-f]{3,8}|[a-z]{3,20}|(?:rgba?|hsla?)\([0-9.,%\s/-]+\)|var\(--[a-z0-9_-]+\))$/i;
const wfPick = (v, list, def) => (list.includes(v) ? v : def);
const wfElDef = (id) => WF_ELEMENTS[id] || (id.startsWith("val:") && WF_ATTRS.includes(id.slice(4)) ? { g: "single", k: "text", sel: wfValSel(id.slice(4)), ord: true } : null);
// Nur bekannte Elemente und gültige Werte übernehmen (alles andere wird still verworfen)
function wfCleanElements(raw, clamp) {
  const out = {};
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return out;
  for (const [id, o] of Object.entries(raw)) {
    const def = wfElDef(id);
    if (!def || !o || typeof o !== "object") continue;
    const ok = WF_EL_PROPS[def.k], r = {};
    if (ok.includes("show") && o.show === false) r.show = false;
    if (ok.includes("size") && o.size !== undefined && o.size !== "" && Number(o.size) !== 1) r.size = clamp(o.size, 0.4, 3, 1);
    if (ok.includes("font") && WF_FONTS[o.font] && o.font !== "ha") r.font = o.font;
    if (ok.includes("weight") && WF_WEIGHTS[o.weight]) r.weight = o.weight;
    if (ok.includes("color") && typeof o.color === "string" && WF_COLOR_RE.test(o.color.trim())) r.color = o.color.trim();
    if (ok.includes("align") && ["left", "center", "right"].includes(o.align)) r.align = o.align;
    if (ok.includes("caps") && o.caps === true) r.caps = true;
    if (ok.includes("order") && def.ord && Number(o.order) > 0) r.order = Math.round(clamp(o.order, 1, 99, 0));
    if (ok.includes("pack") && typeof o.pack === "string" && o.pack) r.pack = o.pack;
    if (ok.includes("design") && WF_ICON_DESIGNS.includes(o.design)) r.design = o.design;
    if (Object.keys(r).length) out[id] = r;
  }
  return out;
}

/* ======================================================================== Karte */
class WeatherFusionCard extends HTMLElement {
  static getConfigElement() { return document.createElement("weather-fusion-card-editor"); }
  static getStubConfig(hass) {
    const ids = Object.keys((hass && hass.states) || {}).filter((e) => e.startsWith("weather."));
    const mine = ids.find((e) => hass.states[e].attributes && hass.states[e].attributes.quality) || ids[0] || "";
    // Neue Karten starten mit dem eigenen Standard (falls gespeichert), sonst mit den Werkseinstellungen
    return { layout: "chart", ...wfStripCard(wfCacheGet() || {}), type: "custom:weather-fusion-card", entity: mine };
  }

  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._cfg = { ...WF_DEFAULTS };
    this._fc = {};      // Vorhersagen: "<entity>|hourly|daily"
    this._subs = {};
    this._view = "hourly";
    this._mode = "both";
    this._w = 0;
    this._ro = null;
    this._pc = null;    // Cache: Partner-Entität (Online-Prognose)
  }

  setConfig(config) {
    if (!config) throw new Error("Ungültige Konfiguration");
    const cfg = { ...WF_DEFAULTS, ...config };
    cfg.layout = wfPick(cfg.layout, ["chart", "compact", "tiles", "minimal"], "chart");
    cfg.source_mode = wfPick(cfg.source_mode, ["station", "both", "online"], "both");
    cfg.pack = wfPick(cfg.pack, WF_PACK_IDS, "classic");
    cfg.scheme = wfPick(cfg.scheme, ["auto", "light", "dark"], "auto");
    cfg.cloud_style = wfPick(cfg.cloud_style, ["auto", ...WF_CLOUD_STYLES], "auto");
    cfg.sun_style = wfPick(cfg.sun_style, ["auto", ...WF_SUN_STYLES], "auto");
    cfg.icon_design = wfPick(cfg.icon_design, ["auto", ...WF_ICON_DESIGNS], "auto");
    cfg.attr_style = wfPick(cfg.attr_style, ["list", "stacked", "chips"], "list");
    cfg.attr_position = wfPick(cfg.attr_position, ["auto", "side", "below"], "auto");
    cfg.background = wfPick(cfg.background, ["theme", "sky"], "theme");
    cfg.daily_label = wfPick(cfg.daily_label, ["weekday", "date", "both"], "both");
    // Altlasten aus Version 0.1.x
    if (typeof cfg.animations === "boolean") cfg.animations = cfg.animations ? "normal" : "off";
    cfg.animations = wfPick(cfg.animations, WF_ANIM, "normal");
    if (config.forecast_rows === undefined && config.show_wind === false) cfg.forecast_rows = [];
    cfg.attributes = (Array.isArray(cfg.attributes) ? cfg.attributes : []).map((k) => (k === "rain_24h" ? "rain_next_24h" : k)).filter((k) => WF_ATTRS.includes(k));
    cfg.forecast_rows = (Array.isArray(cfg.forecast_rows) ? cfg.forecast_rows : []).filter((k) => WF_FC_ROWS.includes(k));
    const clamp = (v, lo, hi, d) => { const n = Number(v); return isNaN(n) ? d : Math.max(lo, Math.min(hi, n)); };
    cfg.forecast_count = Math.round(clamp(cfg.forecast_count, 3, 24, 8));
    cfg.hourly_step = Math.round(clamp(cfg.hourly_step, 1, 12, 1));
    cfg.font_scale = clamp(cfg.font_scale, 0.6, 2, 1);
    cfg.temp_scale = clamp(cfg.temp_scale, 0.5, 2.5, 1);
    cfg.chart_height = Math.round(clamp(cfg.chart_height, 80, 280, 118));
    cfg.icon_size = Math.round(clamp(cfg.icon_size, 20, 160, 56));
    cfg.forecast_icon_size = Math.round(clamp(cfg.forecast_icon_size, 0, 100, 0));
    cfg.attr_columns = Math.round(clamp(cfg.attr_columns, 0, 6, 0));
    cfg.cloud_opacity = clamp(cfg.cloud_opacity, 0.05, 1, 0.5);
    cfg.elements = wfCleanElements(cfg.elements, clamp);
    this._cfg = cfg;
    this._view = cfg.forecast_type === "daily" ? "daily" : "hourly";
    this._mode = cfg.source_mode;
    this._pc = null;
    this._syncSubs();
    this._render();
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    const r = this._resolve();
    const sm = r.main ? hass.states[r.main] : null, so = r.online ? hass.states[r.online] : null;
    const irr = this._cfg.irradiance_entity ? hass.states[this._cfg.irradiance_entity] : null;
    if (first || sm !== this._sm || so !== this._so || irr !== this._irr || r.main !== this._rmain || r.online !== this._ronl) {
      this._sm = sm; this._so = so; this._irr = irr; this._rmain = r.main; this._ronl = r.online;
      this._syncSubs();
      this._render();
    }
  }

  getCardSize() { return { chart: 6, compact: 4, tiles: 7, minimal: 1 }[this._cfg.layout] || 4; }
  getGridOptions() { return { columns: 12, rows: "auto", min_columns: 6 }; }

  connectedCallback() {
    this._ro = new ResizeObserver((entries) => {
      const w = Math.round(entries[0].contentRect.width);
      if (Math.abs(w - this._w) > 8) { this._w = w; this._render(); }
    });
    this._ro.observe(this);
    this._syncSubs();
  }
  disconnectedCallback() {
    if (this._ro) this._ro.disconnect();
    Object.keys(this._subs).forEach((k) => this._unsub(k));
  }

  /* --- Quellen: Haupt- und Online-Entität finden --- */
  _findPartner(h, e, a) {
    const want = a.source_mode === "online" ? "fusion" : "online";
    const ok = (id) => { const s = h.states[id]; return s && s.attributes && s.attributes.wf_entry === a.wf_entry && s.attributes.source_mode === want; };
    if (this._pc && this._pc.e === e && this._pc.id && ok(this._pc.id)) return this._pc.id;
    const now = Date.now();
    if (this._pc && this._pc.e === e && this._pc.id === null && now - this._pc.t < 4000) return null;
    const id = Object.keys(h.states).find((k) => k !== e && k.startsWith("weather.") && ok(k)) || null;
    this._pc = { e, id, t: now };
    return id;
  }
  _resolve() {
    const h = this._hass, e = this._cfg.entity;
    const r = { main: e || null, online: null, modes: false };
    if (!h || !e) return r;
    const st = h.states[e];
    if (!st || !st.attributes || !st.attributes.wf_entry) return r;
    const partner = this._findPartner(h, e, st.attributes);
    if (st.attributes.source_mode === "online") { r.main = partner; r.online = e; } else { r.online = partner; }
    r.modes = !!(r.main && r.online);
    return r;
  }
  _effMode(r) { return r.modes ? this._mode : (r.main ? "plain" : "online"); }

  /* --- Vorhersage-Abonnements (WebSocket), je nach Quelle --- */
  _wantedSubs() {
    const r = this._resolve(), mode = this._effMode(r), out = [];
    const add = (id) => id && ["hourly", "daily"].forEach((t) => out.push(`${id}|${t}`));
    if (!this._cfg.entity) return out;
    if (mode === "online") add(r.online);
    else if (mode === "both") { add(r.main); add(r.online); }
    else if (mode === "plain") add(r.main);
    return out;
  }
  _unsub(k) {
    const p = this._subs[k];
    delete this._subs[k]; delete this._fc[k];
    if (p && p.then) p.then((u) => u && u()).catch(() => {});
  }
  _syncSubs() {
    if (!this._hass || !this.isConnected) return;
    const want = new Set(this._wantedSubs());
    Object.keys(this._subs).forEach((k) => { if (!want.has(k)) this._unsub(k); });
    want.forEach((k) => {
      if (this._subs[k]) return;
      const [id, type] = k.split("|");
      try {
        const p = this._hass.connection.subscribeMessage(
          (ev) => { this._fc[k] = ev.forecast || []; this._render(); },
          { type: "weather/subscribe_forecast", forecast_type: type, entity_id: id }
        );
        this._subs[k] = p;
        p.catch(() => { this._fc[k] = []; this._render(); });
      } catch (e) { this._fc[k] = []; }
    });
  }

  /* --- Hilfen --- */
  _t(key) { const l = this._lang(); return (WF_TXT[l] && WF_TXT[l][key]) || WF_TXT.en[key] || key; }
  _lang() { const l = (this._hass && (this._hass.locale && this._hass.locale.language || this._hass.language) || "en").slice(0, 2); return l === "de" ? "de" : "en"; }
  _loc() { return this._hass && this._hass.locale ? this._hass.locale.language : undefined; }
  _fmt(v, dec = 0) {
    const n = wfNum(v);
    if (n === null) return "–";
    try { return n.toLocaleString(this._loc(), { minimumFractionDigits: dec, maximumFractionDigits: dec }); }
    catch (e) { return n.toFixed(dec); }
  }
  _time(iso) {
    const d = new Date(iso);
    return isNaN(d) ? "" : d.toLocaleTimeString(this._loc(), { hour: "2-digit", minute: "2-digit", hour12: false });
  }
  _night(date) {
    const h = this._hass;
    const lat = h && h.config ? h.config.latitude : 50, lon = h && h.config ? h.config.longitude : 9;
    return wfSunElevation(lat, lon, date) < -0.833;
  }
  _isNight(cond) { return cond === "clear-night" || (cond !== "sunny" && this._night(new Date())); }
  _condName(c) { const l = this._lang(); return (WF_COND[l] && WF_COND[l][c]) || c || "–"; }
  _units(st) {
    const a = st.attributes || {};
    return { t: a.temperature_unit || "°C", p: a.pressure_unit || "hPa", w: a.wind_speed_unit || "km/h", r: a.precipitation_unit || "mm", v: a.visibility_unit || "km" };
  }
  _scheme() {
    const c = this._cfg;
    if (c.background === "sky") return "dark";
    if (c.scheme === "light" || c.scheme === "dark") return c.scheme;
    return this._hass && this._hass.themes && this._hass.themes.darkMode ? "dark" : "light";
  }
  _cloudStyle() { const c = this._cfg; return c.cloud_style !== "auto" ? c.cloud_style : WF_PACKS[c.pack].cloud; }
  _icon(cond, night, size, anim, kind) {
    const c = this._cfg, eo = kind === "main" ? this._el("icon") : kind === "fc" ? this._el("fc_icon") : {};
    return wfIcon(cond, night, size, anim === undefined ? 0 : anim, { cloud: c.cloud_style, sun: c.sun_style, design: eo.design || c.icon_design, pack: eo.pack || c.pack, scheme: this._scheme(), cls: kind ? `wf-${kind}-icon` : "" });
  }
  get _anim() { return wfAnimLevel(this._cfg.animations); }

  /* --- Kontext je Render: welche Entität liefert was --- */
  _ctx() {
    const h = this._hass, r = this._resolve(), mode = this._effMode(r);
    const sm = r.main ? h.states[r.main] || null : null, so = r.online ? h.states[r.online] || null : null;
    const base = mode === "online" ? so : sm;
    const fid = mode === "online" ? r.online : (mode === "station" ? null : r.main);
    return { r, sm, so, mode, modes: r.modes, base, fid, u: base ? this._units(base) : null, view: mode === "station" ? "hourly" : this._view,
      south: !!(h.config && h.config.latitude < 0) };
  }

  /* Wert eines Kartenfelds, je nach gewählter Quelle (null = nicht verfügbar) */
  _val(ctx, key) {
    const def = WF_MAP[key];
    if (!def) return null;
    const am = ctx.sm ? ctx.sm.attributes : {}, ao = ctx.so ? ctx.so.attributes : {};
    if (ctx.mode === "online") return def.stOnly ? null : wfNum(ao[def.a]);
    const v = wfNum(am[def.a]);
    if (v === null) return null;
    if (ctx.mode === "station") {
      const s = def.s ? (am.sources || {})[def.s] : "station";
      return s === "station" ? v : null;
    }
    return v;
  }
  /* Vergleichswert „Online“ (nur im Modus „Beides“ und nur wo die Station den Wert liefert) */
  _cmp(ctx, key) {
    const def = WF_MAP[key];
    if (ctx.mode !== "both" || !def || def.stOnly || !ctx.sm || !ctx.so) return null;
    if (((ctx.sm.attributes.sources || {})[def.s]) !== "station") return null;
    return wfNum(ctx.so.attributes[def.a]);
  }

  /* --- Vorhersage-/Verlaufsdaten --- */
  _raw(ctx, view) { return ctx.fid ? this._fc[`${ctx.fid}|${view}`] : undefined; }
  _fcItems(list, view) {
    if (!list) return null;
    const c = this._cfg, now = Date.now();
    const extra = (x) => ({ hum: x.humidity, uv: x.uv_index, cloudc: x.cloud_coverage, press: x.pressure, dew: x.dew_point, gust: x.wind_gust_speed });
    if (view === "daily") {
      return list.filter((x) => new Date(x.datetime).getTime() > now - 86400000).slice(0, c.forecast_count).map((x) => ({
        date: new Date(x.datetime), temp: x.temperature, low: x.templow, precip: x.precipitation, prob: x.precipitation_probability,
        cond: x.condition, wind: x.wind_speed, bearing: x.wind_bearing, night: false, ...extra(x),
      }));
    }
    const step = c.hourly_step;
    const hrs = list.filter((x) => new Date(x.datetime).getTime() > now - 3600000);
    const out = [];
    for (let i = 0; i < hrs.length && out.length < c.forecast_count; i += step) {
      const grp = hrs.slice(i, i + step);
      const x = grp[0], d = new Date(x.datetime);
      const sum = grp.reduce((s, g) => s + (wfNum(g.precipitation) || 0), 0);
      out.push({
        date: d, temp: x.temperature, precip: sum, prob: Math.max(...grp.map((g) => wfNum(g.precipitation_probability) || 0)),
        cond: x.condition, wind: x.wind_speed, bearing: x.wind_bearing, night: this._night(new Date(d.getTime() + 1800000)), ...extra(x),
      });
    }
    return out;
  }
  _histItems(ctx) {
    const c = this._cfg, hist = ctx.sm && Array.isArray(ctx.sm.attributes.station_history) ? ctx.sm.attributes.station_history : [];
    const step = c.hourly_step, groups = [];
    for (let i = hist.length; i > 0 && groups.length < c.forecast_count; i -= step) groups.unshift(hist.slice(Math.max(0, i - step), i));
    const mean = (g, k) => { const v = g.map((x) => wfNum(x[k])).filter((n) => n !== null); return v.length ? v.reduce((s, n) => s + n, 0) / v.length : null; };
    return groups.filter((g) => g.length).map((g) => ({
      date: new Date(g[0].datetime), temp: mean(g, "temperature"), low: null, precip: g.reduce((s, x) => s + (wfNum(x.precipitation) || 0), 0), prob: null,
      cond: null, wind: mean(g, "wind_speed"), bearing: g[g.length - 1].wind_bearing, night: false,
      hum: mean(g, "humidity"), uv: mean(g, "uv_index"), cloudc: null, press: mean(g, "pressure"), dew: null,
      gust: Math.max(...g.map((x) => wfNum(x.wind_gust) ?? -1)),
    })).filter((it) => it.temp !== null || it.precip > 0);
  }
  _items(ctx) {
    if (ctx.mode === "station") return this._histItems(ctx);
    return this._fcItems(this._raw(ctx, ctx.view), ctx.view);
  }
  _onlineItems(ctx) {
    if (ctx.mode !== "both" || !ctx.r.online) return null;
    return this._fcItems(this._fc[`${ctx.r.online}|${ctx.view}`], ctx.view);
  }
  _label(it, ctx) {
    const loc = this._loc();
    if (ctx.view === "daily") {
      const mode = this._cfg.daily_label, wd = it.date.toLocaleDateString(loc, { weekday: "short" }), dt = it.date.toLocaleDateString(loc, { day: "numeric", month: "numeric" });
      return mode === "weekday" ? wfEsc(wd) : mode === "date" ? wfEsc(dt) : `${wfEsc(wd)}<br>${wfEsc(dt)}`;
    }
    return wfEsc(it.date.toLocaleTimeString(loc, { hour: "2-digit", minute: "2-digit", hour12: false }).replace(/^(\d\d):00$/, "$1"));
  }
  _futureHours(ctx) {
    const l = this._raw(ctx, "hourly");
    return l ? l.filter((x) => new Date(x.datetime).getTime() > Date.now() - 3600000) : null;
  }
  _rainNext(ctx) {
    const h = this._futureHours(ctx);
    return h && h.length ? h.slice(0, 24).reduce((s, x) => s + (wfNum(x.precipitation) || 0), 0) : null;
  }
  _firstProb(ctx) {
    const h = this._futureHours(ctx);
    return h && h.length ? wfNum(h[0].precipitation_probability) : null;
  }
  _range(ctx) {
    if (ctx.mode === "station") {
      const v = (ctx.sm && Array.isArray(ctx.sm.attributes.station_history) ? ctx.sm.attributes.station_history : []).map((x) => wfNum(x.temperature)).filter((n) => n !== null);
      return v.length ? { hi: Math.max(...v), lo: Math.min(...v) } : null;
    }
    const d = this._fcItems(this._raw(ctx, "daily"), "daily");
    return d && d.length && wfNum(d[0].temp) !== null ? { hi: wfNum(d[0].temp), lo: wfNum(d[0].low) } : null;
  }

  /* --- Zusatzwerte (aktuell) --- */
  _attrItem(ctx, k) {
    const t = (x) => this._t(x), u = ctx.u, lang = this._lang(), V = (key) => this._val(ctx, key);
    const sa = ctx.sm ? ctx.sm.attributes : {};
    const mk = (val, unit, text, extra) => ({ key: k, label: t(k), val, unit: unit || "", text: text !== undefined ? text : `${val}${unit ? " " + unit : ""}`, cmp: "", ...(extra || {}) });
    const num = (key, dec, unit) => {
      const v = V(key);
      if (v === null) return null;
      const it = mk(this._fmt(v, dec), unit);
      const cv = this._cmp(ctx, key);
      if (cv !== null) it.cmp = `${t("online")} ${this._fmt(cv, dec)}`;
      return it;
    };
    switch (k) {
      case "humidity": return num("humidity", 0, "%");
      case "pressure": return num("pressure", u.p === "hPa" ? 0 : 1, u.p);
      case "wind": {
        const it = num("wind", 0, u.w), b = V("wind_bearing");
        if (it && b !== null) { it.text += " " + wfCompass(b, lang); it.compass = wfCompass(b, lang); it.bearing = b; }
        return it;
      }
      case "wind_gust": return num("wind_gust", 0, u.w);
      case "cloud_coverage": return num("cloud_coverage", 0, "%");
      case "visibility": { const v = V("visibility"); return num("visibility", v !== null && v < 10 ? 1 : 0, u.v); }
      case "dew_point": return num("dew_point", 1, u.t);
      case "apparent_temperature": return num("apparent_temperature", 1, u.t);
      case "uv_index": {
        const v = V("uv_index");
        if (v === null) return null;
        const cat = wfUvCat(v), est = ctx.mode !== "online" && ((sa.sources || {}).uv_index === "estimate");
        const val = (est ? "~" : "") + this._fmt(v, v < 1 ? 1 : 0);
        const it = mk(val, "", `${val} · ${t("uv_" + cat)}`, { cat, uv: v, color: WF_UV_COL[cat], sub: t("uv_" + cat) });
        const cv = this._cmp(ctx, "uv_index");
        if (cv !== null) it.cmp = `${t("online")} ${this._fmt(cv, cv < 1 ? 1 : 0)}`;
        return it;
      }
      case "precip_prob": { const v = this._firstProb(ctx); return v === null ? null : mk(this._fmt(v, 0), "%"); }
      case "rain_rate": return num("rain_rate", 1, u.r + "/h");
      case "rain_last_24h": return num("rain_last_24h", 1, u.r);
      case "rain_next_24h": { const v = this._rainNext(ctx); return v === null ? null : mk(this._fmt(v, 1), u.r); }
      case "irradiance": {
        const ie = this._cfg.irradiance_entity && ctx.mode !== "online" ? this._hass.states[this._cfg.irradiance_entity] : null;
        const v = ie && wfNum(ie.state) !== null ? wfNum(ie.state) : V("irradiance");
        return v === null ? null : mk(this._fmt(v, 0), (ie && ie.attributes.unit_of_measurement) || "W/m²");
      }
      case "temp_range": {
        const r = this._range(ctx);
        return r ? mk(`${this._fmt(r.hi, 0)}° / ${this._fmt(r.lo, 0)}°`, "") : null;
      }
      case "sunrise": case "sunset": {
        const tm = sa[k] ? this._time(sa[k]) : "";
        return tm ? mk(tm, "") : null;
      }
      case "daylight_hours": {
        const v = wfNum(sa.daylight_hours);
        if (v === null) return null;
        const mins = Math.round(v * 60);
        return mk(`${Math.floor(mins / 60)} h ${String(mins % 60).padStart(2, "0")} min`, "");
      }
      case "wind_bearing": {
        const b = V("wind_bearing");
        return b === null ? null : mk(`${wfCompass(b, lang)} · ${this._fmt(b, 0)}°`, "", undefined, { bearing: b, compass: wfCompass(b, lang) });
      }
      case "pressure_trend": case "temp_trend": {
        const pr = k === "pressure_trend", key = pr ? "pressure" : "temperature", back = pr ? 3 : 1, unit = pr ? u.p : "K";
        const hist = ctx.mode !== "online" && ctx.sm && Array.isArray(sa.station_history) ? sa.station_history : [];
        let d = null;
        if (hist.length > back) {
          const a1 = wfNum(hist[hist.length - 1][key]), a0 = wfNum(hist[hist.length - 1 - back][key]);
          if (a1 !== null && a0 !== null) d = a1 - a0;
        } else {
          const fh = this._futureHours(ctx);
          if (fh && fh.length > back) { const a1 = wfNum(fh[back][key]), a0 = wfNum(fh[0][key]); if (a1 !== null && a0 !== null) d = a1 - a0; }
        }
        if (d === null) return null;
        const lim = pr ? 0.3 : 0.2, arrow = d > lim ? "↗" : d < -lim ? "↘" : "→";
        const txt = Math.abs(d) <= lim ? `${arrow} ${t("steady")}` : `${arrow} ${d > 0 ? "+" : "−"}${this._fmt(Math.abs(d), 1)} ${unit}`;
        return mk(txt, "", txt, { trend: d, arrow });
      }
      case "sun_next": {
        const rise = sa.sunrise ? new Date(sa.sunrise) : null, set = sa.sunset ? new Date(sa.sunset) : null, now = new Date();
        if (!rise || !set || isNaN(rise) || isNaN(set)) return null;
        let ev, when, approx = false;
        if (now < rise) { ev = "↑"; when = rise; }
        else if (now < set) { ev = "↓"; when = set; }
        else { ev = "↑"; when = new Date(rise.getTime() + 86400000); approx = true; }  // morgen: heutige Zeit + 24 h (Abweichung nur wenige Minuten)
        for (let n = 0; when <= now && n < 3; n++) when = new Date(when.getTime() + 86400000);  // veraltete Attribute: auf die nächste Zukunft schieben
        const mins = Math.max(0, Math.round((when - now) / 60000)), rel = mins >= 60 ? `${Math.floor(mins / 60)} h ${String(mins % 60).padStart(2, "0")} min` : `${mins} min`;
        const txt = `${ev} ${approx ? "~" : ""}${this._time(when.toISOString())} (${t("in_")} ${rel})`;
        return mk(txt, "", txt);
      }
      case "last_update": {
        const ts = ctx.base && (ctx.base.last_updated || ctx.base.last_changed);
        const tm = ts ? this._time(ts) : "";
        return tm ? mk(tm, "") : null;
      }
      case "moon_phase": {
        if (!sa.moon_phase) return null;
        const nm = WF_TXT[lang]["moon_" + sa.moon_phase] || sa.moon_phase;
        return mk(nm, "", nm, { frac: sa.moon_phase_fraction });
      }
      default: return null;
    }
  }
  _attrItems(ctx) {
    const c = this._cfg, items = [], placeholder = ctx.mode === "station" || ctx.mode === "online";
    const ASTRO = ["sunrise", "sunset", "daylight_hours", "moon_phase"];
    for (const k of WF_ATTRS.filter((x) => c.attributes.includes(x))) {
      const it = this._attrItem(ctx, k);
      if (it) items.push(it);
      else if (placeholder && !ASTRO.includes(k)) items.push({ key: k, label: this._t(k), val: "–", unit: "", text: "–", cmp: "", none: true });
    }
    return items;
  }

  /* ------------------------------------------------------------------- Zeichnen */
  _style() {
    const c = this._cfg, gap = WF_GAP[c.spacing] || 12, lvl = this._anim;
    const sky = c.background === "sky";
    const forced = !sky && (c.scheme === "light" || c.scheme === "dark");
    const FX = forced ? (c.scheme === "dark"
      ? { fg: "#f2f4f7", fg2: "#a9b1bd", line: "rgba(255,255,255,.18)" } : { fg: "#1b1b1b", fg2: "#5f6672", line: "rgba(0,0,0,.14)" }) : null;
    const AV = [null, { spin: 90, fall: 2.4, flake: 5, drift: 150, pulse: 7, bob: 9, bolt: 5 }, { spin: 40, fall: 1.1, flake: 2.6, drift: 70, pulse: 4, bob: 6, bolt: 3.2 },
      { spin: 16, fall: 0.75, flake: 1.7, drift: 34, pulse: 2.4, bob: 3.6, bolt: 2 }][lvl];
    const an = (css) => (AV ? css : "");
    const cols = c.attr_columns > 0 ? `grid-template-columns:repeat(${c.attr_columns},minmax(0,1fr));` : "";
    return `
    :host { display:block; }
    ha-card, .card { font-family:${WF_FONTS[c.font] || "inherit"}; font-size:${(c.font_scale * 14).toFixed(1)}px; border-radius:${Number(c.radius)}px;
      position:relative; overflow:hidden; padding:${gap + 2}px; box-sizing:border-box; display:block;
      --wf-gap:${gap}px; --wf-accent:${c.accent_color}; --wf-rain:${sky ? `color-mix(in srgb, ${c.rain_color} 35%, #fff)` : c.rain_color};
      --wf-fg:${sky ? "#fff" : forced ? FX.fg : "var(--primary-text-color, #1b1b1b)"}; --wf-fg2:${sky ? "rgba(255,255,255,.78)" : forced ? FX.fg2 : "var(--secondary-text-color, #666)"};
      --wf-line:${sky ? "rgba(255,255,255,.22)" : forced ? FX.line : "var(--divider-color, rgba(128,128,128,.28))"};
      ${sky ? "--wf-ol-l:rgba(255,255,255,.88); --wf-ol-m:#fff; --wf-ol-d:#fff;" : ""}
      --wf-moon:${sky ? "#fff" : "#cbd5e1"}; --wf-moon-lit:${sky ? "#fff" : "#f1d98a"}; --wf-moon-dark:${sky ? "rgba(255,255,255,.22)" : "rgba(100,116,139,.45)"};
      ${sky ? "color:#fff; text-shadow:0 1px 2px rgba(0,0,0,.28);" : forced ? `color:${FX.fg};` : "color:var(--primary-text-color);"} }
    .card.f-light { background:#fff !important; } .card.f-dark { background:#1c1f26 !important; }
    .card.sky { background:var(--wf-bg, linear-gradient(160deg,#4a90d9,#7fb8ea)); }
    .card.theme { background:var(--ha-card-background, var(--card-background-color, #fff)); box-shadow:var(--ha-card-box-shadow, none); }
    .clouds { position:absolute; left:0; right:0; top:0; height:62%; pointer-events:none; overflow:hidden; opacity:${Number(c.cloud_opacity)};
      -webkit-mask-image:linear-gradient(#000 40%, transparent); mask-image:linear-gradient(#000 40%, transparent); }
    .clouds svg { position:absolute; fill:${sky ? "#fff" : "var(--wf-fg2)"}; stroke:${sky ? "#fff" : "var(--wf-fg2)"}; }
    .clouds .c1 { top:4%; left:-30%; width:40%; opacity:.5; ${an(`animation:wf-drift ${AV && AV.drift}s linear infinite;`) || "left:8%;"} }
    .clouds .c2 { top:30%; left:-45%; width:56%; opacity:.3; ${an(`animation:wf-drift ${AV && AV.drift * 1.5}s linear infinite; animation-delay:-40s;`) || "left:48%;"} }
    .clouds .c3 { top:52%; left:-25%; width:32%; opacity:.4; ${an(`animation:wf-drift ${AV && AV.drift * 1.2}s linear infinite; animation-delay:-15s;`) || "left:22%;"} }
    @keyframes wf-drift { from { transform:translateX(0);} to { transform:translateX(360%);} }
    .sunbg { position:absolute; right:-6%; top:-16%; width:54%; opacity:${sky ? 0.42 : 0.34}; pointer-events:none; }
    .sunbg svg { width:100%; height:auto; display:block; }
    .in { position:relative; display:flex; flex-direction:column; gap:var(--wf-gap); }
    .s-slider { order:10; } .s-head { order:20; } .s-sunarc { order:30; } .s-ctl { order:40; } .s-forecast { order:50; } .s-footer { order:60; }
    .now { order:10; } .attrs { order:20; } .now > .wf-main-icon { order:10; } .now > div, .big > div { order:20; }
    .col .lbl { order:10; } .col .wf-fc-icon { order:20; } .col .hi { order:30; } .col .lo { order:40; } .col .pr { order:50; } .col .ex { order:60; }
    .head { display:flex; gap:var(--wf-gap); align-items:center; flex-wrap:wrap; }
    .now { display:flex; align-items:center; gap:calc(var(--wf-gap)*.8); flex:1 1 150px; min-width:0; }
    .temp { font-size:${(3 * c.temp_scale).toFixed(2)}em; font-weight:300; line-height:1; white-space:nowrap; }
    .temp sup { font-size:.38em; font-weight:400; vertical-align:top; position:relative; top:.5em; margin-left:2px; color:var(--wf-fg2); }
    .cond { color:var(--wf-fg2); font-size:1.05em; margin-top:2px; }
    .sub { color:var(--wf-fg2); font-size:.85em; }
    /* Zusatzwerte: Raster, bricht bei vielen Werten sauber um */
    .attrs { display:grid; grid-template-columns:repeat(auto-fill,minmax(min(100%,11em),1fr)); gap:.5em var(--wf-gap); flex:1 1 220px; min-width:0; ${cols} }
    .attrs.below { flex:1 1 100%; }
    .attrs .a { display:flex; justify-content:space-between; align-items:baseline; gap:.1em .6em; flex-wrap:wrap; font-size:.92em; min-width:0; }
    .attrs .k { color:var(--wf-fg2); overflow-wrap:anywhere; }
    .attrs .v { margin-left:auto; text-align:right; overflow-wrap:anywhere; min-width:0; }
    .attrs .cmp, .tile .cmp { color:var(--wf-fg2); font-size:.82em; margin-left:.45em; white-space:nowrap; }
    .attrs .none .v { color:var(--wf-fg2); }
    .attrs .dot { margin-right:.35em; }
    .attrs.st-stacked .a { flex-direction:column; align-items:flex-start; gap:.05em; }
    .attrs.st-stacked .k { font-size:.76em; text-transform:uppercase; letter-spacing:.04em; }
    .attrs.st-stacked .v { margin-left:0; text-align:left; font-size:1.1em; }
    .attrs.st-chips { gap:.45em; }
    .attrs.st-chips .a { border:1px solid var(--wf-line); border-radius:99px; padding:.25em .85em; justify-content:flex-start; gap:.1em .45em; }
    .attrs.st-chips .v { margin-left:0; text-align:left; font-weight:500; }
    .ctl { display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; }
    .chips { display:flex; gap:6px; }
    .chip { cursor:pointer; padding:.25em .8em; border-radius:99px; border:1px solid var(--wf-line); font-size:.82em; color:var(--wf-fg2); background:transparent; font-family:inherit; }
    .chip.on { background:var(--wf-accent); border-color:var(--wf-accent); color:#fff; }
    .lg { display:flex; gap:.9em; align-items:center; font-size:.76em; color:var(--wf-fg2); flex-wrap:wrap; }
    .lg i { display:inline-block; width:1.8em; height:0; border-top:2.4px solid var(--wf-accent); vertical-align:middle; margin-right:.4em; }
    .lg i.d { border-top:2.4px dashed var(--wf-rain); }
    .foot { display:flex; justify-content:space-between; gap:8px; color:var(--wf-fg2); font-size:.78em; flex-wrap:wrap; }
    .dot { display:inline-block; width:.62em; height:.62em; border-radius:50%; margin-right:.4em; vertical-align:baseline; }
    /* Regler Station / Beides / Online */
    .src { display:flex; flex-direction:column; gap:1px; max-width:420px; width:100%; }
    .srcl { display:grid; grid-template-columns:1fr 1fr 1fr; gap:4px; font-size:.78em; }
    .sl { background:none; border:0; padding:0 2px; margin:0; font:inherit; color:var(--wf-fg2); cursor:pointer; min-width:0; overflow-wrap:anywhere; }
    .sl:nth-child(1) { text-align:left; } .sl:nth-child(2) { text-align:center; } .sl:nth-child(3) { text-align:right; }
    .sl.on { color:var(--wf-fg); font-weight:600; }
    .srng { -webkit-appearance:none; appearance:none; width:100%; height:24px; margin:0; background:transparent; cursor:pointer; }
    .srng:focus-visible { outline:2px solid var(--wf-accent); outline-offset:2px; border-radius:12px; }
    .srng::-webkit-slider-runnable-track { height:6px; border-radius:3px; background:var(--wf-line); }
    .srng::-moz-range-track { height:6px; border-radius:3px; background:var(--wf-line); }
    .srng::-webkit-slider-thumb { -webkit-appearance:none; width:20px; height:20px; border-radius:50%; margin-top:-7px; background:var(--wf-accent); border:3px solid #fff; box-shadow:0 1px 4px rgba(0,0,0,.35); }
    .srng::-moz-range-thumb { width:14px; height:14px; border-radius:50%; background:var(--wf-accent); border:3px solid #fff; box-shadow:0 1px 4px rgba(0,0,0,.35); }
    .cols { display:grid; }
    .col { display:flex; flex-direction:column; align-items:center; gap:3px; min-width:0; text-align:center; }
    .col .lbl { font-size:.8em; color:var(--wf-fg2); }
    .col .hi { font-weight:600; } .col .lo { color:var(--wf-fg2); }
    .col .pr { color:var(--wf-rain); min-height:1.1em; white-space:nowrap; font-size:.7em; }
    .col .ex { color:var(--wf-fg2); font-size:.72em; white-space:nowrap; }
    .cw { display:inline-flex; align-items:center; gap:2px; justify-content:center; white-space:nowrap; }
    .rowt { font-size:.7em; color:var(--wf-fg2); margin-top:2px; }
    .tile { border:1px solid var(--wf-line); border-radius:calc(${Number(c.radius)}px * .8); padding:calc(var(--wf-gap)*.8); display:flex; flex-direction:column; gap:4px; min-width:0; }
    .tile .k { font-size:.78em; color:var(--wf-fg2); text-transform:uppercase; letter-spacing:.04em; overflow-wrap:anywhere; }
    .tile .v { font-size:1.6em; font-weight:300; white-space:nowrap; }
    .tile .v.txt { white-space:normal; overflow-wrap:break-word; }
    .row.wr { flex-wrap:wrap; row-gap:2px; }
    .tile .v small { font-size:.5em; color:var(--wf-fg2); margin-left:2px; }
    .tile.wide { grid-column:span 2; }
    .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(9em,1fr)); gap:var(--wf-gap); }
    .big { grid-column:span 2; flex-direction:row; align-items:center; gap:var(--wf-gap); }
    .row { display:flex; align-items:center; gap:var(--wf-gap); }
    .grow { flex:1; min-width:0; }
    .empty { padding:var(--wf-gap); text-align:center; color:var(--wf-fg2); }
    .uvbar { height:6px; border-radius:3px; position:relative; background:linear-gradient(90deg,${WF_UV_COL[0]} 0%,${WF_UV_COL[0]} 22%,${WF_UV_COL[1]} 25%,${WF_UV_COL[1]} 47%,${WF_UV_COL[2]} 50%,${WF_UV_COL[2]} 63%,${WF_UV_COL[3]} 66%,${WF_UV_COL[3]} 88%,${WF_UV_COL[4]} 92%); }
    .uvbar b { position:absolute; top:-3px; width:3px; height:12px; border-radius:2px; background:var(--wf-fg); box-shadow:0 0 0 2px var(--wf-bgm, rgba(255,255,255,.7)); transform:translateX(-50%); }
    .sunarc { width:100%; max-width:300px; }
    .sunarc svg { width:100%; height:auto; display:block; }
    .sunt { display:flex; justify-content:space-between; gap:.3em .8em; flex-wrap:wrap; font-size:.85em; color:var(--wf-fg2); }
    svg.chart { display:block; width:100%; overflow:visible; }
    ${an(`.wf-spin.wf-anim { animation:wf-spin ${AV && AV.spin}s linear infinite; }
    .wf-drop.wf-anim { animation:wf-fall ${AV && AV.fall}s ease-in infinite; }
    .wf-flake.wf-anim { animation:wf-fall ${AV && AV.flake}s ease-in-out infinite; }
    .wf-bolt.wf-anim { animation:wf-flash ${AV && AV.bolt}s ease-in-out infinite; }
    .wf-halo.wf-anim { animation:wf-pulse ${AV && AV.pulse}s ease-in-out infinite; }
    .wf-ring.wf-anim { animation:wf-ripple ${AV && AV.pulse}s ease-out infinite; }
    .wf-r2.wf-anim { animation-delay:${AV && AV.pulse / 2}s; }
    .wf-bob.wf-anim { animation:wf-bob ${AV && AV.bob}s ease-in-out infinite; }`)}
    @keyframes wf-spin { to { transform:rotate(360deg);} }
    @keyframes wf-fall { 0% { transform:translateY(-3px); opacity:0;} 30% {opacity:1;} 100% { transform:translateY(5px); opacity:0;} }
    @keyframes wf-flash { 0%,86%,100% { opacity:1;} 90% { opacity:.25;} 94% { opacity:1;} }
    @keyframes wf-pulse { 0%,100% { transform:scale(.88); opacity:.8;} 50% { transform:scale(1.1); opacity:1;} }
    @keyframes wf-ripple { 0% { transform:scale(.8); opacity:.75;} 100% { transform:scale(1.3); opacity:0;} }
    @keyframes wf-bob { 0%,100% { transform:translateX(-1.6px);} 50% { transform:translateX(1.6px);} }
    @media (prefers-reduced-motion: reduce) { .wf-anim, .clouds svg { animation:none !important; } }
    ${this._elementsCSS()}`;
  }

  _el(id) { return (this._cfg.elements && this._cfg.elements[id]) || {}; }
  _sec(name, html) { return html ? `<div class="sec s-${name}">${html}</div>` : ""; }
  _elementsCSS() {
    const E = this._cfg.elements || {}, JUST = { left: "flex-start", center: "center", right: "flex-end" };
    const pre = (sel) => sel.split(",").map((x) => `.card ${x.trim()}`).join(",");
    let css = "";
    for (const [id, o] of Object.entries(E)) {
      const def = wfElDef(id);
      if (!def) continue;
      const d = [], ds = [];
      if (o.show === false) { d.push("display:none!important"); ds.push("display:none!important"); }
      if (o.size) d.push(`zoom:${o.size}`);
      if (o.font) { d.push(`font-family:${WF_FONTS[o.font]}!important`); ds.push(`font-family:${WF_FONTS[o.font]}!important`); }
      if (o.weight) { d.push(`font-weight:${WF_WEIGHTS[o.weight]}!important`); ds.push(`font-weight:${WF_WEIGHTS[o.weight]}!important`); }
      if (o.color) { d.push(`color:${o.color}!important`); ds.push(`fill:${o.color}!important`); }
      if (o.align) d.push(def.flex ? `justify-content:${JUST[o.align]}!important` : `text-align:${o.align}!important`);
      if (o.caps) d.push("text-transform:uppercase");
      if (o.order) d.push(`order:${o.order}!important`);
      if (d.length) css += `${pre(def.sel)}{${d.join(";")}}\n`;
      if (def.svg && ds.length) css += `${pre(def.svg)}{${ds.join(";")}}\n`;
    }
    return css;
  }

  _skyBg(cond, night) {
    const m = {
      sunny: ["#3b82d6", "#8cc4f2"], "clear-night": ["#0f1b3d", "#2a3f77"], partlycloudy: ["#5a8fc7", "#a7c4de"],
      cloudy: ["#6b7a8c", "#a3afbd"], rainy: ["#4a5a6e", "#7b8ea3"], pouring: ["#3b4856", "#5f7186"], snowy: ["#8fa3b8", "#d3dde8"],
      "snowy-rainy": ["#74869a", "#b4c1cf"], fog: ["#8c97a3", "#c4ccd4"], lightning: ["#2f3846", "#566274"], "lightning-rainy": ["#2f3846", "#566274"],
      hail: ["#59687a", "#93a4b6"], windy: ["#5f8fb5", "#a8c9de"],
    };
    let [a, b] = m[cond] || m.cloudy;
    if (night && !["clear-night"].includes(cond)) { a = "#1d2a44"; b = "#3b4c6b"; }
    return `linear-gradient(160deg, ${a}, ${b})`;
  }

  _cloudsHTML() {
    const shape = wfCloudPrims(this._cloudStyle(), 0);
    return `<div class="clouds">${["c1", "c2", "c3"].map((k) => `<svg class="${k}" viewBox="8 9 48 34">${shape}</svg>`).join("")}</div>`;
  }
  _sunBgHTML(cond, night) {
    if (!this._cfg.sun_bg) return "";
    const o = { pack: this._cfg.pack, scheme: this._scheme(), cloud: this._cfg.cloud_style, sun: this._cfg.sun_style, design: this._cfg.background === "sky" ? "mono" : "color" };
    let ic = "";
    if (cond === "clear-night" || ((cond === "sunny" || cond === "partlycloudy") && night)) ic = wfIcon("clear-night", true, null, this._anim, o);
    else if (cond === "sunny" || cond === "partlycloudy") ic = wfIcon("sunny", false, null, this._anim, o);
    return ic ? `<div class="sunbg">${ic}</div>` : "";
  }

  _qualityHTML(ctx) {
    const c = this._cfg, t = (k) => this._t(k);
    if (!c.show_quality) return "";
    const m = ctx.sm ? ctx.sm.attributes : {}, o = ctx.so ? ctx.so.attributes : {};
    const foot = (l, r) => `<div class="foot"><span>${l}</span><span>${r}</span></div>`;
    if (ctx.mode === "online") {
      const p = (Array.isArray(o.providers_used) ? o.providers_used : []).slice(0, 3).map((x) => String(x).replace(/_/g, " ")).join(", ");
      return foot(`<span class="dot" style="background:#60a5fa"></span>${wfEsc(t("mode_online"))}`, wfEsc(p));
    }
    if (ctx.mode === "station") {
      const ok = (m.sources || {}).temperature === "station";
      const cs = (m.sources || {}).condition === "station" ? t("cond_src_station") : t("cond_src_forecast");
      return foot(`<span class="dot" style="background:${ok ? "#22c55e" : "#ef4444"}"></span>${wfEsc(t("mode_station"))}`, wfEsc(cs));
    }
    const q = m.quality;
    if (!q) return "";
    const col = { full: "#22c55e", degraded: "#f59e0b", providers_only: "#60a5fa", station_only: "#a78bfa", unavailable: "#ef4444" }[q] || "#9ca3af";
    const from = (m.sources || {}).temperature === "station" ? t("from_station") : t("from_forecast");
    const cs = (m.sources || {}).condition === "station" ? t("cond_src_station") : t("cond_src_forecast");
    return foot(`<span class="dot" style="background:${col}"></span>${wfEsc(t("q_" + q))}`, `${wfEsc(from)} · ${wfEsc(cs)}${m.best_provider ? " · " + wfEsc(String(m.best_provider).replace(/_/g, " ")) : ""}`);
  }

  _toggleHTML(ctx) {
    const c = this._cfg;
    if (!c.show_toggle || !c.show_forecast || ctx.mode === "station") return "";
    return `<div class="chips"><button class="chip ${ctx.view === "hourly" ? "on" : ""}" data-view="hourly">${this._t("hourly")}</button><button class="chip ${ctx.view === "daily" ? "on" : ""}" data-view="daily">${this._t("daily")}</button></div>`;
  }
  _ctlHTML(ctx, legend) {
    const tg = this._toggleHTML(ctx);
    let lg = "";
    if (legend) {
      if (ctx.mode === "both" && ctx.so) lg = `<span class="lg"><span><i></i>${wfEsc(this._t("lg_fused"))}</span><span><i class="d"></i>${wfEsc(this._t("lg_online"))}</span></span>`;
      else if (ctx.mode === "station") lg = `<span class="lg"><span><i></i>${wfEsc(this._t("lg_station"))}</span></span>`;
    }
    return tg || lg ? `<div class="ctl">${tg}${lg}</div>` : "";
  }
  _sliderHTML(ctx) {
    if (!this._cfg.show_source_slider || !ctx.modes) return "";
    const order = ["station", "both", "online"], idx = order.indexOf(ctx.mode);
    return `<div class="src" role="group" aria-label="${wfEsc(this._t("src_label"))}"><div class="srcl">${order.map((m, i) => `<button class="sl ${i === idx ? "on" : ""}" data-mode="${m}">${wfEsc(this._t("mode_" + m))}</button>`).join("")}</div><input class="srng" type="range" min="0" max="2" step="1" value="${idx}" aria-label="${wfEsc(this._t("src_label"))}"></div>`;
  }

  /* --- Header: aktuelle Werte --- */
  _nowHTML(ctx) {
    const c = this._cfg, a = ctx.base.attributes, cond = ctx.base.state, u = ctx.u;
    const t = this._val(ctx, "temperature");
    const cv = this._cmp(ctx, "temperature");
    return `<div class="now">${this._icon(cond, this._isNight(cond), c.icon_size, this._anim, "main")}<div><div class="temp">${this._fmt(t, 1)}<sup>${wfEsc(u.t)}</sup></div><div class="cond">${wfEsc(this._condName(cond))}</div>${cv !== null ? `<div class="sub">${wfEsc(this._t("online"))} ${this._fmt(cv, 1)}°</div>` : ""}</div></div>`;
  }
  _attrsHTML(ctx) {
    if (!this._cfg.show_attributes) return "";
    const c = this._cfg, items = this._attrItems(ctx);
    if (!items.length) return "";
    const pos = c.attr_position === "side" ? "side" : c.attr_position === "below" ? "below" : (items.length > 4 ? "below" : "side");
    const cell = (x, i) => `<div class="a${x.none ? " none" : ""}" data-k="${x.key}" style="order:${(i + 1) * 10}"><span class="k">${wfEsc(x.label)}</span><span class="v">${x.color ? `<span class="dot" style="background:${x.color}"></span>` : ""}${wfEsc(x.text)}${x.cmp ? `<span class="cmp">${wfEsc(x.cmp)}</span>` : ""}</span></div>`;
    return `<div class="attrs st-${c.attr_style} ${pos}">${items.map((x, i) => cell(x, i)).join("")}</div>`;
  }

  /* --- Sonnenbogen --- */
  _sunArcHTML(ctx, noTimes) {
    const sm = ctx.sm;
    if (!sm || !sm.attributes.sunrise || !sm.attributes.sunset) return "";
    const rise = new Date(sm.attributes.sunrise), set = new Date(sm.attributes.sunset);
    if (isNaN(rise) || isNaN(set) || set <= rise) return "";
    const f = (Date.now() - rise.getTime()) / (set.getTime() - rise.getTime()), day = f >= 0 && f <= 1;
    const x0 = 12, x1 = 208, yb = 54, hgt = 44;
    const pt = (q) => [x0 + q * (x1 - x0), yb - Math.sin(Math.PI * q) * hgt];
    const path = (q1) => { const n = Math.max(2, Math.round(q1 * 40)); return "M" + Array.from({ length: n + 1 }, (_, i) => pt((q1 * i) / n).map((v) => v.toFixed(1)).join(" ")).join("L"); };
    const q = Math.max(0, Math.min(1, f)), m = pt(q);
    const done = day ? path(Math.max(f, 0.001)) : f > 1 ? path(1) : "";
    const marker = day
      ? `<circle cx="${m[0].toFixed(1)}" cy="${m[1].toFixed(1)}" r="11" fill="#fbbf24" opacity=".28"/><circle cx="${m[0].toFixed(1)}" cy="${m[1].toFixed(1)}" r="6" fill="#fbbf24"/>`
      : `<circle cx="${m[0].toFixed(1)}" cy="${yb}" r="4.5" style="fill:var(--wf-fg2)" opacity=".7"/>`;
    const dl = wfNum(sm.attributes.daylight_hours) ?? (set - rise) / 3600000, mins = Math.round(dl * 60);
    return `<div class="sunarc"><svg viewBox="0 0 220 62" aria-hidden="true"><line x1="4" y1="${yb}" x2="216" y2="${yb}" style="stroke:var(--wf-line)" stroke-width="1.5"/><path d="${path(1)}" fill="none" style="stroke:var(--wf-line)" stroke-width="2" stroke-dasharray="3 4"/>${done ? `<path d="${done}" fill="none" stroke="#f5b301" stroke-width="2.8" stroke-linecap="round"/>` : ""}${marker}</svg>${noTimes ? "" : `<div class="sunt"><span title="${wfEsc(this._t("sunrise"))}">↑ ${wfEsc(this._time(sm.attributes.sunrise))}</span><span>${Math.floor(mins / 60)} h ${String(mins % 60).padStart(2, "0")} min</span><span title="${wfEsc(this._t("sunset"))}">↓ ${wfEsc(this._time(sm.attributes.sunset))}</span></div>`}</div>`;
  }

  /* --- Zeilen unter der Vorhersage --- */
  _cell(k, it, colW) {
    const f = (v, d = 0) => this._fmt(v, d);
    switch (k) {
      case "wind": {
        const arrow = wfNum(it.bearing) !== null ? wfWindArrow(it.bearing, 12, "var(--wf-fg2)") : "";
        const num = colW >= 34 && wfNum(it.wind) !== null ? `<span>${f(it.wind)}</span>` : "";
        return arrow || num ? `<span class="cw">${arrow}${num}</span>` : "";
      }
      case "precip_prob": return wfNum(it.prob) ? `${f(it.prob)}%` : "";
      case "humidity": return wfNum(it.hum) !== null ? `${f(it.hum)}%` : "";
      case "uv_index": { const v = wfNum(it.uv); return v === null ? "" : `<span style="color:${WF_UV_COL[wfUvCat(v)]};font-weight:600">${f(v, v < 1 ? 1 : 0)}</span>`; }
      case "cloud_coverage": return wfNum(it.cloudc) !== null ? `${f(it.cloudc)}%` : "";
      case "pressure": return wfNum(it.press) !== null ? f(it.press) : "";
      case "dew_point": return wfNum(it.dew) !== null ? `${f(it.dew)}°` : "";
      default: return "";
    }
  }
  _rowsHTML(items, colW, colsStyle) {
    const rows = WF_FC_ROWS.filter((k) => this._cfg.forecast_rows.includes(k));
    let out = "";
    for (const k of rows) {
      if (k !== "wind" && colW < 26) continue;
      if (k === "wind" && colW < 18) continue;
      const cells = items.map((it) => this._cell(k, it, colW));
      if (cells.every((x) => !x)) continue;
      out += (k === "wind" ? "" : `<div class="rowt">${wfEsc(this._t(k))}</div>`) + `<div class="cols" style="${colsStyle}">${cells.map((x) => `<div class="col sub">${x}</div>`).join("")}</div>`;
    }
    return out;
  }
  _exLines(it) {
    return WF_FC_ROWS.filter((k) => this._cfg.forecast_rows.includes(k)).map((k) => this._cell(k, it, 99)).filter(Boolean).map((x) => `<span class="ex">${x}</span>`).join("");
  }
  _fcIcon(it, def, colW) {
    const c = this._cfg;
    if (!it.cond) return "";
    const s = c.forecast_icon_size > 0 ? c.forecast_icon_size : def;
    return this._icon(it.cond, it.night, colW ? Math.min(s, Math.max(14, Math.floor(colW * 0.92))) : s, 0, "fc");
  }
  _fcBody(ctx, items, draw) {
    if (items === null) return `<div class="empty">${this._t("loading")}</div>`;
    if (!items.length) return `<div class="empty">${this._t(ctx.mode === "station" ? "no_hist" : "no_fc")}</div>`;
    return draw(items);
  }

  /* --- Layout 1: Verlauf --- */
  _chartHTML(ctx, items, onl) {
    const c = this._cfg, n = items.length, u = ctx.u, W = Math.max(240, (this._w || 360) - 2 * (WF_GAP[c.spacing] + 2));
    const colW = W / n, H = c.chart_height, padT = 20, padB = 6, barH = Math.round(26 * H / 118);
    const daily = ctx.view === "daily";
    const skip = Math.max(1, Math.ceil(36 / colW)), show = (i) => i % skip === 0;
    const onTemps = onl ? onl.map((i) => (i ? wfNum(i.temp) : null)) : [];
    const temps = items.map((i) => wfNum(i.temp)).concat(daily ? items.map((i) => wfNum(i.low)) : []).concat(onTemps).filter((v) => v !== null);
    if (!temps.length && !items.some((i) => (wfNum(i.precip) || 0) > 0)) return `<div class="empty">${this._t("no_fc")}</div>`;
    let lo = temps.length ? Math.min(...temps) : 0, hi = temps.length ? Math.max(...temps) : 4;
    if (hi - lo < 4) { const m = (hi + lo) / 2; lo = m - 2; hi = m + 2; }
    const top = padT, bot = H - barH - padB - (daily ? 22 : 4);
    const y = (v) => bot - ((v - lo) / (hi - lo)) * (bot - top);
    const x = (i) => colW * (i + 0.5);
    const pts = items.map((it, i) => (wfNum(it.temp) !== null ? [x(i), y(wfNum(it.temp))] : null));
    const seg = pts.filter(Boolean);
    const pLo = daily ? items.map((it, i) => [x(i), y(wfNum(it.low) ?? lo)]) : null;
    const maxP = Math.max(daily ? 10 : 2, ...items.map((i) => wfNum(i.precip) || 0));
    const bars = items.map((it, i) => {
      const v = wfNum(it.precip) || 0;
      if (v <= 0.04) return "";
      const bh = Math.max(2, (v / maxP) * barH), bw = Math.min(colW * 0.5, 18);
      return `<rect x="${(x(i) - bw / 2).toFixed(1)}" y="${(H - padB - bh).toFixed(1)}" width="${bw.toFixed(1)}" height="${bh.toFixed(1)}" rx="2" fill="var(--wf-rain)" opacity=".85"/>`;
    }).join("");
    const gid = "g" + Math.random().toString(36).slice(2, 7);
    let line = "";
    if (seg.length >= 2) {
      const area = `${wfSmooth(seg)}L${seg[seg.length - 1][0].toFixed(1)} ${bot + 4}L${seg[0][0].toFixed(1)} ${bot + 4}Z`;
      line = `<path d="${area}" fill="url(#${gid})"/><path d="${wfSmooth(seg)}" fill="none" stroke="var(--wf-accent)" stroke-width="2.6" stroke-linecap="round"/>`;
    }
    const labels = items.map((it, i) => (pts[i] && show(i) ? `<text x="${pts[i][0].toFixed(1)}" y="${(pts[i][1] - 7).toFixed(1)}" text-anchor="middle" class="fct" font-size="${(c.font_scale * 11.5 * (this._el("fc_temp").size || 1)).toFixed(1)}" fill="var(--wf-fg)">${this._fmt(it.temp, 0)}°</text>` : "")).join("");
    const dots = seg.map((p) => `<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="3" fill="var(--wf-accent)"/>`).join("");
    const lowLine = pLo ? `<path d="${wfSmooth(pLo)}" fill="none" stroke="var(--wf-fg2)" stroke-width="2" stroke-dasharray="1 5" stroke-linecap="round" opacity=".9"/>` +
      items.map((it, i) => !show(i) ? "" : `<text x="${x(i).toFixed(1)}" y="${(pLo[i][1] + 14).toFixed(1)}" text-anchor="middle" class="fcl" font-size="${(c.font_scale * 11 * (this._el("fc_low").size || 1)).toFixed(1)}" fill="var(--wf-fg2)">${this._fmt(it.low, 0)}°</text>`).join("") : "";
    let onLine = "";
    if (onl) {
      const op = onl.map((it, i) => (it && wfNum(it.temp) !== null ? [x(i), y(wfNum(it.temp))] : null)).filter(Boolean);
      if (op.length >= 2) onLine = `<path d="${wfSmooth(op)}" fill="none" stroke="var(--wf-rain)" stroke-width="2" stroke-dasharray="5 4" stroke-linecap="round" opacity=".95"/>`;
    }
    const svg = `<svg class="chart" viewBox="0 0 ${W.toFixed(0)} ${H}" height="${H}"><defs><linearGradient id="${gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--wf-accent)" stop-opacity=".42"/><stop offset="1" stop-color="var(--wf-accent)" stop-opacity="0"/></linearGradient></defs>${bars}${line}${onLine}${lowLine}${dots}${labels}</svg>`;
    const colsStyle = `grid-template-columns:repeat(${n},1fr)`;
    const hasIcons = items.some((it) => it.cond);
    const icons = hasIcons ? `<div class="cols" style="${colsStyle}">${items.map((it, i) => `<div class="col">${show(i) ? this._fcIcon(it, 30, colW * skip) : ""}</div>`).join("")}</div>` : "";
    const lbls = `<div class="cols" style="${colsStyle}">${items.map((it, i) => `<div class="col"><span class="lbl">${show(i) ? this._label(it, ctx) : "&nbsp;"}</span>${(wfNum(it.precip) || 0) > 0.04 && colW >= 24 ? `<span class="pr">${this._fmt(it.precip, it.precip < 10 ? 1 : 0)}</span>` : '<span class="pr"></span>'}</div>`).join("")}</div>`;
    return `<div>${svg}${icons}${lbls}${this._rowsHTML(items, colW, colsStyle)}</div>`;
  }

  _layoutChart(ctx) {
    const c = this._cfg, items = c.show_forecast ? this._items(ctx) : null;
    const head = c.show_current ? `<div class="head">${this._nowHTML(ctx)}${this._attrsHTML(ctx)}</div>` : "";
    const arc = c.show_sun_arc ? this._sunArcHTML(ctx) : "";
    const ctl = c.show_forecast ? this._ctlHTML(ctx, true) : "";
    const fc = c.show_forecast ? this._fcBody(ctx, items, (it) => this._chartHTML(ctx, it, this._onlineItems(ctx))) : "";
    return this._sec("slider", this._sliderHTML(ctx)) + this._sec("head", head) + this._sec("sunarc", arc) + this._sec("ctl", ctl) + this._sec("forecast", fc);
  }

  /* --- Layout 2: Kompakt --- */
  _layoutCompact(ctx) {
    const c = this._cfg, u = ctx.u, items = c.show_forecast ? this._items(ctx) : null;
    const head = c.show_current ? `<div class="head">${this._nowHTML(ctx)}${this._attrsHTML(ctx)}</div>` : "";
    const arc = c.show_sun_arc ? this._sunArcHTML(ctx) : "";
    let ctl = "", fc = "";
    if (c.show_forecast) {
      const draw = (its) => {
        const colW = ((this._w || 360) - 2 * (WF_GAP[c.spacing] + 2)) / its.length;
        return `<div class="cols" style="grid-template-columns:repeat(${its.length},1fr);gap:${WF_GAP[c.spacing] / 2}px">${its.map((it) => `<div class="col"><span class="lbl">${this._label(it, ctx)}</span>${this._fcIcon(it, Math.max(24, Math.floor(c.icon_size * 0.6)), colW)}<span class="hi">${this._fmt(it.temp, 0)}°</span>${ctx.view === "daily" ? `<span class="lo">${this._fmt(it.low, 0)}°</span>` : ""}<span class="pr">${(wfNum(it.precip) || 0) > 0.04 ? this._fmt(it.precip, 1) + (colW >= 52 ? " " + wfEsc(u.r) : "") : ""}</span>${this._exLines(it)}</div>`).join("")}</div>`;
      };
      ctl = `<div style="border-top:1px solid var(--wf-line);padding-top:var(--wf-gap)">${this._ctlHTML(ctx, false)}</div>`;
      fc = this._fcBody(ctx, items, draw);
    }
    return this._sec("slider", this._sliderHTML(ctx)) + this._sec("head", head) + this._sec("sunarc", arc) + this._sec("ctl", ctl) + this._sec("forecast", fc);
  }

  /* --- Layout 3: Kacheln --- */
  _tilesList(ctx) {
    const c = this._cfg, t = (k) => this._t(k), u = ctx.u;
    const sel = WF_ATTRS.filter((k) => c.attributes.includes(k));
    const has = (k) => sel.includes(k);
    const placeholder = ctx.mode === "station" || ctx.mode === "online";
    const cm = (it) => (it && it.cmp ? `<div class="sub">${wfEsc(it.cmp + (it.unit ? " " + it.unit : ""))}</div>` : "");
    let ti = 0;
    const tile = (k, v, small, sub, extra) => {
      const key = extra && (extra.key || (extra.it && extra.it.key));
      return `<div class="tile${extra && extra.wide ? " wide" : ""}"${key ? ` data-k="${key}"` : ""} style="order:${++ti * 10}"><div class="k">${wfEsc(k)}</div>${v}${extra && extra.it ? cm(extra.it) : ""}${small || ""}${sub !== undefined && sub !== "" ? `<div class="sub">${sub}</div>` : ""}</div>`;
    };
    const val = (txt, unit) => `<div class="v">${wfEsc(txt)}${unit ? `<small>${wfEsc(unit)}</small>` : ""}</div>`;
    const spark = (vals, w = 120, h = 34) => {
      const v = vals.map(wfNum).filter((n) => n !== null);
      if (v.length < 2) return "";
      const lo = Math.min(...v), hi = Math.max(...v), r = hi - lo || 1;
      const pts = v.map((x, i) => [(i / (v.length - 1)) * w, h - 3 - ((x - lo) / r) * (h - 6)]);
      return `<svg viewBox="0 0 ${w} ${h}" width="100%" height="${h}" preserveAspectRatio="none"><path d="${wfSmooth(pts)}" fill="none" stroke="var(--wf-accent)" stroke-width="2" vector-effect="non-scaling-stroke"/></svg>`;
    };
    const hrs = ctx.mode === "station"
      ? (ctx.sm && Array.isArray(ctx.sm.attributes.station_history) ? ctx.sm.attributes.station_history : [])
      : (this._futureHours(ctx) || []).slice(0, 24);
    const out = [];
    const cmpS = (it) => (it && it.cmp ? wfEsc(it.cmp) : "");
    let sunDone = false;
    for (const k of sel) {
      const it = this._attrItem(ctx, k);
      if (k === "wind_gust" && has("wind") && this._val(ctx, "wind") !== null) continue;
      if (k === "dew_point" && has("humidity") && this._val(ctx, "humidity") !== null) continue;
      if ((k === "sunset" || k === "daylight_hours") && has("sunrise") && sunDone) continue;
      if (!it) {
        if (placeholder && !["sunrise", "sunset", "daylight_hours", "moon_phase"].includes(k)) out.push(tile(t(k), val("–")));
        continue;
      }
      if (k === "wind") {
        const b = this._val(ctx, "wind_bearing"), g = this._val(ctx, "wind_gust");
        const sz = Math.round(40 * c.font_scale);
        out.push(tile(t("wind"), `<div class="row wr"><svg viewBox="0 0 60 60" width="${sz}" height="${sz}" style="flex:none"><circle cx="30" cy="30" r="27" fill="none" stroke="var(--wf-line)" stroke-width="2"/><g stroke="var(--wf-fg2)" stroke-width="1.5"><line x1="30" y1="3" x2="30" y2="9"/><line x1="57" y1="30" x2="51" y2="30"/><line x1="30" y1="57" x2="30" y2="51"/><line x1="3" y1="30" x2="9" y2="30"/></g>${b !== null ? `<g transform="rotate(${(b + 180) % 360} 30 30)"><path d="M30 10l8 28-8-5-8 5z" fill="var(--wf-accent)"/></g>` : ""}</svg>${val(it.val, u.w)}</div>`, "",
          [b !== null ? wfEsc(wfCompass(b, this._lang())) : "", g !== null ? wfEsc(`${t("gust")} ${this._fmt(g, 0)} ${u.w}`) : ""].filter(Boolean).join(" · "), { it }));
      } else if (k === "pressure") {
        out.push(tile(t(k), val(it.val, u.p), spark(hrs.map((h) => h.pressure)), t("trend"), { it }));
      } else if (k === "humidity") {
        const hum = this._val(ctx, "humidity"), dp = has("dew_point") ? this._val(ctx, "dew_point") : null;
        out.push(tile(t(k), val(it.val, "%"), `<div style="height:6px;border-radius:3px;background:var(--wf-line);overflow:hidden"><div style="width:${Math.max(0, Math.min(100, hum))}%;height:100%;background:var(--wf-rain)"></div></div>`,
          dp !== null ? t("dew_point") + " " + this._fmt(dp, 1) + "°" : "", { it }));
      } else if (k === "uv_index") {
        out.push(tile(t(k), `<div class="v" style="color:${it.color}">${wfEsc(it.val)}</div>`, `<div class="uvbar"><b style="left:${Math.max(0, Math.min(100, (it.uv / 12) * 100)).toFixed(1)}%"></b></div>`, wfEsc(it.sub), { it }));
      } else if (k === "sunrise" || k === "sunset" || k === "daylight_hours") {
        sunDone = true;
        const sa = ctx.sm ? ctx.sm.attributes : {};
        const r = sa.sunrise ? this._time(sa.sunrise) : "", s = sa.sunset ? this._time(sa.sunset) : "";
        const dl = has("daylight_hours") ? this._attrItem(ctx, "daylight_hours") : null;
        const arc = c.show_sun_arc ? this._sunArcHTML(ctx, true) : "";
        const lines = (has("sunrise") ? `<div class="v" style="font-size:1.15em">↑ ${wfEsc(r)}</div>` : "") + (has("sunset") ? `<div class="v" style="font-size:1.15em">↓ ${wfEsc(s)}</div>` : "") + (!has("sunrise") && !has("sunset") ? val(it.val) : "");
        out.push(tile(has("sunrise") && has("sunset") ? t("sun") : has("sunrise") ? t("sunrise") : has("sunset") ? t("sunset") : t("daylight_hours"), lines, arc, dl && (has("sunrise") || has("sunset")) ? `${t("daylight_hours")} ${wfEsc(dl.val)}` : "", { key: has("sunrise") ? "sunrise" : has("sunset") ? "sunset" : "daylight_hours" }));
      } else if (k === "moon_phase") {
        out.push(tile(t(k), `<div class="row wr">${wfMoonSVG(it.frac, Math.round(40 * c.font_scale), ctx.south)}<div class="v txt" style="font-size:1.1em">${wfEsc(it.val)}</div></div>`, "", "", { key: "moon_phase" }));
      } else if (k === "wind_bearing" || k === "pressure_trend" || k === "temp_trend" || k === "sun_next" || k === "last_update" || k === "temp_range" || k === "precip_prob" || k === "rain_next_24h" || k === "rain_last_24h" || k === "rain_rate" || k === "irradiance" || k === "visibility" || k === "cloud_coverage" || k === "dew_point" || k === "apparent_temperature" || k === "wind_gust") {
        { const long = String(it.val).length > 9; out.push(tile(t(k), `<div class="v${long ? " txt" : ""}"${long ? ' style="font-size:1.05em"' : ""}>${wfEsc(it.val)}${it.unit ? `<small>${wfEsc(it.unit)}</small>` : ""}</div>`, "", "", { it })); }
      }
    }
    if (c.show_sun_arc && !sunDone) { const arc = this._sunArcHTML(ctx); if (arc) out.push(tile(t("sun"), "", arc, "", { wide: true })); }
    return out;
  }
  _layoutTiles(ctx) {
    const a = ctx.base.attributes, c = this._cfg, t = (k) => this._t(k), u = ctx.u, cond = ctx.base.state;
    const tiles = c.show_attributes ? this._tilesList(ctx) : [];
    const tv = this._val(ctx, "temperature"), ap = this._val(ctx, "apparent_temperature"), cv = this._cmp(ctx, "temperature");
    const bigTile = c.show_current ? `<div class="tile big">${this._icon(cond, this._isNight(cond), c.icon_size, this._anim, "main")}<div><div class="temp">${this._fmt(tv, 1)}<sup>${wfEsc(u.t)}</sup></div><div class="cond">${wfEsc(this._condName(cond))}</div>${ap !== null ? `<div class="sub">${t("feels")} ${this._fmt(ap, 1)}°</div>` : ""}${cv !== null ? `<div class="sub">${t("online")} ${this._fmt(cv, 1)}°</div>` : ""}</div></div>` : "";
    let ctl = "", fc = "";
    if (c.show_forecast) {
      const items = this._items(ctx);
      ctl = this._ctlHTML(ctx, false);
      fc = this._fcBody(ctx, items, (its) => `<div class="cols" style="grid-template-columns:repeat(${its.length},1fr);gap:${WF_GAP[c.spacing] / 2}px">${its.map((it) => `<div class="col"><span class="lbl">${this._label(it, ctx)}</span>${this._fcIcon(it, 30, 0)}<span class="hi">${this._fmt(it.temp, 0)}°</span><span class="pr">${(wfNum(it.precip) || 0) > 0.04 ? this._fmt(it.precip, 1) : ""}</span>${this._exLines(it)}</div>`).join("")}</div>`);
    }
    return this._sec("slider", this._sliderHTML(ctx)) + this._sec("head", `<div class="grid">${bigTile}${tiles.join("")}</div>`) + this._sec("ctl", ctl) + this._sec("forecast", fc);
  }

  /* --- Layout 4: Minimal --- */
  _layoutMinimal(ctx) {
    const c = this._cfg, u = ctx.u, cond = ctx.base.state;
    const hrs = ctx.mode === "station"
      ? (ctx.sm && Array.isArray(ctx.sm.attributes.station_history) ? ctx.sm.attributes.station_history : []).map((x) => wfNum(x.temperature))
      : (this._futureHours(ctx) || []).slice(0, 12).map((h) => wfNum(h.temperature));
    const v = hrs.filter((n) => n !== null);
    let spark = "";
    if (c.show_forecast && v.length > 1) {
      const lo = Math.min(...v), hi = Math.max(...v), r = hi - lo || 1, w = 100, h = 30;
      const pts = v.map((val, i) => [(i / (v.length - 1)) * w, h - 3 - ((val - lo) / r) * (h - 6)]);
      spark = `<svg viewBox="0 0 ${w} ${h}" preserveAspectRatio="none" style="width:100%;height:30px"><path d="${wfSmooth(pts)}" fill="none" stroke="var(--wf-accent)" stroke-width="2" vector-effect="non-scaling-stroke"/></svg><div class="sub" style="display:flex;justify-content:space-between"><span>${this._fmt(Math.min(...v), 0)}°</span><span>${this._fmt(Math.max(...v), 0)}°</span></div>`;
    }
    const w = this._val(ctx, "wind"), b = this._val(ctx, "wind_bearing");
    const wind = c.show_attributes && w !== null ? `<div class="row sub" style="gap:4px">${wfWindArrow(b, 16, "var(--wf-fg2)")}<span>${this._fmt(w, 0)} ${wfEsc(u.w)}</span></div>` : "";
    return `<div class="row">${this._icon(cond, this._isNight(cond), Math.min(c.icon_size, 44), this._anim, "main")}<div><div class="temp" style="font-size:${(2.2 * c.temp_scale).toFixed(2)}em">${this._fmt(this._val(ctx, "temperature"), 1)}<sup>${wfEsc(u.t)}</sup></div><div class="cond">${wfEsc(this._condName(cond))}</div></div><div class="grow">${spark}</div>${wind}</div>`;
  }

  _render() {
    if (!this.shadowRoot) return;
    const ae = this.shadowRoot.activeElement;
    if (ae && ae.classList && ae.classList.contains("srng")) this._refocus = true;  // Fokus des Reglers über das Neuzeichnen retten
    const c = this._cfg, h = this._hass;
    let inner = "", under = "", style = "";
    const cardClass = c.background === "sky" ? "sky" : "theme" + (c.scheme === "light" || c.scheme === "dark" ? " f-" + c.scheme : "");
    if (!c.entity) inner = `<div class="empty">${this._t("no_entity")}</div>`;
    else if (!h) inner = `<div class="empty">${this._t("loading")}</div>`;
    else {
      const ctx = this._ctx(), st = ctx.base;
      if (!st || st.state === "unavailable" || (st.state === "unknown" && !st.attributes.temperature)) {
        inner = `<div class="empty">${this._t("no_data")}${st ? "" : ": " + wfEsc(c.entity)}</div>`;
      } else {
        const night = this._isNight(st.state);
        if (c.background === "sky") style = `--wf-bg:${this._skyBg(st.state, night)};`;
        const layouts = { chart: "_layoutChart", compact: "_layoutCompact", tiles: "_layoutTiles", minimal: "_layoutMinimal" };
        inner = this[layouts[c.layout]](ctx) + (c.layout === "minimal" ? "" : this._sec("footer", this._qualityHTML(ctx)));
        under = (c.sun_bg ? this._sunBgHTML(st.state, night) : "") + (c.clouds ? this._cloudsHTML() : "");
      }
    }
    this.shadowRoot.innerHTML = `<style>${this._style()}</style><ha-card class="card ${cardClass}" style="${style}">${under}<div class="in">${inner}</div></ha-card>`;
    const root = this.shadowRoot;
    root.querySelectorAll(".chip").forEach((b) => b.addEventListener("click", (e) => { this._view = e.currentTarget.dataset.view; this._syncSubs(); this._render(); }));
    const setMode = (m, focus) => { if (m === this._mode) return; this._mode = m; this._refocus = !!focus; this._syncSubs(); this._render(); };
    root.querySelectorAll(".sl").forEach((b) => b.addEventListener("click", (e) => setMode(e.currentTarget.dataset.mode, false)));
    const rng = root.querySelector(".srng");
    if (rng) rng.addEventListener("change", (e) => setMode(["station", "both", "online"][Number(e.target.value)] || "both", true));
    if (this._refocus) { const r2 = root.querySelector(".srng"); if (r2) { r2.focus(); this._refocus = false; } }
  }
}

/* ===================================================================== Editor */
/* ======================================================================== Editor */
const WF_PRESETS = {
  few: ["humidity", "pressure", "wind"],
  standard: WF_DEFAULTS.attributes.slice(),
  many: [...WF_DEFAULTS.attributes, "apparent_temperature", "cloud_coverage", "precip_prob", "rain_last_24h", "daylight_hours", "wind_bearing"],
  all: WF_ATTRS.slice(),
};
const WF_ED_TABS = ["wizard", "view", "values", "design", "fine", "std"];
const WF_ED_STEPS = ["welcome", "source", "view", "values", "design", "done"];
const WF_LS_KEY = "weather-fusion-card-defaults";
const WF_CARD_ONLY = ["type", "entity", "irradiance_entity"]; // gehören zur einzelnen Karte, nicht zum Standard
function wfCacheGet() {
  try { const v = JSON.parse(localStorage.getItem(WF_LS_KEY) || "null"); return v && typeof v === "object" && !Array.isArray(v) ? v : null; } catch (e) { return null; }
}
function wfCacheSet(v) {
  try { if (v) localStorage.setItem(WF_LS_KEY, JSON.stringify(v)); else localStorage.removeItem(WF_LS_KEY); } catch (e) { /* Speicher nicht verfügbar */ }
}
const wfStripCard = (cfg) => Object.fromEntries(Object.entries(cfg || {}).filter(([k]) => !WF_CARD_ONLY.includes(k)));
// Nur Abweichungen von den Werkseinstellungen -> übersichtliches YAML
function wfDiff(cfg, always) {
  const out = {};
  Object.entries(cfg).forEach(([k, v]) => {
    if (always.includes(k) || JSON.stringify(v) !== JSON.stringify(WF_DEFAULTS[k])) { if (v !== "" && v !== undefined) out[k] = v; }
  });
  return out;
}
const WF_SVG_CSS = 'fill="currentColor"';
// Schematische Vorschaubilder (96×64) für Layout und Datenquelle
const WF_THUMBS = {
  chart: `<svg viewBox="0 0 96 64" aria-hidden="true"><circle cx="14" cy="13" r="7" ${WF_SVG_CSS} opacity=".35"/><rect x="26" y="8" width="24" height="10" rx="2" ${WF_SVG_CSS} opacity=".85"/><rect x="62" y="7" width="28" height="3" rx="1.5" ${WF_SVG_CSS} opacity=".35"/><rect x="62" y="13" width="28" height="3" rx="1.5" ${WF_SVG_CSS} opacity=".35"/><rect x="62" y="19" width="28" height="3" rx="1.5" ${WF_SVG_CSS} opacity=".35"/><path d="M6 44 Q24 30 40 37 T90 32 V50 H6Z" ${WF_SVG_CSS} opacity=".25"/><path d="M6 44 Q24 30 40 37 T90 32" fill="none" stroke="currentColor" stroke-width="2"/>${[12, 30, 48, 66, 84].map((x) => `<circle cx="${x}" cy="57" r="3.5" ${WF_SVG_CSS} opacity=".5"/>`).join("")}</svg>`,
  compact: `<svg viewBox="0 0 96 64" aria-hidden="true"><circle cx="14" cy="13" r="7" ${WF_SVG_CSS} opacity=".35"/><rect x="26" y="8" width="24" height="10" rx="2" ${WF_SVG_CSS} opacity=".85"/>${[28, 36, 44, 52].map((y) => `<circle cx="10" cy="${y}" r="2.5" ${WF_SVG_CSS} opacity=".5"/><rect x="18" y="${y - 1.5}" width="32" height="3" rx="1.5" ${WF_SVG_CSS} opacity=".35"/><rect x="66" y="${y - 1.5}" width="24" height="3" rx="1.5" ${WF_SVG_CSS} opacity=".6"/>`).join("")}</svg>`,
  tiles: `<svg viewBox="0 0 96 64" aria-hidden="true">${[6, 35, 64].map((x, i) => [6, 34].map((y) => `<rect x="${x}" y="${y}" width="26" height="24" rx="4" ${WF_SVG_CSS} opacity="${(i + y) % 2 ? ".35" : ".55"}"/>`).join("")).join("")}</svg>`,
  minimal: `<svg viewBox="0 0 96 64" aria-hidden="true"><circle cx="48" cy="14" r="8" ${WF_SVG_CSS} opacity=".35"/><rect x="26" y="26" width="44" height="14" rx="3" ${WF_SVG_CSS} opacity=".85"/><rect x="34" y="44" width="28" height="3" rx="1.5" ${WF_SVG_CSS} opacity=".35"/>${[24, 40, 56, 72].map((x) => `<circle cx="${x}" cy="57" r="3" ${WF_SVG_CSS} opacity=".45"/>`).join("")}</svg>`,
  station: `<svg viewBox="0 0 96 64" aria-hidden="true"><rect x="42" y="6" width="12" height="38" rx="6" ${WF_SVG_CSS} opacity=".3"/><rect x="45" y="14" width="6" height="30" rx="3" ${WF_SVG_CSS} opacity=".9"/><circle cx="48" cy="48" r="10" ${WF_SVG_CSS} opacity=".9"/></svg>`,
  both: `<svg viewBox="0 0 96 64" aria-hidden="true"><rect x="20" y="8" width="9" height="32" rx="4.5" ${WF_SVG_CSS} opacity=".3"/><rect x="22" y="14" width="5" height="26" rx="2.5" ${WF_SVG_CSS} opacity=".9"/><circle cx="24.5" cy="44" r="8" ${WF_SVG_CSS} opacity=".9"/><circle cx="58" cy="30" r="9" ${WF_SVG_CSS} opacity=".4"/><circle cx="70" cy="27" r="11" ${WF_SVG_CSS} opacity=".4"/><circle cx="80" cy="33" r="7" ${WF_SVG_CSS} opacity=".4"/><rect x="50" y="32" width="37" height="9" rx="4.5" ${WF_SVG_CSS} opacity=".4"/></svg>`,
  online: `<svg viewBox="0 0 96 64" aria-hidden="true"><circle cx="38" cy="34" r="10" ${WF_SVG_CSS} opacity=".55"/><circle cx="52" cy="29" r="14" ${WF_SVG_CSS} opacity=".55"/><circle cx="66" cy="35" r="9" ${WF_SVG_CSS} opacity=".55"/><rect x="28" y="35" width="48" height="10" rx="5" ${WF_SVG_CSS} opacity=".55"/></svg>`,
};

class WeatherFusionCardEditor extends HTMLElement {
  constructor() {
    super();
    this._config = {}; this._elSel = "temp"; this._tab = "wizard"; this._step = 0;
    this._panes = {}; this._formEls = []; this._msg = ""; this._sure = ""; this._udef = undefined; this._udefServer = false;
    this.addEventListener("click", (ev) => {
      const b = ev.target && ev.target.closest ? ev.target.closest("[data-act],[data-pick]") : null;
      if (!b || !this.contains(b)) return;
      if (b.dataset.pick) this._pick(b.dataset.pick, b.dataset.v);
      else this._act(b.dataset.act, b.dataset.v);
    });
  }
  setConfig(config) {
    const c = { ...WF_DEFAULTS, ...config };
    if (typeof c.animations === "boolean") c.animations = c.animations ? "normal" : "off";
    c.attributes = (Array.isArray(c.attributes) ? c.attributes : []).map((k) => (k === "rain_24h" ? "rain_next_24h" : k));
    if (config && config.forecast_rows === undefined && config.show_wind === false) c.forecast_rows = [];
    delete c.show_wind;
    c.elements = c.elements && typeof c.elements === "object" ? c.elements : {};
    this._config = c;
    this._update(true);
  }
  set hass(h) {
    const first = !this._hass;
    this._hass = h;
    if (first) this._loadDefaults();
    this._update(false);
  }
  _lang() { const l = ((this._hass && this._hass.locale && this._hass.locale.language) || "en").slice(0, 2); return l === "de" ? "de" : "en"; }
  _t(k) { return (WF_TXT[this._lang()] || WF_TXT.en)[k] || WF_TXT.en[k] || k; }
  _f(k, o) { return Object.entries(o).reduce((s, [a, b]) => s.replace("{" + a + "}", () => String(b)), this._t(k)); }
  _scheme() {
    const s = this._config.scheme;
    if (s === "light" || s === "dark") return s;
    return this._hass && this._hass.themes && this._hass.themes.darkMode ? "dark" : "light";
  }

  /* ---------------- Formulare (ha-form) ---------------- */
  _fs() {
    const t = (k) => this._t(k);
    const sel = (name, prefix, keys) => ({ name, selector: { select: { mode: "dropdown", options: keys.map((k) => ({ value: k, label: t(prefix + k) })) } } });
    return {
      sel,
      multi: (name, keys) => ({ name, selector: { select: { multiple: true, mode: "list", options: keys.map((k) => ({ value: k, label: t(k) })) } } }),
      bool: (name) => ({ name, selector: { boolean: {} } }),
      box: (name, min, max) => ({ name, selector: { number: { min, max, mode: "box" } } }),
      slider: (name, min, max, step) => ({ name, selector: { number: { min, max, step, mode: "slider" } } }),
      grid: (schema) => ({ type: "grid", name: "", schema }),
    };
  }
  _sEntity() { const f = this._fs(); return [{ name: "entity", required: true, selector: { entity: { domain: "weather" } } }, f.bool("show_source_slider")]; }
  _sForecastMini() {
    const f = this._fs(), t = (k) => this._t(k);
    return [f.grid([{ name: "forecast_type", selector: { select: { mode: "dropdown", options: [{ value: "hourly", label: t("hourly") }, { value: "daily", label: t("daily") }] } } }, f.sel("daily_label", "dl_", ["weekday", "date", "both"])])];
  }
  _sForecast() { const f = this._fs(); return [...this._sForecastMini(), f.grid([f.box("forecast_count", 3, 24), f.box("hourly_step", 1, 12)])]; }
  _sShow() { const f = this._fs(); return [f.grid([f.bool("show_current"), f.bool("show_attributes"), f.bool("show_forecast"), f.bool("show_quality"), f.bool("show_toggle"), f.bool("show_sun_arc")])]; }
  _sValues() {
    const f = this._fs();
    return [f.multi("attributes", WF_ATTRS), f.multi("forecast_rows", WF_FC_ROWS),
      f.grid([f.sel("attr_style", "as_", ["list", "stacked", "chips"]), f.sel("attr_position", "ap_", ["auto", "side", "below"]), f.box("attr_columns", 0, 6)]),
      { name: "irradiance_entity", selector: { entity: { domain: "sensor" } } }];
  }
  _sAnim() { const f = this._fs(); return [f.sel("animations", "an_", WF_ANIM)]; }
  _sDesignMore() {
    const f = this._fs();
    return [f.sel("background", "bg_", ["theme", "sky"]), ...this._sAnim(), f.grid([f.bool("clouds"), f.bool("sun_bg")]), f.slider("cloud_opacity", 0.1, 1, 0.05)];
  }
  _sSizes() {
    const f = this._fs();
    return [f.sel("font", "f_", ["ha", "system", "rounded", "serif", "mono", "condensed"]), f.slider("font_scale", 0.7, 1.6, 0.05), f.sel("spacing", "s_", ["tight", "normal", "airy"]),
      f.slider("temp_scale", 0.6, 2, 0.05),
      f.grid([f.box("radius", 0, 40), f.box("icon_size", 24, 140), f.box("forecast_icon_size", 0, 80), f.box("chart_height", 80, 260)]),
      f.grid([{ name: "accent_color", selector: { text: {} } }, { name: "rain_color", selector: { text: {} } }])];
  }

  /* ---- Formular „Einzelne Elemente“ ---- */
  _elLabel(id) {
    return id.startsWith("val:") ? `${this._t("elg_single")}: ${this._t(id.slice(4))}` : this._t("el_" + id);
  }
  _elOptions() {
    const out = [];
    for (const g of WF_EL_GROUPS)
      for (const id of Object.keys(WF_ELEMENTS).filter((k) => WF_ELEMENTS[k].g === g)) out.push({ value: id, label: `${this._t("elg_" + g)} · ${this._t("el_" + id)}` });
    for (const k of WF_ATTRS) out.push({ value: "val:" + k, label: `${this._t("elg_single")} · ${this._t(k)}` });
    return out;
  }
  _elSchema() {
    const t = (k) => this._t(k), def = wfElDef(this._elSel);
    const sel = (name, prefix, keys) => ({ name, selector: { select: { mode: "dropdown", options: keys.map((k) => ({ value: k, label: t(prefix + k) })) } } });
    const schema = [{ name: "element", selector: { select: { mode: "dropdown", options: this._elOptions() } } }];
    if (!def) return schema;
    const P = WF_EL_PROPS[def.k].filter((p) => p !== "order" || def.ord);
    const has = (p) => P.includes(p);
    if (has("show")) schema.push({ name: "show", selector: { boolean: {} } });
    if (has("size")) schema.push({ name: "size", selector: { number: { min: 0.4, max: 3, step: 0.05, mode: "slider" } } });
    const row = [];
    if (has("font")) row.push(sel("font", "f_", ["default", "system", "rounded", "serif", "mono", "condensed"]));
    if (has("weight")) row.push(sel("weight", "w_", ["default", "light", "normal", "medium", "bold"]));
    if (row.length) schema.push({ type: "grid", name: "", schema: row });
    const row2 = [];
    if (has("color")) row2.push({ name: "color", selector: { text: {} } });
    if (has("align")) row2.push(sel("align", "al_", ["default", "left", "center", "right"]));
    if (row2.length) schema.push({ type: "grid", name: "", schema: row2 });
    if (has("caps")) schema.push({ name: "caps", selector: { boolean: {} } });
    if (has("pack") && typeof WF_PACKS !== "undefined") schema.push(sel("pack", "pk_", ["default", ...WF_PACK_IDS]));
    if (has("design")) schema.push(sel("design", "id_", ["default", ...WF_ICON_DESIGNS]));
    if (has("order")) schema.push({ name: "order", selector: { number: { min: 0, max: 99, mode: "box" } } });
    schema.push({ name: "reset", selector: { boolean: {} } });
    return schema;
  }
  _elData() {
    const o = (this._config.elements || {})[this._elSel] || {};
    return { element: this._elSel, show: o.show !== false, size: o.size ?? 1, font: o.font || "default", weight: o.weight || "default", color: o.color || "", align: o.align || "default",
      caps: !!o.caps, pack: o.pack || "default", design: o.design || "default", order: o.order || 0, reset: false };
  }
  _elChanged(v) {
    if (v.element !== this._elSel) { this._elSel = v.element; this._update(true); return; }
    const elements = { ...(this._config.elements || {}) };
    if (v.reset) delete elements[this._elSel];
    else {
      const o = {};
      if (v.show === false) o.show = false;
      if (v.size !== undefined && Number(v.size) !== 1) o.size = Number(v.size);
      if (v.font && v.font !== "default") o.font = v.font;
      if (v.weight && v.weight !== "default") o.weight = v.weight;
      if (v.color && String(v.color).trim()) o.color = String(v.color).trim();
      if (v.align && v.align !== "default") o.align = v.align;
      if (v.caps) o.caps = true;
      if (v.pack && v.pack !== "default") o.pack = v.pack;
      if (v.design && v.design !== "default") o.design = v.design;
      if (Number(v.order) > 0) o.order = Number(v.order);
      if (Object.keys(o).length) elements[this._elSel] = o; else delete elements[this._elSel];
    }
    this._emit({ ...this._config, elements });
    if (v.reset) { this._config = { ...this._config, elements }; this._update(true); }
  }

  _emit(cfg) {
    this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: wfDiff(cfg, ["type", "entity", "layout"]) }, bubbles: true, composed: true }));
  }
  _set(patch) {
    this._config = { ...this._config, ...patch };
    this._emit(this._config);
    this._update(true);
  }
  _label(schema) {
    if (!schema.name) return "";
    return this._t("e_" + schema.name) !== "e_" + schema.name ? this._t("e_" + schema.name) : this._t("p_" + schema.name);
  }

  /* ---------------- Vorschaubilder und Auswahlkarten ---------------- */
  _ico(cond, size, o) { return wfIcon(cond, false, size, 0, o); }
  _cards(name, items, cur, cols) {
    return `<div class="wfe-grid" style="--cols:${cols}">` + items.map((i) =>
      `<button type="button" class="wfe-opt${i.value === cur ? " on" : ""}" data-pick="${name}" data-v="${wfEsc(i.value)}" aria-pressed="${i.value === cur}">` +
      `<span class="wfe-pv ${i.cls || ""}">${i.html}</span>` + (i.html2 ? `<span class="wfe-pv ${i.cls2 || ""}">${i.html2}</span>` : "") +
      `<span class="wfe-lb">${wfEsc(i.label)}</span>${i.sub ? `<span class="wfe-sb">${wfEsc(i.sub)}</span>` : ""}</button>`).join("") + `</div>`;
  }
  _layoutHTML() {
    const t = (k) => this._t(k), cur = this._config.layout;
    return this._cards("layout", ["chart", "compact", "tiles", "minimal"].map((k) => ({ value: k, label: t("layout_" + k), sub: t("ed_lyd_" + k), html: WF_THUMBS[k], cls: "th" })), cur, 2);
  }
  _sourceHTML() {
    const t = (k) => this._t(k), cur = this._config.source_mode;
    return this._cards("source_mode", ["station", "both", "online"].map((k) => ({ value: k, label: t("mode_" + k), sub: t("ed_md_" + k), html: WF_THUMBS[k], cls: "th" })), cur, 3);
  }
  _packHTML() {
    const t = (k) => this._t(k), cur = this._config.pack;
    const conds = ["sunny", "partlycloudy", "cloudy", "rainy", "snowy", "lightning-rainy"];
    const strip = (pack, scheme) => conds.map((c) => this._ico(c, 26, { pack, scheme })).join("");
    return this._cards("pack", WF_PACK_IDS.map((k) => ({ value: k, label: t("pk_" + k), html: strip(k, "light"), cls: "l", html2: strip(k, "dark"), cls2: "d" })), cur, 2);
  }
  _schemeHTML() {
    const t = (k) => this._t(k), cur = this._config.scheme, pack = this._config.pack, eff = this._scheme();
    const ic = (s) => this._ico("partlycloudy", 30, { pack, scheme: s });
    return this._cards("scheme", [
      { value: "auto", label: t("sc_auto"), html: ic("light") + ic("dark"), cls: "split" },
      { value: "light", label: t("sc_light"), html: ic("light"), cls: "l" },
      { value: "dark", label: t("sc_dark"), html: ic("dark"), cls: "d" },
    ], cur, 3);
  }
  _styleHTML(name, keys, prefix, cond, optKey) {
    const t = (k) => this._t(k), pack = this._config.pack, eff = this._scheme(), cur = this._config[name];
    const cls = eff === "dark" ? "d" : "l";
    return this._cards(name, keys.map((k) => ({ value: k, label: t(prefix + k), cls,
      html: this._ico(cond, 40, k === "auto" ? { pack, scheme: eff } : { pack, scheme: eff, [optKey]: k }) })), cur, 3);
  }
  _presetHTML(inTab) {
    const t = (k) => this._t(k), cur = [...(this._config.attributes || [])].sort().join(",");
    const items = ["few", "standard", "many", "all"].map((k) => ({ k, n: WF_PRESETS[k].length, on: [...WF_PRESETS[k]].sort().join(",") === cur }));
    const custom = !items.some((i) => i.on);
    return `<div class="wfe-grid" style="--cols:2">` + items.map((i) =>
      `<button type="button" class="wfe-opt${i.on ? " on" : ""}" data-act="preset" data-v="${i.k}" aria-pressed="${i.on}"><span class="wfe-lb">${wfEsc(t("ed_pr_" + i.k))}</span><span class="wfe-sb">${wfEsc(this._f("ed_n_values", { n: i.n }))}</span></button>`).join("") + `</div>` +
      `<div class="wfe-hint">${wfEsc(custom ? this._f(inTab ? "ed_pr_custom_tab" : "ed_pr_custom", { n: (this._config.attributes || []).length }) : t(inTab ? "ed_pr_hint_tab" : "ed_pr_hint"))}</div>`;
  }
  _statusHTML() {
    const c = this._config, t = (k) => this._t(k);
    const st = c.entity && this._hass && this._hass.states ? this._hass.states[c.entity] : null;
    const link = `<a class="wfe-link" href="/config/integrations/integration/weather_fusion" target="_blank" rel="noopener">${wfEsc(t("ed_st_open"))}</a>`;
    if (!st || st.state === "unavailable") return `<div class="wfe-note warn">${wfEsc(t("ed_st_none"))}</div>`;
    const a = st.attributes || {};
    if (!a.quality && !a.wf_entry) return `<div class="wfe-note">${wfEsc(t("ed_st_foreign"))}</div>`;
    const src = a.sources && typeof a.sources === "object" ? a.sources : {};
    const nSt = Object.values(src).filter((v) => v === "station").length;
    const provs = Array.isArray(a.providers_used) ? a.providers_used.length : 0;
    const qt = this._t("q_" + a.quality), q = qt.startsWith("q_") ? String(a.quality || "") : qt;
    const rows = [this._f("ed_st_ok", { q })];
    rows.push(this._f("ed_st_station", { n: nSt }), this._f("ed_st_prov", { n: provs }));
    if (a.best_provider) rows.push(this._f("ed_st_best", { p: String(a.best_provider) }));
    return `<div class="wfe-note ok"><ul>${rows.map((r) => `<li>${wfEsc(r)}</li>`).join("")}</ul><div class="wfe-sb">${wfEsc(t("ed_st_hint"))}</div>${link}</div>`;
  }
  _summaryHTML() {
    const c = this._config, t = (k) => this._t(k);
    const rows = [[t("ed_sum_source"), t("mode_" + c.source_mode)], [t("ed_sum_layout"), t("layout_" + c.layout)], [t("ed_sum_view"), t(c.forecast_type === "daily" ? "daily" : "hourly")],
      [t("ed_sum_values"), this._f("ed_n_values", { n: (c.attributes || []).length })], [t("ed_sum_pack"), t("pk_" + c.pack)], [t("ed_sum_scheme"), t("sc_" + c.scheme)]];
    return `<dl class="wfe-sum">${rows.map(([k, v]) => `<dt>${wfEsc(k)}</dt><dd>${wfEsc(v)}</dd>`).join("")}</dl>`;
  }
  _btn(act, text, cls, v) { return `<button type="button" class="wfe-btn ${cls || ""}" data-act="${act}"${v !== undefined ? ` data-v="${wfEsc(v)}"` : ""}>${wfEsc(text)}</button>`; }
  _doneHTML() {
    return `${this._summaryHTML()}<div class="wfe-row">${this._btn("save-default", this._t("ed_std_save"), "")}</div>${this._msgHTML()}`;
  }
  _msgHTML() { return this._msg ? `<div class="wfe-note ok" role="status">${wfEsc(this._msg)}</div>` : ""; }
  _stdHTML() {
    const t = (k) => this._t(k), have = !!this._udef;
    let reset;
    if (this._sure) reset = `<div class="wfe-note warn">${wfEsc(t("ed_std_sure"))}<div class="wfe-row">${this._btn("sure-yes", t("ed_std_yes"), "danger")}${this._btn("sure-no", t("ed_std_no"), "")}</div></div>`;
    else reset = `<div class="wfe-row">${this._btn("reset-all", t("ed_std_reset_all"), "")}${this._btn("reset-el", t("ed_std_reset_el"), "")}</div>`;
    return `<div class="wfe-sb">${wfEsc(t("ed_std_intro"))}</div><h4>${wfEsc(t("ed_h_reset"))}</h4><div class="wfe-sb">${wfEsc(t("ed_std_factory_note"))}</div>${reset}` +
      `<h4>${wfEsc(t("ed_h_mine"))}</h4><div class="wfe-sb">${wfEsc(have ? t("ed_std_have") : t("ed_std_none"))}</div>` +
      `<div class="wfe-row">${this._btn("save-default", t("ed_std_save"), "")}${have ? this._btn("load-default", t("ed_std_load"), "") + this._btn("del-default", t("ed_std_del"), "") : ""}</div>${this._msgHTML()}`;
  }

  /* ---------------- Aufbau: Reiter und Assistent ---------------- */
  _defs(name) {
    const H = (k) => ({ h: k });
    switch (name) {
      case "view": return [H("ed_h_source"), { html: () => this._statusHTML(), live: true }, { html: () => this._sourceHTML() }, { form: () => this._sEntity() },
        H("ed_h_layout"), { html: () => this._layoutHTML() }, H("ed_h_forecast"), { form: () => this._sForecast() }];
      case "values": return [H("ed_h_presets"), { html: () => this._presetHTML(true) }, H("ed_h_show"), { form: () => this._sShow() }, H("ed_h_valuelist"), { form: () => this._sValues() }];
      case "design": return [H("ed_h_pack"), { html: () => this._packHTML() }, H("ed_h_scheme"), { html: () => this._schemeHTML() },
        H("ed_h_cloud"), { html: () => this._styleHTML("cloud_style", ["auto", ...WF_CLOUD_STYLES], "cs_", "cloudy", "cloud") },
        H("ed_h_sun"), { html: () => this._styleHTML("sun_style", ["auto", ...WF_SUN_STYLES], "ss_", "sunny", "sun") },
        H("ed_h_icondesign"), { html: () => this._styleHTML("icon_design", ["auto", ...WF_ICON_DESIGNS], "id_", "partlycloudy", "design") },
        H("ed_h_more"), { form: () => this._sDesignMore() }];
      case "fine": return [{ text: "ed_i_fine" }, H("ed_h_sizes"), { form: () => this._sSizes() }, H("ed_h_elements"), { text: "el_hint" },
        { form: () => this._elSchema(), data: () => this._elData(), change: (v) => this._elChanged(v), label: (s) => (s.name === "element" ? this._t("p_element") : this._label(s)) }];
      case "std": return [{ html: () => this._stdHTML() }];
      case "w0": return [{ html: () => `<h3>${wfEsc(this._t("ed_w0_t"))}</h3><p>${wfEsc(this._t("ed_w0_p1"))}</p><p>${wfEsc(this._t("ed_w0_p2"))}</p><p>${wfEsc(this._t("ed_w0_p3"))}</p><div class="wfe-sb">${wfEsc(this._t("ed_w0_steps"))}</div>` }];
      case "w1": return [{ text: "ed_i_source" }, { html: () => this._statusHTML(), live: true }, { html: () => this._sourceHTML() }, { form: () => this._sEntity() }];
      case "w2": return [{ text: "ed_i_view" }, { html: () => this._layoutHTML() }, { form: () => this._sForecastMini() }];
      case "w3": return [{ text: "ed_i_values" }, { html: () => this._presetHTML() }];
      case "w4": return [{ text: "ed_i_design" }, H("ed_h_pack"), { html: () => this._packHTML() }, H("ed_h_scheme"), { html: () => this._schemeHTML() }, { form: () => this._sAnim() }];
      case "w5": return [{ text: "ed_i_done" }, { html: () => this._doneHTML() }];
      default: return [];
    }
  }
  _build(name) {
    if (this._panes[name]) return this._panes[name];
    const el = document.createElement("div");
    el.className = "wfe-pane";
    const blocks = this._defs(name).map((def) => {
      let node;
      if (def.form) {
        node = document.createElement("ha-form");
        node.addEventListener("value-changed", (ev) => {
          ev.stopPropagation();
          if (def.change) def.change(ev.detail.value);
          else { this._config = { ...this._config, ...ev.detail.value }; this._emit(this._config); this._update(true); }
        });
        this._formEls.push(node);
      } else node = document.createElement(def.h ? "h4" : "div");
      if (def.text) node.className = "wfe-sb";
      el.appendChild(node);
      return { def, node };
    });
    this._panes[name] = { el, blocks, fresh: true };
    return this._panes[name];
  }
  _fill(pane, full) {
    if (pane.fresh) { full = true; pane.fresh = false; }
    for (const { def, node } of pane.blocks) {
      if (def.h) node.textContent = this._t(def.h);
      else if (def.text) node.textContent = this._t(def.text);
      else if (def.html) {
        if (full || def.live) { const s = def.html(); if (node.__s !== s) { node.innerHTML = s; node.__s = s; } }
      } else if (def.form) {
        node.hass = this._hass;
        if (full) {
          node.data = def.data ? def.data() : this._config;
          node.schema = def.form();
          node.computeLabel = def.label || ((s) => this._label(s));
        }
      }
    }
  }
  _ensureRoot() {
    if (this._root) return;
    const css = document.createElement("style");
    css.textContent = `
.wfe{display:block;color:var(--primary-text-color)}
.wfe *{box-sizing:border-box}
.wfe h3{margin:0 0 8px;font-size:18px;font-weight:600}
.wfe h4{margin:16px 0 8px;font-size:14px;font-weight:600}
.wfe p{margin:0 0 8px;line-height:1.4}
.wfe-nav{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px;padding-bottom:10px;border-bottom:1px solid var(--divider-color,#8884)}
.wfe-tab{border:1px solid var(--divider-color,#8886);background:transparent;color:inherit;border-radius:18px;padding:6px 12px;cursor:pointer;font:inherit;font-size:13px}
.wfe-tab.on{background:var(--primary-color,#03a9f4);color:var(--text-primary-color,#fff);border-color:transparent}
.wfe-pane[hidden],.wfe-wiz[hidden]{display:none}
.wfe-sb{font-size:12.5px;opacity:.75;line-height:1.4;margin:2px 0 8px}
.wfe-hint{font-size:12.5px;opacity:.75;margin:6px 0}
.wfe-grid{display:grid;grid-template-columns:repeat(var(--cols,2),minmax(0,1fr));gap:8px;margin:4px 0 10px}
.wfe-opt{display:flex;flex-direction:column;align-items:stretch;gap:4px;text-align:center;border:1px solid var(--divider-color,#8886);background:var(--card-background-color,transparent);color:inherit;border-radius:10px;padding:6px;cursor:pointer;font:inherit}
.wfe-opt:hover{border-color:var(--primary-color,#03a9f4)}
.wfe-opt.on{outline:2px solid var(--primary-color,#03a9f4);outline-offset:-1px;background:color-mix(in srgb,var(--primary-color,#03a9f4) 10%,transparent)}
.wfe-lb{font-size:13px;font-weight:500}
.wfe-opt .wfe-sb{margin:0;font-size:11.5px}
.wfe-pv{display:flex;justify-content:center;align-items:center;gap:1px;min-height:40px;border-radius:7px;padding:3px;overflow:hidden}
.wfe-pv svg{display:block;max-width:100%;height:auto}
.wfe-pv.th{color:var(--primary-text-color);min-height:0;padding:2px 4px}
.wfe-pv.th svg{width:100%;height:60px}
.wfe-pv.l{background:#f4f6f9;color:#37474f;--wf-fg:#37474f;--wf-fg2:#78909c}
.wfe-pv.d{background:#1f2430;color:#e8eaed;--wf-fg:#e8eaed;--wf-fg2:#9aa3b2}
.wfe-pv.split{background:linear-gradient(90deg,#f4f6f9 50%,#1f2430 50%);justify-content:space-around}
.wfe-note{border:1px solid var(--divider-color,#8886);border-radius:8px;padding:8px 10px;margin:6px 0 10px;font-size:13px;line-height:1.4}
.wfe-note.ok{border-color:#3fae4977;background:#3fae4912}
.wfe-note.warn{border-color:#f5a62377;background:#f5a62314}
.wfe-note ul{margin:0 0 6px;padding-left:18px}
.wfe-link{color:var(--primary-color,#03a9f4);font-size:13px}
.wfe-row{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}
.wfe-btn{border:1px solid var(--primary-color,#03a9f4);background:transparent;color:var(--primary-color,#03a9f4);border-radius:8px;padding:8px 14px;cursor:pointer;font:inherit;font-size:13px}
.wfe-btn.primary{background:var(--primary-color,#03a9f4);color:var(--text-primary-color,#fff)}
.wfe-btn.danger{border-color:#e53935;color:#e53935}
.wfe-btn[disabled]{opacity:.4;cursor:default}
.wfe-sum{display:grid;grid-template-columns:auto 1fr;gap:4px 12px;margin:8px 0 12px;font-size:13px}
.wfe-sum dt{opacity:.7}.wfe-sum dd{margin:0;font-weight:500}
.wfe-head{display:flex;justify-content:space-between;align-items:center;margin:0 0 8px;font-size:13px}
.wfe-head b{font-weight:600}
.wfe-foot{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:14px 0 4px}
.wfe-dots{display:flex;gap:6px}
.wfe-dot{width:12px;height:12px;border-radius:50%;border:1px solid var(--divider-color,#8888);background:transparent;padding:0;cursor:pointer}
.wfe-dot.done{background:color-mix(in srgb,var(--primary-color,#03a9f4) 45%,transparent)}
.wfe-dot.on{background:var(--primary-color,#03a9f4);border-color:var(--primary-color,#03a9f4)}`;
    this._root = document.createElement("div");
    this._root.className = "wfe";
    this._nav = document.createElement("div"); this._nav.className = "wfe-nav";
    this._body = document.createElement("div");
    this._wiz = document.createElement("div"); this._wiz.className = "wfe-wiz";
    this._wizHead = document.createElement("div"); this._wizHead.className = "wfe-head";
    this._wizBody = document.createElement("div");
    this._wizFoot = document.createElement("div"); this._wizFoot.className = "wfe-foot";
    this._wiz.append(this._wizHead, this._wizBody, this._wizFoot);
    this._body.appendChild(this._wiz);
    this._root.append(css, this._nav, this._body);
    this.appendChild(this._root);
  }
  _renderNav() {
    const h = WF_ED_TABS.map((k) => `<button type="button" class="wfe-tab${k === this._tab ? " on" : ""}" data-act="tab" data-v="${k}" aria-pressed="${k === this._tab}">${wfEsc(this._t("ed_tab_" + k))}</button>`).join("");
    if (this._nav.__s !== h) { this._nav.innerHTML = h; this._nav.__s = h; }
  }
  _renderWizChrome() {
    const n = WF_ED_STEPS.length, i = this._step, t = (k) => this._t(k);
    const names = ["ed_w0_t", "ed_s_source", "ed_s_view", "ed_s_values", "ed_s_design", "ed_s_done"];
    this._wizHead.innerHTML = `<span>${wfEsc(this._f("ed_step", { n: i + 1, m: n }))}</span><b>${wfEsc(t(names[i]))}</b>`;
    const dots = WF_ED_STEPS.map((s, k) => `<button type="button" class="wfe-dot${k === i ? " on" : k < i ? " done" : ""}" data-act="step" data-v="${k}" title="${wfEsc(t(names[k]))}" aria-label="${wfEsc(t(names[k]))}"></button>`).join("");
    const back = i > 0 ? this._btn("back", t("ed_back"), "") : `<span></span>`;
    const next = i < n - 1 ? this._btn("next", i === 0 ? t("ed_start") : t("ed_next"), "primary") : this._btn("finish", t("ed_finish"), "primary");
    const s = `${back}<div class="wfe-dots">${dots}</div>${next}`;
    if (this._wizFoot.__s !== s) { this._wizFoot.innerHTML = s; this._wizFoot.__s = s; }
  }
  _show() {
    this._ensureRoot();
    const wiz = this._tab === "wizard";
    this._wiz.hidden = !wiz;
    for (const k of ["view", "values", "design", "fine", "std"]) { const p = this._panes[k]; if (p) p.el.hidden = k !== this._tab; }
    if (wiz) {
      const key = "w" + this._step;
      const p = this._build(key);
      if (p.el.parentNode !== this._wizBody) this._wizBody.appendChild(p.el);
      for (let k = 0; k < WF_ED_STEPS.length; k++) { const q = this._panes["w" + k]; if (q) q.el.hidden = k !== this._step; }
    } else {
      const p = this._build(this._tab);
      if (p.el.parentNode !== this._body) this._body.appendChild(p.el);
    }
  }
  _update(full) {
    if (full === undefined) full = true;
    if (!this._config || !this._config.layout) return;  // setConfig noch nicht aufgerufen
    this._ensureRoot();
    this._show();
    this._renderNav();
    if (this._tab === "wizard") { this._renderWizChrome(); this._fill(this._panes["w" + this._step], full); }
    else this._fill(this._panes[this._tab], full);
  }

  /* ---------------- Aktionen ---------------- */
  _pick(name, v) {
    const OK = { layout: ["chart", "compact", "tiles", "minimal"], source_mode: ["station", "both", "online"], pack: WF_PACK_IDS, scheme: ["auto", "light", "dark"],
      cloud_style: ["auto", ...WF_CLOUD_STYLES], sun_style: ["auto", ...WF_SUN_STYLES], icon_design: ["auto", ...WF_ICON_DESIGNS] };
    if (!Object.prototype.hasOwnProperty.call(OK, name) || !OK[name].includes(v)) return;
    this._msg = "";
    this._set({ [name]: v });
  }
  _act(act, v) {
    const n = WF_ED_STEPS.length;
    switch (act) {
      case "tab": if (WF_ED_TABS.includes(v)) { this._tab = v; this._msg = ""; this._sure = ""; this._update(true); } break;
      case "next": this._step = Math.min(n - 1, this._step + 1); this._msg = ""; this._update(true); break;
      case "back": this._step = Math.max(0, this._step - 1); this._msg = ""; this._update(true); break;
      case "step": { const k = Number(v); if (k >= 0 && k < n) { this._step = k; this._msg = ""; this._update(true); } break; }
      case "finish": this._tab = "view"; this._step = 0; this._msg = ""; this._update(true); break;
      case "preset": if (Object.prototype.hasOwnProperty.call(WF_PRESETS, v)) this._set({ attributes: WF_PRESETS[v].slice() }); break;
      case "reset-all": this._sure = "all"; this._update(true); break;
      case "reset-el": this._sure = "el"; this._update(true); break;
      case "sure-no": this._sure = ""; this._update(true); break;
      case "sure-yes": this._doReset(); break;
      case "save-default": this._saveDefault(); break;
      case "load-default": this._applyDefault(); break;
      case "del-default": this._deleteDefault(); break;
    }
  }
  _doReset() {
    const what = this._sure; this._sure = "";
    const keep = { type: this._config.type, entity: this._config.entity };
    if (this._config.irradiance_entity) keep.irradiance_entity = this._config.irradiance_entity;
    if (what === "el") { this._msg = this._t("ed_std_done_reset"); this._set({ elements: {} }); return; }
    this._config = { ...WF_DEFAULTS, ...keep };
    this._msg = this._t("ed_std_done_reset");
    this._emit(this._config);
    this._update(true);
  }
  async _loadDefaults() {
    let cfg = null, ok = false;
    try {
      if (this._hass && this._hass.callWS) {
        const r = await this._hass.callWS({ type: "weather_fusion/defaults_get" });
        cfg = r && r.config && typeof r.config === "object" ? r.config : null; ok = true;
      }
    } catch (e) { ok = false; }
    if (ok) wfCacheSet(cfg); else cfg = wfCacheGet();
    this._udef = cfg; this._udefServer = ok;
    this._update(true);
  }
  async _saveDefault() {
    const cfg = wfDiff(wfStripCard(this._config), ["layout"]);
    let server = false;
    try { await this._hass.callWS({ type: "weather_fusion/defaults_set", config: cfg }); server = true; } catch (e) { server = false; }
    wfCacheSet(cfg);
    this._udef = cfg; this._udefServer = server;
    this._msg = this._t(server ? "ed_std_saved" : "ed_std_saved_local");
    this._update(true);
  }
  async _deleteDefault() {
    try { await this._hass.callWS({ type: "weather_fusion/defaults_set", config: null }); } catch (e) { /* nur lokal löschen */ }
    wfCacheSet(null);
    this._udef = null;
    this._msg = this._t("ed_std_deleted");
    this._update(true);
  }
  _applyDefault() {
    if (!this._udef) return;
    const keep = { type: this._config.type, entity: this._config.entity };
    if (this._config.irradiance_entity) keep.irradiance_entity = this._config.irradiance_entity;
    this._config = { ...WF_DEFAULTS, ...wfStripCard(this._udef), ...keep };
    this._msg = this._t("ed_std_loaded");
    this._emit(this._config);
    this._update(true);
  }
}

if (!customElements.get("weather-fusion-card")) customElements.define("weather-fusion-card", WeatherFusionCard);
if (!customElements.get("weather-fusion-card-editor")) customElements.define("weather-fusion-card-editor", WeatherFusionCardEditor);
window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === "weather-fusion-card")) {
  window.customCards.push({
    type: "weather-fusion-card",
    name: "Weather Fusion Card",
    description: "Station + Online-Prognose: 4 Layouts, Regler Station/Beides/Online, alle Werte wählbar, Wolken-/Sonnen-Designs",
    preview: true,
    documentationURL: "https://github.com/Loewenalexander/weather_fusion",
  });
}
console.info(`%c WEATHER-FUSION-CARD %c ${WF_VERSION} `, "background:#f59e0b;color:#fff;font-weight:bold", "background:#334155;color:#fff");
