import { LnahCard, define, t, esc, avatar, mini } from "../lib/base.js";

class LnahSuspensionsCard extends LnahCard {
  static key = "suspensions";
  static check = (st) => Array.isArray(st.attributes.suspensions);
  static defaults = { show_photo: true };
  static css = `
    .s { display:grid; grid-template-columns: 40px 1fr auto; gap: 10px; align-items:center; padding: 8px 0; border-bottom: 1px solid var(--divider-color); }
    .s:last-child { border-bottom: none; }
    .s > img { height: 26px; width: 26px; object-fit: contain; }
    .s .n { font-weight: 600; line-height: 1.2; }
    .s .x { font-size: .78em; color: var(--secondary-text-color); font-weight: 400; }
    .s .r { text-align: right; font-variant-numeric: tabular-nums; }
    .s .r .a { font-weight: 700; }
    .s .r .b { font-size: .78em; color: var(--secondary-text-color); }
  `;

  render(st, hass) {
    const rows = st.attributes.suspensions || [];
    if (!rows.length) return `<div class="empty">${esc(t(hass, "no_suspension"))}</div>`;
    const teams = st.attributes.teams || {};
    const body = rows.map((r) => {
      const team = teams[r.team_id] || {};
      const served = r.served_games ? ` (${r.served_games.split("\n").join(", ")})` : "";
      return `<div class="s">${this._config.show_photo ? avatar(r.photo, r.name, 40) : `<img src="${esc(team.logo)}" alt="">`}
        <div class="n">${esc(r.name)}<div class="x">${this._config.show_photo ? mini(team.logo) : ""}${esc(team.name || r.team_name || "")}</div></div>
        <div class="r"><div class="a">${esc(t(hass, "susp_games", { n: r.games ?? "?" }))}</div><div class="b">${esc(t(hass, "susp_served", { n: r.served ?? 0 }))}${esc(served)}</div></div></div>`;
    }).join("");
    return `<div class="wrap">${body}</div>`;
  }
  static sizeHint = 4;
}
define("lnah-suspensions-card", LnahSuspensionsCard, { name: "LNAH suspensions", description: "Players currently suspended" });
