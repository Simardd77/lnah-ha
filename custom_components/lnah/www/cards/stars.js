import { LnahCard, define, t, esc, posText, avatar, mini } from "../lib/base.js";

const STAR_COLORS = ["#d4af37", "#a8a8a8", "#cd7f32"];

class LnahStarsCard extends LnahCard {
  static key = "weekly_stars";
  static check = (st) => Array.isArray(st.attributes.weeks);
  static defaults = { weeks: 3, show_photo: true };
  static css = `
    .s { display:grid; grid-template-columns: 28px 44px 1fr; gap: 10px; align-items:center; padding: 8px 0; border-bottom: 1px solid var(--divider-color); }
    .s:last-child { border-bottom: none; }
    .s .star { font-size: 1.6em; line-height: 1; text-align:center; }
    .s > img { height: 26px; width: 26px; object-fit: contain; }
    .s .n { font-weight: 600; line-height: 1.2; }
    .s .x { font-size: .78em; color: var(--secondary-text-color); font-weight: 400; }
  `;

  render(st, hass) {
    const c = this._config;
    const weeks = (st.attributes.weeks || []).filter((w) => w.stars?.length).slice(0, Math.max(1, c.weeks));
    if (!weeks.length) return `<div class="empty">${esc(t(hass, "no_data"))}</div>`;
    const tab = weeks.some((w) => String(w.id) === this._tab) ? this._tab : String(weeks[0].id);
    const week = weeks.find((w) => String(w.id) === tab);
    const teams = st.attributes.teams || {};
    const tabs = weeks.length > 1
      ? `<div class="tabs">${weeks.map((w) => `<button class="tab ${String(w.id) === tab ? "on" : ""}" data-tab="${esc(w.id)}">${esc(t(hass, "week"))} ${esc(w.week ?? "")}</button>`).join("")}</div>` : "";
    const body = week.stars.map((s) => {
      const team = teams[s.team_id] || {};
      const num = s.number != null ? `#${s.number} · ` : "";
      return `<div class="s"><span class="star" style="color:${STAR_COLORS[s.rank - 1] || STAR_COLORS[2]}">★</span>${c.show_photo ? avatar(s.photo, s.name, 44) : `<img src="${esc(team.logo)}" alt="">`}
        <div class="n">${esc(s.name)}<div class="x">${esc(t(hass, "star_" + s.rank))} · ${esc(num)}${esc(posText(hass, s.pos))} · ${c.show_photo ? mini(team.logo) : ""}${esc(s.abbr || team.abbr || "")}</div></div></div>`;
    }).join("");
    return `${tabs}<div class="wrap">${body}</div>`;
  }
  static sizeHint = 5;
}
define("lnah-stars-card", LnahStarsCard, { name: "LNAH weekly stars", description: "The three stars of each week" });
