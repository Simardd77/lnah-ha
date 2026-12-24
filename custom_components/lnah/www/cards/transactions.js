import { LnahCard, define, t, esc, fmtDate } from "../lib/base.js";

class LnahTransactionsCard extends LnahCard {
  static key = "transactions";
  static check = (st) => Array.isArray(st.attributes.transactions);
  static defaults = { limit: 6 };
  static css = `
    .t { padding: 8px 0; border-bottom: 1px solid var(--divider-color); }
    .t:last-child { border-bottom: none; }
    .t .d { font-size: .78em; color: var(--secondary-text-color); margin-bottom: 4px; text-transform: uppercase; letter-spacing: .04em; }
    .t .sides { display:grid; grid-template-columns: 1fr 1fr; gap: 12px; }
    .t .side { min-width: 0; }
    .t .team { display:flex; align-items:center; gap: 6px; font-weight: 600; margin-bottom: 2px; }
    .t .team img { height: 22px; width: 22px; object-fit: contain; }
    .t .it { font-size: .9em; line-height: 1.3; }
    .t .it.pick { color: var(--secondary-text-color); }
    .t.me { background: color-mix(in srgb, var(--primary-color) 10%, transparent); margin: 0 -8px; padding-left: 8px; padding-right: 8px; border-radius: 8px; }
  `;

  render(st, hass) {
    const rows = (st.attributes.transactions || []).slice(0, this._config.limit);
    if (!rows.length) return `<div class="empty">${esc(t(hass, "no_trade"))}</div>`;
    const teams = st.attributes.teams || {};
    const me = String(this._config.highlight || st.attributes.team_id || "");
    const side = (s) => {
      const team = teams[s.team_id] || {};
      const items = s.items.map((i) => `<div class="it ${/choix|pick/i.test(i) ? "pick" : ""}">${esc(i)}</div>`).join("");
      return `<div class="side"><div class="team"><img src="${esc(team.logo)}" alt="">${esc(team.abbr || "")}</div>${items}</div>`;
    };
    const body = rows.map((r) => {
      const day = r.date ? fmtDate(hass, `${r.date}T12:00:00Z`, { timeZone: "UTC", year: "numeric", month: "long", day: "numeric" }) : r.date_text;
      const mine = me && (String(r.a.team_id) === me || String(r.b.team_id) === me);
      return `<div class="t ${mine ? "me" : ""}"><div class="d">${esc(day)}</div><div class="sides">${side(r.a)}${side(r.b)}</div></div>`;
    }).join("");
    return `<div class="wrap">${body}</div>`;
  }
  static sizeHint = 7;
}
define("lnah-transactions-card", LnahTransactionsCard, { name: "LNAH trades", description: "Latest trades between teams" });
