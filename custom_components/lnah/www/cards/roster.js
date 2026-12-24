import { LnahCard, define, t, esc, posText, avatar } from "../lib/base.js";

const DEFENSE = ["D"];
const COLS = ["gp", "g", "a", "pts", "pm", "pim"];
const LABEL = { gp: "gp", g: "goals_short", a: "assists_short", pts: "pts", pm: "pm", pim: "pim" };

class LnahRosterCard extends LnahCard {
  static key = "roster";
  static check = (st) => Array.isArray(st.attributes.players) && Array.isArray(st.attributes.goalies);
  static defaults = { show_staff: true, show_photo: true };
  static css = `
    ha-card { container-type: inline-size; }
    .wrap { padding-left: 10px; padding-right: 10px; }
    .grp { margin: 12px 0 2px; font-size:.78em; text-transform: uppercase; letter-spacing:.05em; color: var(--secondary-text-color); font-weight:600; }
    .grp:first-child { margin-top: 0; }
    td.no { color: var(--secondary-text-color); width: 2em; }
    td.pos { color: var(--secondary-text-color); }
    td, th { padding-left: 3px; padding-right: 3px; }
    td.l { white-space: normal; }
    .nm { display: inline-flex; align-items: center; gap: 8px; }
    th.sort { cursor: pointer; }
    .staff { font-size: .9em; display:flex; justify-content: space-between; gap: 12px; padding: 4px 0; border-bottom: 1px solid var(--divider-color); }
    .staff:last-child { border-bottom: none; }
    .staff span:last-child { color: var(--secondary-text-color); text-align: right; }
    @container (max-width: 400px) { .c-pim, .c-pm { display: none; } }
  `;

  render(st, hass) {
    const c = this._config;
    const { players, goalies, staff } = st.attributes;
    if (!players.length && !goalies.length) return `<div class="empty">${esc(t(hass, "no_data"))}</div>`;
    const sort = COLS.includes(this._sort) ? this._sort : "pts";
    const bySort = (a, b) => (b[sort] ?? -999) - (a[sort] ?? -999) || String(a.name).localeCompare(b.name);
    const head = `<tr><th>#</th><th class="l">${esc(t(hass, "player"))}</th><th>${esc(t(hass, "pos"))}</th>${COLS.map((k) => `<th class="sort c-${k} ${k === sort ? "active" : ""}" data-sort="${k}">${esc(t(hass, LABEL[k]))}</th>`).join("")}</tr>`;
    const line = (p) => `<tr><td class="no">${esc(p.number ?? "")}</td><td class="l"><span class="nm">${c.show_photo ? avatar(p.photo, p.name, 26) : ""}${esc(p.name)}</span></td><td class="pos">${esc(posText(hass, p.pos))}</td>${COLS.map((k) => `<td class="c-${k} ${k === "pts" ? "pts" : ""}">${esc(k === "pm" && p.pm > 0 ? `+${p.pm}` : (p[k] ?? ""))}</td>`).join("")}</tr>`;
    const section = (title, rows) => rows.length
      ? `<div class="grp">${esc(title)}</div><table>${head}${[...rows].sort(bySort).map(line).join("")}</table>` : "";
    const fwd = players.filter((p) => !DEFENSE.includes(p.pos));
    const def = players.filter((p) => DEFENSE.includes(p.pos));
    const gHead = `<tr><th>#</th><th class="l">${esc(t(hass, "player"))}</th><th>${esc(t(hass, "gp"))}</th><th>${esc(t(hass, "w"))}</th><th>${esc(t(hass, "l"))}</th><th>${esc(t(hass, "sv"))}</th><th>${esc(t(hass, "gaa"))}</th><th>${esc(t(hass, "so_short"))}</th></tr>`;
    const gLine = (g) => `<tr><td class="no">${esc(g.number ?? "")}</td><td class="l"><span class="nm">${c.show_photo ? avatar(g.photo, g.name, 26) : ""}${esc(g.name)}</span></td><td>${esc(g.gp ?? "")}</td><td>${esc(g.wins ?? "")}</td><td>${esc(g.losses ?? "")}</td><td>${g.sv_pct == null ? "" : esc(Number(g.sv_pct).toFixed(3).replace(/^0/, ""))}</td><td>${g.gaa == null ? "" : esc(Number(g.gaa).toFixed(2))}</td><td>${esc(g.shutouts ?? "")}</td></tr>`;
    const goalieSection = goalies.length
      ? `<div class="grp">${esc(t(hass, "goalies"))}</div><table>${gHead}${[...goalies].sort((a, b) => (b.gp ?? 0) - (a.gp ?? 0)).map(gLine).join("")}</table>` : "";
    const staffSection = c.show_staff && staff?.length
      ? `<div class="grp">${esc(t(hass, "staff"))}</div>${staff.map((s) => `<div class="staff"><span>${esc(s.name)}</span><span>${esc(posText(hass, s.role))}</span></div>`).join("")}` : "";
    return `<div class="wrap">${section(t(hass, "forwards"), fwd)}${section(t(hass, "defense"), def)}${goalieSection}${staffSection}</div>`;
  }
  defaultTitle(st, hass) {
    const name = st.attributes.team_name;
    return name ? `${t(hass, "roster")} - ${name}` : "";
  }
  static sizeHint = 16;
}
define("lnah-roster-card", LnahRosterCard, { name: "LNAH roster", description: "Players, goalies and staff of a team" });
