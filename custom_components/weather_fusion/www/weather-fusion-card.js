/*
 * Weather Fusion Card  –  gehört zur Integration "Weather Fusion"
 * Eigenständige Karte ohne externe Abhängigkeiten, 4 Layouts, grafischer Editor.
 * Alle Symbole und Grafiken sind eigens gezeichnet (SVG).
 */
const WF_VERSION = "0.3.0";

/* ------------------------------------------------------------------ Texte */
const WF_TXT = {
  de: {
    hourly: "Stündlich", daily: "Täglich", humidity: "Feuchte", pressure: "Luftdruck", wind: "Wind",
    wind_gust: "Böen", cloud_coverage: "Bewölkung", dew_point: "Taupunkt", apparent_temperature: "Gefühlt",
    rain_24h: "Regen 24 h", today: "Heute", feels: "Gefühlt", no_data: "Keine Daten", no_entity: "Bitte eine Wetter-Entität wählen",
    q_full: "Station + Prognose", q_degraded: "Eingeschränkt", q_providers_only: "Nur Prognose (Station fehlt)",
    q_station_only: "Nur Station (Prognose fehlt)", q_unavailable: "Keine Daten", from_station: "Station", from_forecast: "Prognose",
    precip: "Regen", trend: "Trend 24 h", irradiance: "Strahlung", gust: "Böen", loading: "Lade Prognose …",
    layout_chart: "Verlauf (Diagramm)", layout_compact: "Kompakt", layout_tiles: "Kacheln (Dashboard)", layout_minimal: "Minimal",
    // Editor
    e_entity: "Wetter-Entität", e_layout: "Layout", e_ftype: "Start-Ansicht", e_count: "Anzahl Einträge", e_step: "Stundenschritt",
    e_show: "Anzeige", e_look: "Optik", e_show_current: "Aktuelle Werte", e_show_attrs: "Zusatzwerte", e_show_forecast: "Vorhersage",
    e_show_quality: "Datenquelle/Qualität", e_show_wind: "Wind in der Vorhersage", e_show_toggle: "Umschalter Stündlich/Täglich",
    e_attrs: "Zusatzwerte wählen", e_bg: "Hintergrund", e_bg_theme: "Wie Dashboard-Thema", e_bg_sky: "Himmel (nach Wetter)",
    e_clouds: "Wolken im Hintergrund", e_cloud_op: "Wolken-Deckkraft", e_anim: "Animationen", e_font: "Schriftart",
    e_font_scale: "Schriftgröße", e_spacing: "Abstände", e_radius: "Eckenradius (px)", e_accent: "Akzentfarbe (Temperatur)",
    e_rain_color: "Farbe Regen", e_irr: "Strahlungs-Sensor (optional)", e_icon: "Symbolgröße (px)",
    f_ha: "Wie Home Assistant", f_system: "System", f_rounded: "Rund", f_serif: "Serif", f_mono: "Monospace", f_condensed: "Schmal",
    s_tight: "Eng", s_normal: "Normal", s_airy: "Luftig",
  },
  en: {
    hourly: "Hourly", daily: "Daily", humidity: "Humidity", pressure: "Pressure", wind: "Wind",
    wind_gust: "Gusts", cloud_coverage: "Cloud cover", dew_point: "Dew point", apparent_temperature: "Feels like",
    rain_24h: "Rain 24 h", today: "Today", feels: "Feels like", no_data: "No data", no_entity: "Please choose a weather entity",
    q_full: "Station + forecast", q_degraded: "Degraded", q_providers_only: "Forecast only (station missing)",
    q_station_only: "Station only (forecast missing)", q_unavailable: "No data", from_station: "Station", from_forecast: "Forecast",
    precip: "Rain", trend: "24 h trend", irradiance: "Irradiance", gust: "Gusts", loading: "Loading forecast …",
    layout_chart: "Chart", layout_compact: "Compact", layout_tiles: "Tiles (dashboard)", layout_minimal: "Minimal",
    e_entity: "Weather entity", e_layout: "Layout", e_ftype: "Initial view", e_count: "Number of entries", e_step: "Hour step",
    e_show: "Display", e_look: "Look", e_show_current: "Current values", e_show_attrs: "Extra values", e_show_forecast: "Forecast",
    e_show_quality: "Data source/quality", e_show_wind: "Wind in forecast", e_show_toggle: "Hourly/Daily switch",
    e_attrs: "Choose extra values", e_bg: "Background", e_bg_theme: "Like dashboard theme", e_bg_sky: "Sky (by weather)",
    e_clouds: "Clouds in background", e_cloud_op: "Cloud opacity", e_anim: "Animations", e_font: "Font",
    e_font_scale: "Font size", e_spacing: "Spacing", e_radius: "Corner radius (px)", e_accent: "Accent colour (temperature)",
    e_rain_color: "Rain colour", e_irr: "Irradiance sensor (optional)", e_icon: "Icon size (px)",
    f_ha: "Like Home Assistant", f_system: "System", f_rounded: "Rounded", f_serif: "Serif", f_mono: "Monospace", f_condensed: "Condensed",
    s_tight: "Tight", s_normal: "Normal", s_airy: "Airy",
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
const WF_ATTRS = ["humidity", "pressure", "wind", "wind_gust", "cloud_coverage", "dew_point", "apparent_temperature", "rain_24h"];
const WF_DEFAULTS = {
  layout: "chart", forecast_type: "hourly", forecast_count: 8, hourly_step: 3,
  show_current: true, show_attributes: true, show_forecast: true, show_quality: true, show_wind: true, show_toggle: true,
  attributes: ["humidity", "pressure", "wind", "wind_gust", "rain_24h"],
  background: "theme", clouds: false, cloud_opacity: 0.5, animations: true,
  font: "ha", font_scale: 1, spacing: "normal", radius: 12, icon_size: 56,
  accent_color: "#f59e0b", rain_color: "#4d9ef5",
};

/* ------------------------------------------------------------- Hilfsfunktionen */
const wfEsc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const wfNum = (v) => (v === null || v === undefined || v === "" || isNaN(Number(v)) ? null : Number(v));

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
function wfIcon(cond, night, size, anim) {
  const a = anim ? " wf-anim" : "";
  const sun = (cx, cy, r) => {
    let rays = "";
    for (let i = 0; i < 8; i++) {
      const ang = (i * Math.PI) / 4, x1 = cx + Math.cos(ang) * (r + 3), y1 = cy + Math.sin(ang) * (r + 3);
      const x2 = cx + Math.cos(ang) * (r + 8), y2 = cy + Math.sin(ang) * (r + 8);
      rays += `<line x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}"/>`;
    }
    return `<g class="wf-sun${a}" style="transform-origin:${cx}px ${cy}px"><g stroke="#f5b301" stroke-width="3" stroke-linecap="round">${rays}</g><circle cx="${cx}" cy="${cy}" r="${r}" fill="#fbbf24"/></g>`;
  };
  const moon = (cx, cy, r) => `<path d="M${cx + r * 0.35} ${cy - r}a${r} ${r} 0 1 0 ${r * 0.9} ${r * 1.45}a${r * 0.85} ${r * 0.85} 0 0 1 -${r * 0.9} -${r * 1.45}z" fill="#cbd5e1"/>`;
  const cloud = (x, y, s, col) => `<g transform="translate(${x} ${y}) scale(${s})" fill="${col}"><circle cx="20" cy="30" r="10"/><circle cx="32" cy="24" r="13"/><circle cx="44" cy="31" r="9"/><rect x="18" y="30" width="26" height="11" rx="5.5"/></g>`;
  const xs = (n) => (n === 1 ? [32] : Array.from({ length: n }, (_, i) => 20 + i * (24 / (n - 1))));
  const drops = (n, long) => xs(n).map((x, i) =>
    `<line class="wf-drop${a}" style="animation-delay:${(i * 0.18).toFixed(2)}s" x1="${x}" y1="46" x2="${x - 3}" y2="${46 + (long ? 11 : 7)}" stroke="#4d9ef5" stroke-width="3" stroke-linecap="round"/>`).join("");
  const flakes = (n) => xs(n).map((x, i) =>
    `<circle class="wf-flake${a}" style="animation-delay:${(i * 0.25).toFixed(2)}s" cx="${x}" cy="${50 + (i % 2) * 5}" r="2.4" fill="#e2e8f0"/>`).join("");
  const bolt = `<polygon class="wf-bolt${a}" points="34,38 28,50 34,50 30,62 42,46 35,46 39,38" fill="#fbbf24"/>`;
  const GREY = "#aab4c0", DARK = "#7b8794", LIGHT = "#d5dbe3";
  let body = "";
  switch (cond) {
    case "sunny": body = sun(32, 32, 11); break;
    case "clear-night": body = moon(30, 32, 14); break;
    case "partlycloudy": body = (night ? moon(22, 22, 10) : sun(24, 24, 8)) + cloud(8, 14, 1, LIGHT); break;
    case "cloudy": body = cloud(14, 6, 0.85, DARK) + cloud(2, 16, 1, LIGHT); break;
    case "fog": body = cloud(4, 6, 1, LIGHT) + '<g stroke="#9aa5b1" stroke-width="3" stroke-linecap="round"><line x1="12" y1="46" x2="52" y2="46"/><line x1="18" y1="53" x2="56" y2="53"/><line x1="10" y1="60" x2="46" y2="60"/></g>'; break;
    case "rainy": body = cloud(4, 2, 1, GREY) + drops(3, false); break;
    case "pouring": body = cloud(4, 2, 1, DARK) + drops(4, true); break;
    case "snowy": body = cloud(4, 2, 1, LIGHT) + flakes(4); break;
    case "snowy-rainy": body = cloud(4, 2, 1, GREY) + drops(2, false) + flakes(1); break;
    case "hail": body = cloud(4, 2, 1, GREY) + '<g fill="#cfe8ff"><circle cx="22" cy="52" r="3"/><circle cx="34" cy="56" r="3"/><circle cx="46" cy="51" r="3"/></g>'; break;
    case "lightning": body = cloud(4, 0, 1, DARK) + bolt; break;
    case "lightning-rainy": body = cloud(4, 0, 1, DARK) + bolt + drops(2, false); break;
    case "windy": case "windy-variant": body = '<g fill="none" stroke="#9aa5b1" stroke-width="3.5" stroke-linecap="round"><path d="M10 26h30a6 6 0 1 0-6-6"/><path d="M10 38h40a6 6 0 1 1-6 6"/><path d="M10 50h22"/></g>'; break;
    default: body = '<g fill="none" stroke="#f59e0b" stroke-width="4" stroke-linejoin="round"><path d="M32 8L58 54H6z"/></g><line x1="32" y1="24" x2="32" y2="38" stroke="#f59e0b" stroke-width="4" stroke-linecap="round"/><circle cx="32" cy="46" r="2.5" fill="#f59e0b"/>';
  }
  return `<svg class="wf-icon" viewBox="0 0 64 64" width="${size}" height="${size}" aria-hidden="true">${body}</svg>`;
}

function wfWindArrow(bearing, size, color) {
  // Windrichtung = Herkunft; Pfeil zeigt dorthin, wohin der Wind weht
  const b = wfNum(bearing);
  if (b === null) return "";
  return `<svg viewBox="0 0 24 24" width="${size}" height="${size}" style="transform:rotate(${(b + 180) % 360}deg);flex:none" aria-hidden="true"><path d="M12 3l6 15-6-4-6 4z" fill="${color || "currentColor"}"/></svg>`;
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

/* ======================================================================== Karte */
class WeatherFusionCard extends HTMLElement {
  static getConfigElement() { return document.createElement("weather-fusion-card-editor"); }
  static getStubConfig(hass) {
    const ids = Object.keys((hass && hass.states) || {}).filter((e) => e.startsWith("weather."));
    const mine = ids.find((e) => hass.states[e].attributes && hass.states[e].attributes.quality) || ids[0] || "";
    return { type: "custom:weather-fusion-card", entity: mine, layout: "chart" };
  }

  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._cfg = { ...WF_DEFAULTS };
    this._fc = { hourly: null, daily: null };
    this._subs = {};
    this._view = null;
    this._w = 0;
    this._ro = null;
  }

  setConfig(config) {
    if (!config) throw new Error("Ungültige Konfiguration");
    const cfg = { ...WF_DEFAULTS, ...config };
    if (!["chart", "compact", "tiles", "minimal"].includes(cfg.layout)) cfg.layout = "chart";
    cfg.forecast_count = Math.max(3, Math.min(24, Number(cfg.forecast_count) || 8));
    cfg.hourly_step = Math.max(1, Math.min(12, Number(cfg.hourly_step) || 1));
    cfg.font_scale = Math.max(0.6, Math.min(2, Number(cfg.font_scale) || 1));
    this._cfg = cfg;
    this._view = cfg.forecast_type === "daily" ? "daily" : "hourly";
    this._resubscribe();
    this._render();
  }

  set hass(hass) {
    const first = !this._hass;
    const old = this._hass && this._cfg.entity ? this._hass.states[this._cfg.entity] : null;
    this._hass = hass;
    const now = this._cfg.entity ? hass.states[this._cfg.entity] : null;
    const irr = this._cfg.irradiance_entity ? hass.states[this._cfg.irradiance_entity] : null;
    if (first || old !== now || irr !== this._irr) {
      this._irr = irr;
      if (first) this._resubscribe();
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
    this._resubscribe();
  }
  disconnectedCallback() {
    if (this._ro) this._ro.disconnect();
    this._unsubscribeAll();
  }

  /* --- Vorhersage-Abonnement (WebSocket) --- */
  _unsubscribeAll() {
    Object.values(this._subs).forEach((p) => p && p.then && p.then((u) => u && u()).catch(() => {}));
    this._subs = {};
  }
  _resubscribe() {
    if (!this._hass || !this.isConnected || !this._cfg.entity) return;
    this._unsubscribeAll();
    ["hourly", "daily"].forEach((type) => {
      try {
        this._subs[type] = this._hass.connection.subscribeMessage(
          (ev) => { this._fc[type] = ev.forecast || []; this._render(); },
          { type: "weather/subscribe_forecast", forecast_type: type, entity_id: this._cfg.entity }
        );
        this._subs[type].catch(() => { this._fc[type] = []; this._render(); });
      } catch (e) { this._fc[type] = []; }
    });
  }

  /* --- Daten aufbereiten --- */
  _t(key) { const l = this._lang(); return (WF_TXT[l] && WF_TXT[l][key]) || WF_TXT.en[key] || key; }
  _lang() { const l = (this._hass && (this._hass.locale && this._hass.locale.language || this._hass.language) || "en").slice(0, 2); return l === "de" ? "de" : "en"; }
  _fmt(v, dec = 0) {
    const n = wfNum(v);
    if (n === null) return "–";
    try { return n.toLocaleString(this._hass && this._hass.locale ? this._hass.locale.language : undefined, { minimumFractionDigits: dec, maximumFractionDigits: dec }); }
    catch (e) { return n.toFixed(dec); }
  }
  _night(date) {
    const h = this._hass;
    const lat = h && h.config ? h.config.latitude : 50, lon = h && h.config ? h.config.longitude : 9;
    return wfSunElevation(lat, lon, date) < -0.833;
  }
  _condName(c) { const l = this._lang(); return (WF_COND[l] && WF_COND[l][c]) || c || "–"; }
  _units(st) {
    const a = st.attributes || {};
    return { t: a.temperature_unit || "°C", p: a.pressure_unit || "hPa", w: a.wind_speed_unit || "km/h", r: a.precipitation_unit || "mm" };
  }

  _items() {
    const c = this._cfg, view = this._view;
    const src = this._fc[view];
    if (!src || !src.length) return null;
    const now = Date.now();
    if (view === "daily") {
      return src.filter((x) => new Date(x.datetime).getTime() > now - 86400000).slice(0, c.forecast_count).map((x) => ({
        date: new Date(x.datetime), temp: x.temperature, low: x.templow, precip: x.precipitation, prob: x.precipitation_probability,
        cond: x.condition, wind: x.wind_speed, bearing: x.wind_bearing, night: false,
      }));
    }
    const step = c.hourly_step;
    const hrs = src.filter((x) => new Date(x.datetime).getTime() > now - 3600000);
    const out = [];
    for (let i = 0; i < hrs.length && out.length < c.forecast_count; i += step) {
      const grp = hrs.slice(i, i + step);
      const x = grp[0], d = new Date(x.datetime);
      const sum = grp.reduce((s, g) => s + (wfNum(g.precipitation) || 0), 0);
      out.push({
        date: d, temp: x.temperature, precip: sum, prob: Math.max(...grp.map((g) => wfNum(g.precipitation_probability) || 0)),
        cond: x.condition, wind: x.wind_speed, bearing: x.wind_bearing, night: this._night(new Date(d.getTime() + 1800000)),
      });
    }
    return out;
  }

  _label(it) {
    const loc = this._hass && this._hass.locale ? this._hass.locale.language : undefined;
    if (this._view === "daily") return it.date.toLocaleDateString(loc, { weekday: "short" });
    return it.date.toLocaleTimeString(loc, { hour: "2-digit", minute: "2-digit", hour12: false }).replace(/^(\d\d):00$/, "$1");
  }

  _rain24() {
    const h = this._fc.hourly;
    if (!h || !h.length) return null;
    const now = Date.now();
    return h.filter((x) => new Date(x.datetime).getTime() > now - 3600000).slice(0, 24).reduce((s, x) => s + (wfNum(x.precipitation) || 0), 0);
  }

  /* --- Zusatzwerte (aktuell) --- */
  _attrList(st, u) {
    const a = st.attributes, c = this._cfg, t = (k) => this._t(k), out = [];
    const add = (key, label, val, unit, dec = 0, extra = "") => { if (wfNum(val) !== null) out.push({ key, label, text: `${this._fmt(val, dec)}${unit ? " " + unit : ""}${extra}` }); };
    for (const k of c.attributes || []) {
      if (k === "humidity") add(k, t("humidity"), a.humidity, "%");
      else if (k === "pressure") add(k, t("pressure"), a.pressure, u.p, u.p === "hPa" ? 0 : 1);
      else if (k === "wind") add(k, t("wind"), a.wind_speed, u.w, 0, a.wind_bearing !== undefined ? ` ${wfCompass(a.wind_bearing, this._lang())}` : "");
      else if (k === "wind_gust") add(k, t("wind_gust"), a.wind_gust_speed, u.w);
      else if (k === "cloud_coverage") add(k, t("cloud_coverage"), a.cloud_coverage, "%");
      else if (k === "dew_point") add(k, t("dew_point"), a.dew_point, u.t, 1);
      else if (k === "apparent_temperature") add(k, t("apparent_temperature"), a.apparent_temperature, u.t, 1);
      else if (k === "rain_24h") { const r = this._rain24(); if (r !== null) add(k, t("rain_24h"), r, u.r, 1); }
    }
    return out;
  }

  /* ------------------------------------------------------------------- Zeichnen */
  _style() {
    const c = this._cfg, gap = WF_GAP[c.spacing] || 12;
    const sky = c.background === "sky";
    return `
    :host { display:block; }
    ha-card, .card { font-family:${WF_FONTS[c.font] || "inherit"}; font-size:${(c.font_scale * 14).toFixed(1)}px; border-radius:${Number(c.radius)}px;
      position:relative; overflow:hidden; padding:${gap + 2}px; box-sizing:border-box; display:block;
      --wf-gap:${gap}px; --wf-accent:${c.accent_color}; --wf-rain:${sky ? `color-mix(in srgb, ${c.rain_color} 35%, #fff)` : c.rain_color};
      --wf-fg:${sky ? "#fff" : "var(--primary-text-color, #1b1b1b)"}; --wf-fg2:${sky ? "rgba(255,255,255,.78)" : "var(--secondary-text-color, #666)"};
      --wf-line:${sky ? "rgba(255,255,255,.22)" : "var(--divider-color, rgba(128,128,128,.28))"};
      ${sky ? "color:#fff; text-shadow:0 1px 2px rgba(0,0,0,.28);" : "color:var(--primary-text-color);"} }
    .card.sky { background:var(--wf-bg, linear-gradient(160deg,#4a90d9,#7fb8ea)); }
    .card.theme { background:var(--ha-card-background, var(--card-background-color, #fff)); box-shadow:var(--ha-card-box-shadow, none); }
    .clouds { position:absolute; left:0; right:0; top:0; height:62%; pointer-events:none; overflow:hidden; opacity:${Number(c.cloud_opacity)};
      -webkit-mask-image:linear-gradient(#000 40%, transparent); mask-image:linear-gradient(#000 40%, transparent); }
    .clouds svg { position:absolute; fill:${sky ? "#fff" : "var(--secondary-text-color, #9aa)"}; }
    .clouds .c1 { top:4%; left:-30%; width:40%; opacity:.5; ${c.animations ? "animation:wf-drift 70s linear infinite;" : "left:8%;"} }
    .clouds .c2 { top:30%; left:-45%; width:56%; opacity:.3; ${c.animations ? "animation:wf-drift 105s linear infinite; animation-delay:-40s;" : "left:48%;"} }
    .clouds .c3 { top:52%; left:-25%; width:32%; opacity:.4; ${c.animations ? "animation:wf-drift 85s linear infinite; animation-delay:-15s;" : "left:22%;"} }
    @keyframes wf-drift { from { transform:translateX(0);} to { transform:translateX(360%);} }
    .in { position:relative; display:flex; flex-direction:column; gap:var(--wf-gap); }
    .head { display:flex; gap:var(--wf-gap); align-items:center; flex-wrap:wrap; }
    .now { display:flex; align-items:center; gap:calc(var(--wf-gap)*.8); flex:1 1 150px; min-width:0; }
    .temp { font-size:3em; font-weight:300; line-height:1; white-space:nowrap; }
    .temp sup { font-size:.38em; font-weight:400; vertical-align:top; position:relative; top:.5em; margin-left:2px; color:var(--wf-fg2); }
    .cond { color:var(--wf-fg2); font-size:1.05em; margin-top:2px; }
    .sub { color:var(--wf-fg2); font-size:.85em; }
    .attrs { display:grid; grid-template-columns:repeat(auto-fill,minmax(9.5em,1fr)); gap:calc(var(--wf-gap)*.4) var(--wf-gap); flex:1 1 220px; }
    .attrs div { display:flex; justify-content:space-between; gap:.6em; flex-wrap:wrap; font-size:.92em; }
    .attrs span:first-child { color:var(--wf-fg2); }
    .chips { display:flex; gap:6px; }
    .chip { cursor:pointer; padding:.25em .8em; border-radius:99px; border:1px solid var(--wf-line); font-size:.82em; color:var(--wf-fg2); background:transparent; font-family:inherit; }
    .chip.on { background:var(--wf-accent); border-color:var(--wf-accent); color:#fff; }
    .foot { display:flex; justify-content:space-between; gap:8px; color:var(--wf-fg2); font-size:.78em; flex-wrap:wrap; }
    .dot { display:inline-block; width:.62em; height:.62em; border-radius:50%; margin-right:.4em; vertical-align:baseline; }
    .cols { display:grid; }
    .col { display:flex; flex-direction:column; align-items:center; gap:3px; min-width:0; text-align:center; }
    .col .lbl { font-size:.8em; color:var(--wf-fg2); }
    .col .hi { font-weight:600; } .col .lo { color:var(--wf-fg2); }
    .col .pr { color:var(--wf-rain); min-height:1.1em; white-space:nowrap; font-size:.7em; }
    .tile { border:1px solid var(--wf-line); border-radius:calc(${Number(c.radius)}px * .8); padding:calc(var(--wf-gap)*.8); display:flex; flex-direction:column; gap:4px; min-width:0; }
    .tile .k { font-size:.78em; color:var(--wf-fg2); text-transform:uppercase; letter-spacing:.04em; }
    .tile .v { font-size:1.6em; font-weight:300; white-space:nowrap; }
    .tile .v small { font-size:.5em; color:var(--wf-fg2); margin-left:2px; }
    .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(9em,1fr)); gap:var(--wf-gap); }
    .big { grid-column:span 2; flex-direction:row; align-items:center; gap:var(--wf-gap); }
    .row { display:flex; align-items:center; gap:var(--wf-gap); }
    .grow { flex:1; min-width:0; }
    .empty { padding:var(--wf-gap); text-align:center; color:var(--wf-fg2); }
    svg.chart { display:block; width:100%; overflow:visible; }
    .wf-sun.wf-anim { animation:wf-spin 40s linear infinite; }
    .wf-drop.wf-anim { animation:wf-fall 1.1s ease-in infinite; }
    .wf-flake.wf-anim { animation:wf-fall 2.6s ease-in-out infinite; }
    .wf-bolt.wf-anim { animation:wf-flash 3.2s ease-in-out infinite; }
    @keyframes wf-spin { to { transform:rotate(360deg);} }
    @keyframes wf-fall { 0% { transform:translateY(-3px); opacity:0;} 30% {opacity:1;} 100% { transform:translateY(5px); opacity:0;} }
    @keyframes wf-flash { 0%,86%,100% { opacity:1;} 90% { opacity:.25;} 94% { opacity:1;} }
    @media (prefers-reduced-motion: reduce) { .wf-anim, .clouds svg { animation:none !important; } }`;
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
    const shape = '<circle cx="20" cy="26" r="10"/><circle cx="32" cy="20" r="13"/><circle cx="44" cy="27" r="9"/><rect x="18" y="26" width="26" height="11" rx="5.5"/>';
    return `<div class="clouds">${["c1", "c2", "c3"].map((k) => `<svg class="${k}" viewBox="0 0 64 40">${shape}</svg>`).join("")}</div>`;
  }

  _qualityHTML(st) {
    const c = this._cfg;
    if (!c.show_quality) return "";
    const q = st.attributes.quality;
    if (!q) return "";
    const col = { full: "#22c55e", degraded: "#f59e0b", providers_only: "#60a5fa", station_only: "#a78bfa", unavailable: "#ef4444" }[q] || "#9ca3af";
    const src = st.attributes.sources || {};
    const from = src.temperature === "station" ? this._t("from_station") : this._t("from_forecast");
    return `<div class="foot"><span><span class="dot" style="background:${col}"></span>${wfEsc(this._t("q_" + q))}</span><span>${wfEsc(from)}${st.attributes.best_provider ? " · " + wfEsc(String(st.attributes.best_provider).replace(/_/g, " ")) : ""}</span></div>`;
  }

  _toggleHTML() {
    const c = this._cfg;
    if (!c.show_toggle || !c.show_forecast) return "";
    return `<div class="chips"><button class="chip ${this._view === "hourly" ? "on" : ""}" data-view="hourly">${this._t("hourly")}</button><button class="chip ${this._view === "daily" ? "on" : ""}" data-view="daily">${this._t("daily")}</button></div>`;
  }

  /* --- Header: aktuelle Werte --- */
  _nowHTML(st, u, big = true) {
    const a = st.attributes, c = this._cfg, cond = st.state;
    const night = cond === "clear-night" || (cond !== "sunny" && this._night(new Date()));
    return `<div class="now">${wfIcon(cond, night, c.icon_size, c.animations)}<div><div class="temp">${this._fmt(a.temperature, 1)}<sup>${wfEsc(u.t)}</sup></div><div class="cond">${wfEsc(this._condName(cond))}</div></div></div>`;
  }
  _attrsHTML(st, u) {
    if (!this._cfg.show_attributes) return "";
    const list = this._attrList(st, u);
    if (!list.length) return "";
    return `<div class="attrs">${list.map((x) => `<div><span>${wfEsc(x.label)}</span><span>${wfEsc(x.text)}</span></div>`).join("")}</div>`;
  }

  /* --- Layout 1: Verlauf --- */
  _chartHTML(items, u) {
    const c = this._cfg, n = items.length, W = Math.max(240, (this._w || 360) - 2 * (WF_GAP[c.spacing] + 2));
    const colW = W / n, H = 118, padT = 20, padB = 6, barH = 26;
    const temps = items.map((i) => wfNum(i.temp)).concat(this._view === "daily" ? items.map((i) => wfNum(i.low)) : []).filter((v) => v !== null);
    if (!temps.length) return "";
    let lo = Math.min(...temps), hi = Math.max(...temps);
    if (hi - lo < 4) { const m = (hi + lo) / 2; lo = m - 2; hi = m + 2; }
    const top = padT, bot = H - barH - padB - (this._view === "daily" ? 22 : 4);  // Tagesansicht: Platz für die Tiefstwerte unter der Linie
    const y = (v) => bot - ((v - lo) / (hi - lo)) * (bot - top);
    const x = (i) => colW * (i + 0.5);
    const pHi = items.map((it, i) => [x(i), y(wfNum(it.temp) ?? lo)]);
    const pLo = this._view === "daily" ? items.map((it, i) => [x(i), y(wfNum(it.low) ?? lo)]) : null;
    const maxP = Math.max(this._view === "daily" ? 10 : 2, ...items.map((i) => wfNum(i.precip) || 0));
    const bars = items.map((it, i) => {
      const v = wfNum(it.precip) || 0;
      if (v <= 0.04) return "";
      const bh = Math.max(2, (v / maxP) * barH), bw = Math.min(colW * 0.5, 18);
      return `<rect x="${(x(i) - bw / 2).toFixed(1)}" y="${(H - padB - bh).toFixed(1)}" width="${bw.toFixed(1)}" height="${bh.toFixed(1)}" rx="2" fill="var(--wf-rain)" opacity=".85"/>`;
    }).join("");
    const area = `${wfSmooth(pHi)}L${pHi[n - 1][0].toFixed(1)} ${bot + 4}L${pHi[0][0].toFixed(1)} ${bot + 4}Z`;
    const labels = items.map((it, i) => {
      const v = wfNum(it.temp);
      return v === null ? "" : `<text x="${x(i).toFixed(1)}" y="${(pHi[i][1] - 7).toFixed(1)}" text-anchor="middle" font-size="${(c.font_scale * 11.5).toFixed(1)}" fill="var(--wf-fg)">${this._fmt(v, 0)}°</text>`;
    }).join("");
    const lowLine = pLo ? `<path d="${wfSmooth(pLo)}" fill="none" stroke="var(--wf-fg2)" stroke-width="2" stroke-dasharray="1 5" stroke-linecap="round" opacity=".9"/>` +
      items.map((it, i) => `<text x="${x(i).toFixed(1)}" y="${(pLo[i][1] + 14).toFixed(1)}" text-anchor="middle" font-size="${(c.font_scale * 11).toFixed(1)}" fill="var(--wf-fg2)">${this._fmt(it.low, 0)}°</text>`).join("") : "";
    const dots = pHi.map((p) => `<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="3" fill="var(--wf-accent)"/>`).join("");
    const gid = "g" + Math.random().toString(36).slice(2, 7);
    const svg = `<svg class="chart" viewBox="0 0 ${W.toFixed(0)} ${H}" height="${H}"><defs><linearGradient id="${gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--wf-accent)" stop-opacity=".42"/><stop offset="1" stop-color="var(--wf-accent)" stop-opacity="0"/></linearGradient></defs>
      <path d="${area}" fill="url(#${gid})"/>${bars}<path d="${wfSmooth(pHi)}" fill="none" stroke="var(--wf-accent)" stroke-width="2.6" stroke-linecap="round"/>${lowLine}${dots}${labels}</svg>`;
    const colsStyle = `grid-template-columns:repeat(${n},1fr)`;
    const icons = `<div class="cols" style="${colsStyle}">${items.map((it) => `<div class="col">${wfIcon(it.cond, it.night, Math.min(30, Math.floor(colW * 0.78)), false)}</div>`).join("")}</div>`;
    const lbls = `<div class="cols" style="${colsStyle}">${items.map((it) => `<div class="col"><span class="lbl">${wfEsc(this._label(it))}</span>${(wfNum(it.precip) || 0) > 0.04 ? `<span class="pr">${this._fmt(it.precip, it.precip < 10 ? 1 : 0)}</span>` : '<span class="pr"></span>'}</div>`).join("")}</div>`;
    // Zu schmale Spalten: nur Pfeile ohne Zahl, damit nichts überlappt
    const showNum = colW >= 34;
    const wind = c.show_wind && colW >= 18 ? `<div class="cols" style="${colsStyle}">${items.map((it) => `<div class="col sub" style="flex-direction:row;justify-content:center;gap:2px">${wfNum(it.bearing) !== null ? wfWindArrow(it.bearing, 12, "var(--wf-fg2)") : ""}${showNum ? `<span>${this._fmt(it.wind, 0)}</span>` : ""}</div>`).join("")}</div>` : "";
    return `<div>${svg}${icons}${lbls}${wind}</div>`;
  }

  _layoutChart(st, u) {
    const items = this._cfg.show_forecast ? this._items() : null;
    const head = this._cfg.show_current ? `<div class="head">${this._nowHTML(st, u)}${this._attrsHTML(st, u)}</div>` : "";
    let body = "";
    if (this._cfg.show_forecast) body = this._toggleHTML() + (items ? this._chartHTML(items, u) : `<div class="empty">${this._t("loading")}</div>`);
    return head + body;
  }

  /* --- Layout 2: Kompakt --- */
  _layoutCompact(st, u) {
    const c = this._cfg, items = c.show_forecast ? this._items() : null;
    const head = c.show_current ? `<div class="head">${this._nowHTML(st, u)}${this._attrsHTML(st, u)}</div>` : "";
    let body = "";
    if (c.show_forecast) {
      const cols = items ? `<div class="cols" style="grid-template-columns:repeat(${items.length},1fr);gap:${WF_GAP[c.spacing] / 2}px">${items.map((it) => `<div class="col"><span class="lbl">${wfEsc(this._label(it))}</span>${wfIcon(it.cond, it.night, Math.max(24, Math.floor(c.icon_size * 0.6)), false)}<span class="hi">${this._fmt(it.temp, 0)}°</span>${this._view === "daily" ? `<span class="lo">${this._fmt(it.low, 0)}°</span>` : ""}<span class="pr">${(wfNum(it.precip) || 0) > 0.04 ? this._fmt(it.precip, 1) + " " + wfEsc(u.r) : ""}</span></div>`).join("")}</div>` : `<div class="empty">${this._t("loading")}</div>`;
      body = `<div style="border-top:1px solid var(--wf-line);padding-top:var(--wf-gap)">${this._toggleHTML()}</div>${cols}`;
    }
    return head + body;
  }

  /* --- Layout 3: Kacheln --- */
  _layoutTiles(st, u) {
    const a = st.attributes, c = this._cfg, t = (k) => this._t(k);
    const hrs = this._fc.hourly ? this._fc.hourly.filter((x) => new Date(x.datetime).getTime() > Date.now() - 3600000).slice(0, 24) : [];
    const spark = (vals, w = 120, h = 34) => {
      const v = vals.map(wfNum).filter((n) => n !== null);
      if (v.length < 2) return "";
      const lo = Math.min(...v), hi = Math.max(...v), r = hi - lo || 1;
      const pts = v.map((val, i) => [(i / (v.length - 1)) * w, h - 3 - ((val - lo) / r) * (h - 6)]);
      return `<svg viewBox="0 0 ${w} ${h}" width="100%" height="${h}" preserveAspectRatio="none"><path d="${wfSmooth(pts)}" fill="none" stroke="var(--wf-accent)" stroke-width="2" vector-effect="non-scaling-stroke"/></svg>`;
    };
    const tiles = [];
    const hum = wfNum(a.humidity);
    if (c.show_attributes) {
      if (wfNum(a.wind_speed) !== null) tiles.push(`<div class="tile"><div class="k">${t("wind")}</div><div class="row"><svg viewBox="0 0 60 60" width="${Math.round(46 * c.font_scale)}" height="${Math.round(46 * c.font_scale)}" style="flex:none"><circle cx="30" cy="30" r="27" fill="none" stroke="var(--wf-line)" stroke-width="2"/><g stroke="var(--wf-fg2)" stroke-width="1.5"><line x1="30" y1="3" x2="30" y2="9"/><line x1="57" y1="30" x2="51" y2="30"/><line x1="30" y1="57" x2="30" y2="51"/><line x1="3" y1="30" x2="9" y2="30"/></g><g transform="rotate(${((wfNum(a.wind_bearing) || 0) + 180) % 360} 30 30)"><path d="M30 10l8 28-8-5-8 5z" fill="var(--wf-accent)"/></g></svg><div class="v">${this._fmt(a.wind_speed, 0)}<small>${wfEsc(u.w)}</small></div></div><div class="sub">${wfEsc(wfCompass(a.wind_bearing, this._lang()))}${wfNum(a.wind_gust_speed) !== null ? ` · ${t("gust")} ${this._fmt(a.wind_gust_speed, 0)}` : ""}</div></div>`);
      if (wfNum(a.pressure) !== null) tiles.push(`<div class="tile"><div class="k">${t("pressure")}</div><div class="v">${this._fmt(a.pressure, u.p === "hPa" ? 0 : 1)}<small>${wfEsc(u.p)}</small></div>${spark(hrs.map((h) => h.pressure))}<div class="sub">${t("trend")}</div></div>`);
      if (hum !== null) tiles.push(`<div class="tile"><div class="k">${t("humidity")}</div><div class="v">${this._fmt(hum, 0)}<small>%</small></div><div style="height:6px;border-radius:3px;background:var(--wf-line);overflow:hidden"><div style="width:${Math.max(0, Math.min(100, hum))}%;height:100%;background:var(--wf-rain)"></div></div><div class="sub">${wfNum(a.dew_point) !== null ? t("dew_point") + " " + this._fmt(a.dew_point, 1) + "°" : ""}</div></div>`);
      const r = this._rain24();
      if (r !== null) tiles.push(`<div class="tile"><div class="k">${t("rain_24h")}</div><div class="v">${this._fmt(r, 1)}<small>${wfEsc(u.r)}</small></div><div class="sub">${wfNum(a.cloud_coverage) !== null ? t("cloud_coverage") + " " + this._fmt(a.cloud_coverage, 0) + " %" : ""}</div></div>`);
      const irr = c.irradiance_entity && this._hass.states[c.irradiance_entity];
      if (irr && wfNum(irr.state) !== null) tiles.push(`<div class="tile"><div class="k">${t("irradiance")}</div><div class="v">${this._fmt(irr.state, 0)}<small>${wfEsc(irr.attributes.unit_of_measurement || "W/m²")}</small></div></div>`);
    }
    const bigTile = c.show_current ? `<div class="tile big">${wfIcon(st.state, st.state === "clear-night" || (st.state !== "sunny" && this._night(new Date())), c.icon_size, c.animations)}<div><div class="temp">${this._fmt(a.temperature, 1)}<sup>${wfEsc(u.t)}</sup></div><div class="cond">${wfEsc(this._condName(st.state))}</div>${wfNum(a.apparent_temperature) !== null ? `<div class="sub">${t("feels")} ${this._fmt(a.apparent_temperature, 1)}°</div>` : ""}</div></div>` : "";
    let strip = "";
    if (c.show_forecast) {
      const items = this._items();
      strip = this._toggleHTML() + (items ? `<div class="cols" style="grid-template-columns:repeat(${items.length},1fr);gap:${WF_GAP[c.spacing] / 2}px">${items.map((it) => `<div class="col"><span class="lbl">${wfEsc(this._label(it))}</span>${wfIcon(it.cond, it.night, 30, false)}<span class="hi">${this._fmt(it.temp, 0)}°</span><span class="pr">${(wfNum(it.precip) || 0) > 0.04 ? this._fmt(it.precip, 1) : ""}</span></div>`).join("")}</div>` : `<div class="empty">${this._t("loading")}</div>`);
    }
    return `<div class="grid">${bigTile}${tiles.join("")}</div>${strip}`;
  }

  /* --- Layout 4: Minimal --- */
  _layoutMinimal(st, u) {
    const a = st.attributes, c = this._cfg;
    const hrs = this._fc.hourly ? this._fc.hourly.filter((x) => new Date(x.datetime).getTime() > Date.now() - 3600000).slice(0, 12) : [];
    const v = hrs.map((h) => wfNum(h.temperature)).filter((n) => n !== null);
    let spark = "";
    if (c.show_forecast && v.length > 1) {
      const lo = Math.min(...v), hi = Math.max(...v), r = hi - lo || 1, w = 100, h = 30;
      const pts = v.map((val, i) => [(i / (v.length - 1)) * w, h - 3 - ((val - lo) / r) * (h - 6)]);
      spark = `<svg viewBox="0 0 ${w} ${h}" preserveAspectRatio="none" style="width:100%;height:30px"><path d="${wfSmooth(pts)}" fill="none" stroke="var(--wf-accent)" stroke-width="2" vector-effect="non-scaling-stroke"/></svg><div class="sub" style="display:flex;justify-content:space-between"><span>${this._fmt(Math.min(...v), 0)}°</span><span>${this._fmt(Math.max(...v), 0)}°</span></div>`;
    }
    const wind = c.show_attributes && wfNum(a.wind_speed) !== null ? `<div class="row sub" style="gap:4px">${wfWindArrow(a.wind_bearing, 16, "var(--wf-fg2)")}<span>${this._fmt(a.wind_speed, 0)} ${wfEsc(u.w)}</span></div>` : "";
    return `<div class="row">${wfIcon(st.state, st.state === "clear-night" || (st.state !== "sunny" && this._night(new Date())), Math.min(c.icon_size, 44), c.animations)}<div><div class="temp" style="font-size:2.2em">${this._fmt(a.temperature, 1)}<sup>${wfEsc(u.t)}</sup></div><div class="cond">${wfEsc(this._condName(st.state))}</div></div><div class="grow">${spark}</div>${wind}</div>`;
  }

  _render() {
    if (!this.shadowRoot) return;
    const c = this._cfg, h = this._hass;
    let inner;
    let cardClass = c.background === "sky" ? "sky" : "theme";
    let style = "";
    if (!c.entity) inner = `<div class="empty">${this._t("no_entity")}</div>`;
    else if (!h) inner = `<div class="empty">${this._t("loading")}</div>`;
    else {
      const st = h.states[c.entity];
      if (!st || st.state === "unavailable" || (st.state === "unknown" && !st.attributes.temperature)) {
        inner = `<div class="empty">${this._t("no_data")}${st ? "" : ": " + wfEsc(c.entity)}</div>`;
      } else {
        const u = this._units(st);
        if (c.background === "sky") style = `--wf-bg:${this._skyBg(st.state, st.state === "clear-night" || this._night(new Date()))};`;
        const layouts = { chart: "_layoutChart", compact: "_layoutCompact", tiles: "_layoutTiles", minimal: "_layoutMinimal" };
        inner = this[layouts[c.layout]](st, u) + (c.layout === "minimal" ? "" : this._qualityHTML(st));
      }
    }
    this.shadowRoot.innerHTML = `<style>${this._style()}</style><ha-card class="card ${cardClass}" style="${style}">${c.clouds ? this._cloudsHTML() : ""}<div class="in">${inner}</div></ha-card>`;
    this.shadowRoot.querySelectorAll(".chip").forEach((b) => b.addEventListener("click", (e) => { this._view = e.currentTarget.dataset.view; this._render(); }));
  }
}

/* ===================================================================== Editor */
class WeatherFusionCardEditor extends HTMLElement {
  constructor() { super(); this._config = {}; this._built = false; }
  setConfig(config) { this._config = { ...WF_DEFAULTS, ...config }; this._update(); }
  set hass(h) { this._hass = h; this._update(); }
  _lang() { const l = ((this._hass && this._hass.locale && this._hass.locale.language) || "en").slice(0, 2); return l === "de" ? "de" : "en"; }
  _t(k) { return (WF_TXT[this._lang()] || WF_TXT.en)[k] || k; }

  _schema() {
    const t = (k) => this._t(k);
    const opt = (prefix, keys) => keys.map((k) => ({ value: k, label: t(prefix + k) }));
    return [
      { name: "entity", required: true, selector: { entity: { domain: "weather" } } },
      { name: "layout", selector: { select: { mode: "dropdown", options: opt("layout_", ["chart", "compact", "tiles", "minimal"]) } } },
      { type: "grid", name: "", schema: [
        { name: "forecast_type", selector: { select: { mode: "dropdown", options: [{ value: "hourly", label: t("hourly") }, { value: "daily", label: t("daily") }] } } },
        { name: "forecast_count", selector: { number: { min: 3, max: 24, mode: "box" } } },
        { name: "hourly_step", selector: { number: { min: 1, max: 12, mode: "box" } } },
      ] },
      { type: "expandable", name: "", title: t("e_show"), icon: "mdi:eye", schema: [
        { type: "grid", name: "", schema: [
          { name: "show_current", selector: { boolean: {} } }, { name: "show_attributes", selector: { boolean: {} } },
          { name: "show_forecast", selector: { boolean: {} } }, { name: "show_quality", selector: { boolean: {} } },
          { name: "show_wind", selector: { boolean: {} } }, { name: "show_toggle", selector: { boolean: {} } },
        ] },
        { name: "attributes", selector: { select: { multiple: true, mode: "list", options: WF_ATTRS.map((k) => ({ value: k, label: t(k) })) } } },
        { name: "irradiance_entity", selector: { entity: { domain: "sensor" } } },
      ] },
      { type: "expandable", name: "", title: t("e_look"), icon: "mdi:palette", schema: [
        { name: "background", selector: { select: { mode: "dropdown", options: [{ value: "theme", label: t("e_bg_theme") }, { value: "sky", label: t("e_bg_sky") }] } } },
        { type: "grid", name: "", schema: [
          { name: "clouds", selector: { boolean: {} } }, { name: "animations", selector: { boolean: {} } },
        ] },
        { name: "cloud_opacity", selector: { number: { min: 0.1, max: 1, step: 0.05, mode: "slider" } } },
        { name: "font", selector: { select: { mode: "dropdown", options: opt("f_", ["ha", "system", "rounded", "serif", "mono", "condensed"]) } } },
        { name: "font_scale", selector: { number: { min: 0.7, max: 1.6, step: 0.05, mode: "slider" } } },
        { name: "spacing", selector: { select: { mode: "dropdown", options: opt("s_", ["tight", "normal", "airy"]) } } },
        { type: "grid", name: "", schema: [
          { name: "radius", selector: { number: { min: 0, max: 40, mode: "box" } } },
          { name: "icon_size", selector: { number: { min: 24, max: 120, mode: "box" } } },
        ] },
        { type: "grid", name: "", schema: [
          { name: "accent_color", selector: { text: {} } }, { name: "rain_color", selector: { text: {} } },
        ] },
      ] },
    ];
  }

  _label(schema) {
    const m = { entity: "e_entity", layout: "e_layout", forecast_type: "e_ftype", forecast_count: "e_count", hourly_step: "e_step",
      show_current: "e_show_current", show_attributes: "e_show_attrs", show_forecast: "e_show_forecast", show_quality: "e_show_quality",
      show_wind: "e_show_wind", show_toggle: "e_show_toggle", attributes: "e_attrs", irradiance_entity: "e_irr", background: "e_bg",
      clouds: "e_clouds", cloud_opacity: "e_cloud_op", animations: "e_anim", font: "e_font", font_scale: "e_font_scale", spacing: "e_spacing",
      radius: "e_radius", icon_size: "e_icon", accent_color: "e_accent", rain_color: "e_rain_color" };
    return this._t(m[schema.name] || schema.name);
  }

  _update() {
    if (!this._hass && !this._config) return;
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.addEventListener("value-changed", (ev) => {
        ev.stopPropagation();
        // Nur Abweichungen von den Standardwerten speichern -> übersichtliches YAML
        const value = {};
        Object.entries(ev.detail.value).forEach(([k, v]) => {
          if (["type", "entity", "layout"].includes(k) || JSON.stringify(v) !== JSON.stringify(WF_DEFAULTS[k])) {
            if (v !== "" && v !== undefined) value[k] = v;
          }
        });
        this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: value }, bubbles: true, composed: true }));
      });
      this.appendChild(this._form);
    }
    this._form.hass = this._hass;
    this._form.data = this._config;
    this._form.schema = this._schema();
    this._form.computeLabel = (s) => this._label(s);
  }
}

if (!customElements.get("weather-fusion-card")) customElements.define("weather-fusion-card", WeatherFusionCard);
if (!customElements.get("weather-fusion-card-editor")) customElements.define("weather-fusion-card-editor", WeatherFusionCardEditor);
window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === "weather-fusion-card")) {
  window.customCards.push({
    type: "weather-fusion-card",
    name: "Weather Fusion Card",
    description: "Station + Prognose: 4 Layouts, Wolken, Schrift, Abstände – alles grafisch einstellbar",
    preview: true,
    documentationURL: "https://github.com/Loewenalexander/weather_fusion",
  });
}
console.info(`%c WEATHER-FUSION-CARD %c ${WF_VERSION} `, "background:#f59e0b;color:#fff;font-weight:bold", "background:#334155;color:#fff");
