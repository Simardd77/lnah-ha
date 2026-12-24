import { LnahCard, define, t, esc, avatar, mini } from "../lib/base.js";

const pct = (v) => Number(v).toFixed(3).replace(/^0/, "");
const CATEGORIES = {
  points: { list: "skaters", key: "pts" },
  goals: { list: "skaters", key: "g" },
  assists: { list: "skaters", key: "a" },
  plus_minus: { list: "skaters", key: "pm", fmt: (v) => (v > 0 ? `+${v}` : v) },
  penalty_minutes: { list: "skaters", key: "pim" },
  power_play_goals: { list: "skaters", key: "ppg" },
  wins: { list: "goalies", key: "wins" },
  save_percentage: { list: "goalies", key: "sv_pct", fmt: pct, rate: true },
  goals_against_average: { list: "goalies", key: "gaa", fmt: (v) => Number(v).toFixed(2), rate: true, asc: true },
  shutouts: { list: "goalies", key: "shutouts" },
};

class LnahLeadersCard extends LnahCard {
  static key = "league_leaders";
  static check = (st) => Array.isArray(st.attributes.skaters) && Array.isArray(st.attributes.goalies);
  static defaults = {
    categories: ["points", "goals", "assists", "plus_minus", "wins", "save_percentage", "goals_against_average"],
    limit: 10,
    min_games: 5,
    show_photo: true,
  };
  static css = `
    .r { display:grid; grid-template-columns: 1.6em 34px 1fr auto; gap: 8px; align-items:center; padding: 6px 0; border-bottom: 1px solid var(--divider-color); }
    .r:last-child { border-bottom: none; }
    .r.me { background: color-mix(in srgb, var(--primary-color) 10%, transparent); margin: 0 -8px; padding-left: 8px; padding-right: 8px; border-radius: 8px; }
    .r .rk { color: var(--secondary-text-color); font-variant-numeric: tabular-nums; }
    .r > img { height: 24px; width: 24px; object-fit: contain; }
    .r .n { font-weight: 600; line-height: 1.2; }
    .r .x { font-size: .78em; color: var(--secondary-text-color); font-weight: 400; }
    .r .v { font-weight: 700; font-variant-numeric: tabular-nums; text-align: right; }
  `;

  render(st, hass) {
    const c = this._config;
    const cats = (c.categories || []).filter((k) => CATEGORIES[k]);
    if (!cats.length) return `<div class="empty">${esc(t(hass, "no_data"))}</div>`;
    const tab = cats.includes(this._tab) ? this._tab : cats[0];
    const cat = CATEGORIES[tab];
    const teams = st.attributes.teams || {};
    const me = String(c.highlight || st.attributes.team_id || "");
    let rows = (st.attributes[cat.list] || []).filter((r) => r[cat.key] !== null && r[cat.key] !== undefined);
    if (cat.rate) rows = rows.filter((r) => (r.gp || 0) >= c.min_games);
    rows = [...rows].sort((a, b) => (cat.asc ? a[cat.key] - b[cat.key] : b[cat.key] - a[cat.key])).slice(0, c.limit);
    const tabs = `<div class="tabs">${cats.map((k) => `<button class="tab ${k === tab ? "on" : ""}" data-tab="${esc(k)}">${esc(t(hass, "cat_" + k))}</button>`).join("")}</div>`;
    if (!rows.length) return `${tabs}<div class="empty">${esc(t(hass, "no_data"))}</div>`;
    const fmt = cat.fmt || ((v) => v);
    const body = rows.map((r, i) => {
      const team = teams[r.team_id] || {};
      const lead = c.show_photo ? avatar(r.photo, r.name, 34) : `<img src="${esc(team.logo)}" alt="">`;
      return `<div class="r ${String(r.team_id) === me ? "me" : ""}"><span class="rk">${i + 1}</span>${lead}
        <div class="n">${esc(r.name)}<div class="x">${c.show_photo ? mini(team.logo) : ""}${esc(r.abbr || team.abbr || "")} · ${esc(t(hass, "gp"))} ${esc(r.gp)}</div></div>
        <span class="v">${esc(fmt(r[cat.key]))}</span></div>`;
    }).join("");
    return `${tabs}<div class="wrap">${body}</div>`;
  }
  static sizeHint = 8;
}
define("lnah-leaders-card", LnahLeadersCard, { name: "LNAH league leaders", description: "Best skaters and goalies of the league" });
