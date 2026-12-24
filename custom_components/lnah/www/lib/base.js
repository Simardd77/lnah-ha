// Shared helpers for the LNAH cards: i18n, entity lookup, styling, base class.
const STRINGS = {
  en: {
    in: "Live", final: "Final", ot: "OT", so: "SO", home: "Home", away: "Away",
    cancelled: "Cancelled", today: "Today", tomorrow: "Tomorrow",
    no_game: "No upcoming game", no_data: "No data available yet",
    team: "Team", standings: "Standings", schedule: "Schedule", all: "All", upcoming: "Upcoming", past: "Results",
    gp: "GP", w: "W", l: "L", otl: "OTL", sol: "SOL", pts: "PTS", gf: "GF", ga: "GA", diff: "DIFF", strk: "STRK", last10: "L10", pct: "PCT",
    wl_W: "W", wl_L: "L", wl_OTW: "OTW", wl_OTL: "OTL", wl_SOW: "SOW", wl_SOL: "SOL",
    tv: "TV", tickets: "Tickets",
    stars: "Weekly stars", week: "Week", star_1: "First star", star_2: "Second star", star_3: "Third star",
    suspensions: "Suspensions", no_suspension: "No suspension", susp_games: "{n} games", susp_served: "{n} served",
    trades: "Trades", no_trade: "No trade",
    roster: "Roster", forwards: "Forwards", defense: "Defense", goalies: "Goalies", staff: "Staff", player: "Player",
    pm: "+/-", pim: "PIM", sv: "SV%", gaa: "GAA", so_short: "SO", rookie: "Rookie",
    protected: "Protected players", no_players: "No player",
    cat_points: "Points", cat_goals: "Goals", cat_assists: "Assists", cat_plus_minus: "Plus/minus",
    cat_penalty_minutes: "Penalty minutes", cat_power_play_goals: "Power-play goals",
    cat_wins: "Wins", cat_save_percentage: "Save %", cat_goals_against_average: "GAA", cat_shutouts: "Shutouts",
    more: "and {n} more", goals_short: "G", assists_short: "A", pos: "Pos",
    missing_entity: "LNAH entity not found. Set `entity` to any entity of your team.",
  },
  fr: {
    in: "En direct", final: "Final", ot: "Prol.", so: "TB", home: "Domicile", away: "Visiteur",
    cancelled: "Annulé", today: "Aujourd'hui", tomorrow: "Demain",
    no_game: "Aucun match à venir", no_data: "Aucune donnée pour l'instant",
    team: "Équipe", standings: "Classement", schedule: "Calendrier", all: "Tous", upcoming: "À venir", past: "Résultats",
    gp: "PJ", w: "V", l: "D", otl: "DP", sol: "DT", pts: "PTS", gf: "BP", ga: "BC", diff: "DIFF", strk: "SÉQ", last10: "10D", pct: "%",
    wl_W: "V", wl_L: "D", wl_OTW: "VP", wl_OTL: "DP", wl_SOW: "VTB", wl_SOL: "DTB",
    tv: "Télé", tickets: "Billets",
    stars: "Étoiles de la semaine", week: "Semaine", star_1: "Première étoile", star_2: "Deuxième étoile", star_3: "Troisième étoile",
    suspensions: "Suspensions", no_suspension: "Aucune suspension", susp_games: "{n} matchs", susp_served: "{n} purgés",
    trades: "Transactions", no_trade: "Aucune transaction",
    roster: "Effectif", forwards: "Attaquants", defense: "Défenseurs", goalies: "Gardiens", staff: "Personnel", player: "Joueur",
    pm: "+/-", pim: "Min. pén.", sv: "% arrêts", gaa: "Moy.", so_short: "BL", rookie: "Recrue",
    protected: "Joueurs protégés", no_players: "Aucun joueur",
    cat_points: "Points", cat_goals: "Buts", cat_assists: "Passes", cat_plus_minus: "Plus/moins",
    cat_penalty_minutes: "Minutes de pénalité", cat_power_play_goals: "Buts en avantage numérique",
    cat_wins: "Victoires", cat_save_percentage: "% d'arrêts", cat_goals_against_average: "Moyenne de buts contre", cat_shutouts: "Blanchissages",
    more: "et {n} autres", goals_short: "B", assists_short: "A", pos: "Pos",
    missing_entity: "Entité LNAH introuvable. Indiquez `entity` avec n'importe quelle entité de votre équipe.",
  },
};
export function t(hass, key, vars) {
  const lang = (hass?.locale?.language || hass?.language || "en").slice(0, 2);
  let s = (STRINGS[lang] && STRINGS[lang][key]) ?? STRINGS.en[key] ?? key;
  if (vars) for (const [k, v] of Object.entries(vars)) s = s.replace(`{${k}}`, v);
  return s;
}
// Positions and staff roles come from the site in French.
const POSITIONS_EN = {
  "AG": "LW", "AD": "RW", "AV": "F", "Gardien": "Goalie", "Centre": "Center", "Ailier gauche": "Left wing",
  "Ailier droit": "Right wing", "Défenseur": "Defense", "Avant": "Forward", "Joueur": "Player",
  "Entraîneur-Chef": "Head coach", "Assistant Entraineur": "Assistant coach",
  "Préposé à l'équipement": "Equipment manager", "Thérapeute": "Therapist", "Préposé aux bâtons": "Stick attendant",
};
export function posText(hass, raw) {
  if (!raw || lang(hass).startsWith("fr")) return raw || "";
  return POSITIONS_EN[raw] || raw;
}
// The site writes streaks in French ("3V", "2D"); show W/L in other languages.
export function streakText(hass, raw) {
  if (!raw || lang(hass).startsWith("fr")) return raw || "–";
  return String(raw).replace(/^(\d+)V$/, "$1W").replace(/^(\d+)D$/, "$1L");
}
export const lang = (hass) => (hass?.locale?.language || hass?.language || "en");

export function esc(v) {
  return String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

export function fmtDate(hass, iso, opts) {
  if (!iso) return "";
  return new Date(iso).toLocaleString(lang(hass), opts);
}

// Find the LNAH entity with the given translation key, next to `config.entity`.
export function findEntity(hass, config, key, check) {
  const reg = hass.entities || {};
  const given = config.entity;
  if (given && reg[given]?.translation_key === key) return given;
  if (given && hass.states[given] && check && check(hass.states[given])) return given;
  const device = given ? reg[given]?.device_id : null;
  for (const [id, e] of Object.entries(reg)) {
    if (e.platform !== "lnah" || e.translation_key !== key) continue;
    if (!device || e.device_id === device) return id;
  }
  if (check) {
    for (const [id, st] of Object.entries(hass.states)) {
      if (id.startsWith("sensor.") && check(st)) {
        if (!device || reg[id]?.device_id === device) return id;
      }
    }
  }
  return null;
}

// Round photo of a player, or the initials when the league has no photo.
export function avatar(photo, name, size = 28) {
  const box = `width:${size}px;height:${size}px;`;
  if (photo) return `<img class="avatar" style="${box}" src="${esc(photo)}" alt="">`;
  const initials = String(name || "").split(/\s+/).map((w) => w[0]).filter(Boolean).slice(0, 2).join("").toUpperCase();
  return `<span class="avatar ph" style="${box}line-height:${size}px;font-size:${Math.round(size * 0.4)}px">${esc(initials)}</span>`;
}
// Small team logo shown next to a name.
export const mini = (logo) => (logo ? `<img class="mini" src="${esc(logo)}" alt="">` : "");
export const BASE_CSS = `
  .avatar { border-radius: 50%; object-fit: cover; flex: none; display: inline-block; vertical-align: middle; background: var(--divider-color); }
  .avatar.ph { text-align: center; color: var(--secondary-text-color); font-weight: 600; }
  .mini { height: 14px; width: 14px; object-fit: contain; vertical-align: -2px; margin-right: 4px; }
  :host { display: block; }
  ha-card { overflow: hidden; }
  .wrap { padding: 12px 16px 16px; }
  .title { display:flex; align-items:center; gap:8px; font-size: 0.95em; font-weight: 600;
           color: var(--secondary-text-color); padding: 12px 16px 0; text-transform: uppercase; letter-spacing: .04em; }
  .title img { height: 20px; }
  .muted { color: var(--secondary-text-color); }
  .center { text-align:center; }
  .empty { padding: 24px 16px; text-align:center; color: var(--secondary-text-color); }
  table { width:100%; border-collapse: collapse; font-size: 0.9em; }
  th { text-align:right; color: var(--secondary-text-color); font-weight: 600; font-size: .78em; padding: 6px 4px;
       border-bottom: 1px solid var(--divider-color); white-space: nowrap; }
  td { text-align:right; padding: 6px 4px; border-bottom: 1px solid var(--divider-color); white-space: nowrap;
       font-variant-numeric: tabular-nums; }
  th:first-child, td:first-child, th.l, td.l { text-align:left; }
  tr:last-child td { border-bottom: none; }
  tr.me td { background: color-mix(in srgb, var(--lnah-accent, var(--primary-color)) 14%, transparent); }
  th.sort { cursor:pointer; }
  th.active { color: var(--primary-text-color); }
  .logo { height: 22px; width: 22px; object-fit: contain; vertical-align: middle; }
  .name { display:inline-flex; align-items:center; gap:8px; }
  .chip { display:inline-block; min-width: 1.6em; text-align:center; border-radius: 6px; padding: 1px 6px; font-size: .78em;
          font-weight: 700; color: #fff; background: var(--secondary-text-color); }
  .chip.W, .chip.OTW, .chip.SOW { background: var(--success-color, #43a047); }
  .chip.L { background: var(--error-color, #db4437); }
  .chip.OTL, .chip.SOL { background: var(--warning-color, #ffa600); }
  .tabs { display:flex; gap:4px; padding: 8px 12px 0; flex-wrap: wrap; }
  .tab { cursor:pointer; padding: 4px 12px; border-radius: 16px; font-size:.85em; color: var(--secondary-text-color);
         border: 1px solid var(--divider-color); background: none; }
  .tab.on { color: var(--text-primary-color, #fff); background: var(--lnah-accent, var(--primary-color)); border-color: transparent; }
  .scroll { overflow-x:auto; }
  a { color: var(--primary-color); }
`;

export class LnahCard extends HTMLElement {
  // Subclasses set: static key (translation_key of the entity to read).
  static key = "game";
  static check = null;

  setConfig(config) {
    this._config = { ...(this.constructor.defaults || {}), ...config };
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    this._lastSig = null;
    if (this._hass) this._update();
  }

  set hass(hass) {
    this._hass = hass;
    this._update();
  }

  // Masonry views place a card in the shortest column, using this size (1 = 50 px).
  // Before the first render there is nothing to measure, so use the class estimate.
  getCardSize() {
    const height = this.offsetHeight || 0;
    if (height > 0) return Math.max(2, Math.ceil(height / 50));
    return this.constructor.sizeHint ?? 6;
  }

  // Sections views: full width, height follows the content.
  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  connectedCallback() {
    if (this.constructor.tick) {
      this._timer = setInterval(() => { this._lastSig = null; this._update(); }, this.constructor.tick);
    }
  }
  disconnectedCallback() { clearInterval(this._timer); }

  _entityId() {
    return findEntity(this._hass, this._config, this.constructor.key, this.constructor.check);
  }

  _update() {
    if (!this._hass || !this._config) return;
    const id = this._entityId();
    const st = id ? this._hass.states[id] : null;
    const sig = st ? st : id;
    if (sig === this._lastSig && lang(this._hass) === this._lang && !this._dirty) return;
    this._lastSig = sig;
    this._lang = lang(this._hass);
    this._dirty = false;
    this._entity = id;
    this._st = st;
    let body;
    try {
      body = st ? this.render(st, this._hass) : `<div class="empty">${esc(t(this._hass, "missing_entity"))}</div>`;
    } catch (err) {
      console.error(`[lnah] ${this.localName} failed to render ${id}`, err);
      body = `<div class="empty">${esc(this.localName)}: ${esc(err?.message || err)}<br><small>${esc(id || "")}</small></div>`;
    }
    const html = `<style>${BASE_CSS}${this.constructor.css || ""}</style><ha-card>${this._header(st)}${body}</ha-card>`;
    // Nothing visible changed (for example only "last_update"): leave the DOM alone.
    if (html === this._html) return;
    this._html = html;

    // Keep the images that are already loaded instead of recreating them, which
    // makes them flash on every refresh.
    const kept = new Map();
    for (const img of this.shadowRoot.querySelectorAll("img")) {
      const src = img.getAttribute("src");
      if (!kept.has(src)) kept.set(src, []);
      kept.get(src).push(img);
    }
    this.shadowRoot.innerHTML = html;
    for (const fresh of this.shadowRoot.querySelectorAll("img")) {
      const old = kept.get(fresh.getAttribute("src"))?.shift();
      if (!old) continue;
      old.className = fresh.className;
      old.style.cssText = fresh.style.cssText;
      old.alt = fresh.alt;
      fresh.replaceWith(old);
    }
    this._bind();
  }

  // `card_title` replaces the title, `show_title: false` hides it. Cards of a team
  // can define defaultTitle(st, hass), for example "Schedule - Team name".
  _header(st) {
    const c = this._config;
    if (c.show_title === false) return "";
    const title = c.card_title || c.title || this.defaultTitle?.(st, this._hass);
    return title ? `<div class="title">${esc(title)}</div>` : "";
  }

  _bind() {
    this.shadowRoot.querySelectorAll("[data-tab]").forEach((el) =>
      el.addEventListener("click", () => { this._tab = el.dataset.tab; this._dirty = true; this._update(); }));
    this.shadowRoot.querySelectorAll("[data-sort]").forEach((el) =>
      el.addEventListener("click", () => { this._sort = el.dataset.sort; this._dirty = true; this._update(); }));
    this.shadowRoot.querySelectorAll("img").forEach((img) =>
      img.addEventListener("error", () => { img.style.visibility = "hidden"; }, { once: true }));
    this.shadowRoot.querySelectorAll("[data-url]").forEach((el) =>
      el.addEventListener("click", () => this._open(el.dataset.url)));
  }

  _open(url) {
    if (!url) return;
    if (url === "more-info") {
      this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId: this._entity } }));
    } else {
      window.open(url, "_blank", "noopener");
    }
  }

  accent(st) { return st?.attributes?.team_colors?.[0] || "var(--primary-color)"; }
}

export function define(name, cls, meta) {
  if (!customElements.get(name)) customElements.define(name, cls);
  window.customCards = window.customCards || [];
  if (!window.customCards.some((c) => c.type === name)) {
    window.customCards.push({ type: name, name: meta.name, description: meta.description, preview: false });
  }
}

export function chip(hass, result) {
  if (!result) return "";
  return `<span class="chip ${esc(result)}">${esc(t(hass, "wl_" + result))}</span>`;
}
