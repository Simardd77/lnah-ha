import { LnahCard, define, t, esc, fmtDate, chip } from "../lib/base.js";

class LnahScheduleCard extends LnahCard {
  static key = "schedule_list";
  static check = (st) => Array.isArray(st.attributes.games) && st.attributes.games[0]?.opponent_id !== undefined;
  static defaults = { mode: "tabs", limit: 8 };
  static css = `
    .g { display:grid; grid-template-columns: 62px 1fr auto; gap: 10px; align-items:center; padding: 8px 0; border-bottom: 1px solid var(--divider-color); }
    .g:last-child { border-bottom: none; }
    .g .d { font-size:.8em; line-height:1.25; color: var(--secondary-text-color); }
    .g .d b { display:block; color: var(--primary-text-color); font-size:1.1em; }
    .g .o { display:flex; align-items:center; gap: 10px; min-width:0; }
    .g .o img { height: 30px; width: 30px; object-fit: contain; }
    .g .o .n { font-weight:600; line-height:1.2; }
    .g .o .v { font-size:.78em; color: var(--secondary-text-color); font-weight:400; }
    .g .r { text-align:right; font-variant-numeric: tabular-nums; }
    .g .r .s { font-weight:700; margin-left: 6px; }
    .g .r .x { display:block; font-size:.72em; color: var(--secondary-text-color); }
    .g.next { background: color-mix(in srgb, var(--primary-color) 10%, transparent); margin: 0 -8px; padding-left: 8px; padding-right: 8px; border-radius: 8px; }
    .live { color: var(--error-color, #db4437); font-weight:700; }
  `;

  render(st, hass) {
    const c = this._config;
    const all = st.attributes.games || [];
    const tab = c.mode === "tabs" ? (this._tab || "upcoming") : c.mode;
    let games = tab === "all" ? all : all.filter((g) => (tab === "past" ? g.final : !g.final));
    if (tab === "past") games = [...games].reverse();
    games = games.slice(0, c.limit || 8);
    const nextId = all.find((g) => !g.final && g.status !== "cancelled")?.game_id;
    const tabs = c.mode === "tabs"
      ? `<div class="tabs"><button class="tab ${tab === "upcoming" ? "on" : ""}" data-tab="upcoming">${esc(t(hass, "upcoming"))}</button><button class="tab ${tab === "past" ? "on" : ""}" data-tab="past">${esc(t(hass, "past"))}</button></div>` : "";
    if (!games.length) return `${tabs}<div class="empty">${esc(t(hass, "no_game"))}</div>`;
    const rows = games.map((g) => {
      const day = fmtDate(hass, g.date, { weekday: "short" });
      const dm = fmtDate(hass, g.date, { month: "short", day: "numeric" });
      const time = fmtDate(hass, g.date, { hour: "numeric", minute: "2-digit" });
      const score = `<span class="s">${esc(g.team_score)}–${esc(g.opponent_score)}</span>`;
      const ext = g.shootout ? t(hass, "so") : g.overtime ? t(hass, "ot") : "";
      let right;
      if (g.status === "cancelled") right = esc(t(hass, "cancelled"));
      else if (g.live) right = `<span class="live">${esc(t(hass, "in"))}</span>${score}`;
      else if (g.final) right = `${chip(hass, g.result)}${score}${ext ? `<span class="x">${esc(ext)}</span>` : ""}`;
      else right = esc(time);
      const where = [g.home ? t(hass, "home") : t(hass, "away"), g.venue].filter(Boolean).join(" · ");
      return `<div class="g ${g.game_id === nextId ? "next" : ""}">
        <div class="d">${esc(day)}<b>${esc(dm)}</b></div>
        <div class="o"><img src="${esc(g.opponent_logo)}" alt=""><div style="min-width:0"><div class="n">${esc(g.opponent_name)}</div><div class="v">${esc(where)}</div></div></div>
        <div class="r">${right}</div></div>`;
    }).join("");
    return `${tabs}<div class="wrap">${rows}</div>`;
  }
  defaultTitle(st, hass) {
    const name = st.attributes.team_name;
    return name ? `${t(hass, "schedule")} - ${name}` : "";
  }
  static sizeHint = 6;
}
define("lnah-schedule-card", LnahScheduleCard, { name: "LNAH schedule", description: "Upcoming games and results of an LNAH team" });
