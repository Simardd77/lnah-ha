import { LnahCard, define, t, esc, posText, avatar } from "../lib/base.js";

class LnahProtectedCard extends LnahCard {
  static key = "protected_players";
  static check = (st) => Array.isArray(st.attributes.players) && st.attributes.teams !== undefined;
  static defaults = { limit: 20, show_photo: true };
  static css = `
    .tab img { height: 18px; width: 18px; object-fit: contain; vertical-align: middle; }
    .tab.on img { filter: none; }
    .p { display:flex; justify-content: space-between; gap: 12px; padding: 6px 0; border-bottom: 1px solid var(--divider-color); }
    .p:last-child { border-bottom: none; }
    .nm { display: inline-flex; align-items: center; gap: 8px; }
    .p span:last-child { color: var(--secondary-text-color); text-align: right; }
    .more { padding-top: 8px; font-size: .85em; color: var(--secondary-text-color); text-align: center; }
  `;

  render(st, hass) {
    const c = this._config;
    const all = st.attributes.players || [];
    const teams = st.attributes.teams || {};
    if (!all.length) return `<div class="empty">${esc(t(hass, "no_players"))}</div>`;
    const ids = Object.keys(teams).filter((id) => all.some((p) => String(p.team_id) === id));
    const mine = String(c.team_id || st.attributes.team_id || "");
    const tab = ids.includes(this._tab) ? this._tab : (ids.includes(mine) ? mine : ids[0]);
    const tabs = `<div class="tabs">${ids.map((id) => `<button class="tab ${id === tab ? "on" : ""}" data-tab="${esc(id)}" title="${esc(teams[id].name)}"><img src="${esc(teams[id].logo)}" alt="${esc(teams[id].abbr)}"></button>`).join("")}</div>`;
    const rows = all.filter((p) => String(p.team_id) === tab).sort((a, b) => String(a.name).localeCompare(b.name));
    const shown = rows.slice(0, c.limit);
    const body = shown.map((p) => `<div class="p"><span class="nm">${c.show_photo ? avatar(p.photo, p.name, 24) : ""}${esc(p.name)}</span><span>${esc(posText(hass, p.pos))}</span></div>`).join("");
    const more = rows.length > shown.length ? `<div class="more">${esc(t(hass, "more", { n: rows.length - shown.length }))}</div>` : "";
    return `${tabs}<div class="wrap">${body}${more}</div>`;
  }
  static sizeHint = 12;
}
define("lnah-protected-card", LnahProtectedCard, { name: "LNAH protected players", description: "Protected players of each team" });
