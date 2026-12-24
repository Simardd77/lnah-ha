import { LnahCard, define, t, esc, streakText } from "../lib/base.js";

const COLS = {
  gp: (r) => r.games_played, w: (r) => r.wins, l: (r) => r.losses, otl: (r) => r.ot_losses, sol: (r) => r.so_losses,
  pts: (r) => r.points, gf: (r) => r.goals_for, ga: (r) => r.goals_against,
  diff: (r) => { const d = Number(r.goal_diff); return d > 0 ? `+${d}` : d; },
  pct: (r) => (r.percentage ?? "") === "" ? "" : Number(r.percentage).toFixed(3).replace(/^0/, ""),
  last10: (r) => r.last10 || "–",
};

class LnahStandingsCard extends LnahCard {
  static key = "standings";
  static check = (st) => Array.isArray(st.attributes.teams);
  static defaults = { columns: ["gp", "w", "l", "otl", "sol", "pts", "gf", "ga", "diff", "strk"], show_name: true };
  static css = `
    td.rk { color: var(--secondary-text-color); width: 1.6em; }
    td.pts, th.pts { font-weight: 700; }
    ha-card { container-type: inline-size; }
    .wrap { padding-left: 10px; padding-right: 10px; }
    td, th { padding-left: 3px; padding-right: 3px; }
    td.l .name { min-width: 0; }
    .abbr { display: none; }
    /* No scrollbar: drop the secondary columns when the card gets narrow. */
    @container (max-width: 560px) {
      .full { display: none; }
      .abbr { display: inline; }
    }
    @container (max-width: 480px) {
      .c-gf, .c-ga { display: none; }
    }
    @container (max-width: 380px) {
      .c-diff, .c-strk, .c-sol { display: none; }
    }
  `;

  render(st, hass) {
    const c = this._config;
    const rows = [...(st.attributes.teams || [])].sort((a, b) => Number(a.rank) - Number(b.rank));
    if (!rows.length) return `<div class="empty">${esc(t(hass, "no_data"))}</div>`;
    const me = String(c.highlight || st.attributes.team_id || "");
    const cell = (k, r) => k === "strk" ? streakText(hass, r.streak) : (COLS[k]?.(r) ?? "");
    const head = `<tr><th class="l" colspan="2">${esc(t(hass, "team"))}</th>${c.columns.map((k) => `<th class="c-${k} ${k === "pts" ? "pts" : ""}" title="">${esc(t(hass, k))}</th>`).join("")}</tr>`;
    const line = (r) => `<tr class="${String(r.team_id) === me ? "me" : ""}"><td class="rk">${esc(r.rank)}</td><td class="l"><span class="name"><img class="logo" src="${esc(r.logo)}" alt="">${c.show_name ? `<span class="full">${esc(r.name)}</span><span class="abbr">${esc(r.abbr)}</span>` : esc(r.abbr)}</span></td>${c.columns.map((k) => `<td class="c-${k} ${k === "pts" ? "pts" : ""}">${esc(cell(k, r))}</td>`).join("")}</tr>`;
    return `<div class="wrap"><table>${head}${rows.map(line).join("")}</table></div>`;
  }
  static sizeHint = 8;
}
define("lnah-standings-card", LnahStandingsCard, { name: "LNAH standings", description: "League standings" });
