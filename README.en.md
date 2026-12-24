# LNAH for Home Assistant

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/custom_components/lnah/brand/dark_icon@2x.png">
    <img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/custom_components/lnah/brand/icon@2x.png" alt="LNAH" width="128">
  </picture>
</p>

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg?style=for-the-badge)](https://github.com/hacs/integration)
[![Latest release](https://img.shields.io/github/v/release/Simardd77/lnah-ha.svg?style=for-the-badge&label=release)](https://github.com/Simardd77/lnah-ha/releases/latest)
[![MIT license](https://img.shields.io/badge/license-MIT-green.svg?style=for-the-badge)](https://github.com/Simardd77/lnah-ha/blob/HEAD/LICENSE)

**English** · [Français](https://github.com/Simardd77/lnah-ha/blob/HEAD/README.md)

Home Assistant integration that follows one team of the Ligue nord-américaine de hockey (LNAH): next game, results, standings, the team and league schedules, the league leaders, the weekly stars, the roster, suspensions and trades, and nine dashboard cards. It is an unofficial project with no tie to the league.

## Contents

- [Features](#features)
- [Requirements](#requirements)
- [Compatibility](#compatibility)
- [Installation](#installation)
- [Configuration](#configuration)
- [Entities](#entities)
- [Cards](#cards)
- [Add the calendar to iCloud or Google Calendar](#add-the-calendar-to-icloud-or-google-calendar)
- [Troubleshooting](#troubleshooting)
- [Data source and limits](#data-source-and-limits)
- [Development](#development)
- [Support](#support)
- [License](#license)

## Features

- **Next game** (a timestamp, usable in automations) with the opponent, the arena, the broadcast link and the ticket link
- **Last result** (for example `W 4-3`, `OTL 2-3`) and the team's rank, points, record, goals and streak
- The **standings**, and the **schedule and results** of your team and of the whole league
- A **calendar** with the games of your team, for the Home Assistant calendar card and for automations, and a **feed** to subscribe to from iCloud, Google Calendar or Outlook
- **Nine dashboard cards**, loaded automatically, in English and French, that fit any width
- **League leaders** (skaters and goalies), the **weekly stars**, the **roster** of your team with its statistics, **suspensions**, **trades** and **protected players**
- One entry per team: follow as many teams as you like

There is no live play-by-play: see [Data source and limits](#data-source-and-limits).

## Requirements

- Home Assistant **2026.3.0** or newer, the version from which Home Assistant reads the logo and icon that an integration ships
- To install it: the **Marketplace** of Home Assistant (2026.11 or newer) or [HACS](https://hacs.xyz) (earlier versions)

The integration has no Python dependency to install.

## Compatibility

It is an **integration**, not an add-on: it runs inside the Home Assistant process, on every installation method (Home Assistant OS, Container, Core, Supervised). Home Assistant needs to reach `www.lnah.com`, and your browser loads the team logos and the player photos from `www.publicationsports.com`.

## Installation

The button below opens the repository in the Marketplace on Home Assistant 2026.11 or newer, and in HACS on an earlier version.

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Simardd77&category=integration&repository=lnah-ha)

### With the Marketplace (Home Assistant 2026.11 or newer)

1. **Settings → Marketplace**
2. Search for "LNAH", or use the button above. If it is not in the catalog, choose **Add from link** (top right) and enter `Simardd77/lnah-ha`. This asks you to connect a GitHub account, read-only
3. Install. The setup wizard opens without a restart. An update does need a restart

Updates appear in **Settings → Updates**.

### With HACS (Home Assistant older than 2026.11)

Use the same button, install, then restart Home Assistant. A HACS installation moves to the Marketplace by itself when you upgrade to 2026.11.

### Manual installation

1. Copy `custom_components/lnah` into the `custom_components` folder of your Home Assistant configuration
2. Restart Home Assistant

## Configuration

The integration is set up entirely from the interface.

1. **Settings → Devices & services → Add integration**
2. Search for "LNAH"
3. Choose your team

To follow another team, add the integration again: each team is its own entry. There are no options.

Entity IDs are built from your team name and from the language of your instance when you add the integration, for example `sensor.eperviers_sorel_tracy_standings` on an English instance. Look yours up in **Settings → Devices & services → Entities**. The examples below use that one: replace it with yours.

## Entities

| Platform | Entities |
|---|---|
| Calendar | The games and results of your team (3 hours per game, with the arena, and the broadcast and ticket links in the description) |
| Sensor | Next game (timestamp, with the opponent, arena, broadcast and ticket links in its attributes), next opponent, last game (e.g. `W 4-3`, `OTL 2-3`), league rank, points, games played, wins, losses, goals for, goals against, streak (with the whole standings row in its attributes), standings, schedule, league schedule, league leaders (skaters and goalies), weekly stars, suspensions, trades, protected players, roster (players, goalies, staff and team statistics) |

Entity names are translated in English and French. The standings and the two schedules carry their list in their attributes and are excluded from the recorder, so they do not grow your database.

## Cards

The integration serves its cards and loads them in every dashboard, so there is no resource to add. Add a card with *Edit dashboard > Add card* and search for "LNAH", or paste the YAML below.

Every card takes an `entity`: any entity of your team. The card finds the sensor it needs on the same device. The cards follow the Home Assistant language (English or French) and fit their width without a horizontal scrollbar.

The screenshots use the real 2026-27 data of the league as it was on December 23, 2026.

### Standings card

`custom:lnah-standings-card`: the league standings, your team highlighted. Below 560 px the card shows the team abbreviations, below 480 px it drops goals for and against, and below 380 px it also drops the goal difference, the shootout losses and the streak.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/en/standings.png" width="440" alt="Standings card">

```yaml
type: custom:lnah-standings-card
entity: sensor.eperviers_sorel_tracy_standings
columns: [gp, w, l, otl, sol, pts, gf, ga, diff, strk]
```

Options: `columns` (`gp`, `w`, `l`, `otl`, `sol`, `pts`, `gf`, `ga`, `diff`, `pct`, `last10`, `strk`), `highlight` (a team id, to highlight another team), `show_name` (`true`; `false` shows abbreviations), `card_title`.

### Team schedule card

`custom:lnah-schedule-card`: upcoming games and results of your team, with the opponent, the arena and the time or the score. The next game is highlighted.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/en/schedule.png" width="440" alt="Team schedule card">

```yaml
type: custom:lnah-schedule-card
entity: sensor.eperviers_sorel_tracy_standings
limit: 8
```

Options: `mode` (`tabs`, `upcoming`, `past` or `all`), `limit` (8), `card_title`, `show_title`. The title is "Schedule - team name" by default: `card_title` replaces it and `show_title: false` hides it.

### League schedule card

`custom:lnah-league-schedule-card`: the games of every team, grouped by day. Your team's games are highlighted. Below 420 px only the logos are shown.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/en/league-schedule.png" width="440" alt="League schedule card">

```yaml
type: custom:lnah-league-schedule-card
entity: sensor.eperviers_sorel_tracy_standings
limit: 12
```

Options: `mode` (`tabs`, `upcoming`, `past` or `all`), `limit` (12), `team` (a team abbreviation such as `QUÉBEC`, to only show its games), `highlight` (a team id), `show_names` (`false`: use abbreviations), `group_by_date` (`true`), `card_title`.

### League leaders card

`custom:lnah-leaders-card`: the best skaters and goalies of the league, one tab per category. Your team's players are highlighted.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/en/leaders.png" width="440" alt="League leaders card">

```yaml
type: custom:lnah-leaders-card
entity: sensor.eperviers_sorel_tracy_standings
categories: [points, goals, assists, wins, save_percentage]
limit: 10
```

Options: `show_photo` (`true`), `categories (`points`, `goals`, `assists`, `plus_minus`, `penalty_minutes`, `power_play_goals`, `wins`, `save_percentage`, `goals_against_average`, `shutouts`), `limit` (10), `min_games` (5: goalies with fewer games are left out of the save percentage and goals against average rankings), `highlight` (a team id), `card_title`.

### Weekly stars card

`custom:lnah-stars-card`: the three stars of the week, with tabs for the last weeks.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/en/stars.png" width="440" alt="Weekly stars card">

```yaml
type: custom:lnah-stars-card
entity: sensor.eperviers_sorel_tracy_standings
weeks: 3
```

Options: `weeks` (3, the number of weeks shown as tabs), `show_photo` (`true`), `card_title`.

### Roster card

`custom:lnah-roster-card`: the players of your team (forwards, defense), its goalies and its staff, with the season statistics of each. Tap a column header to sort. Below 400 px the plus/minus and penalty minutes columns are hidden. The figures are those of your team only, for a player who changed teams.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/en/roster.png" width="440" alt="Roster card">

```yaml
type: custom:lnah-roster-card
entity: sensor.eperviers_sorel_tracy_standings
```

Options: `show_staff` (`true`), `show_photo` (`true`), `card_title`, `show_title`. The title is "Roster - team name" by default: `card_title` replaces it and `show_title: false` hides it.

### Suspensions card

`custom:lnah-suspensions-card`: the players currently suspended, with the number of games and the games already served.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/en/suspensions.png" width="440" alt="Suspensions card">

```yaml
type: custom:lnah-suspensions-card
entity: sensor.eperviers_sorel_tracy_standings
```

Options: `show_photo` (`true`), `card_title`.

### Trades card

`custom:lnah-transactions-card`: the latest trades, newest first, as the league lists them: each team with its players and draft picks. Trades that involve your team are highlighted.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/en/transactions.png" width="440" alt="Trades card">

```yaml
type: custom:lnah-transactions-card
entity: sensor.eperviers_sorel_tracy_standings
limit: 6
```

Options: `limit` (6), `highlight` (a team id), `card_title`.

### Protected players card

`custom:lnah-protected-card`: the protected players of each team (name and position), with one tab per team. The tab of your team opens first.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/en/protected.png" width="440" alt="Protected players card">

```yaml
type: custom:lnah-protected-card
entity: sensor.eperviers_sorel_tracy_standings
limit: 20
```

Options: `limit` (20, the rest is summarised as "and N more"), `team_id` (the team whose tab opens first), `show_photo` (`true`), `card_title`.

## Add the calendar to iCloud or Google Calendar

Home Assistant does not publish its calendars in a form that a calendar app can read. The integration therefore publishes its own **iCalendar feed**, which iCloud, Google Calendar and Outlook can subscribe to. There is nothing to turn on: a secret is created with each team, so the feed is available at once.

### Find the address

**Settings → Devices & services → LNAH → Configure**. The screen shows the full address:

```
https://<your Home Assistant>/api/lnah/ics/<id>/<secret>.ics
```

Copy it. It stays the same after an update, a restart or a change of settings.

### Subscribe from an iPhone or an iPad

1. Settings → **Apps** → Calendar → Accounts *(iOS 17 and earlier: Settings → Calendar → Accounts)*
2. Add Account → **Other**
3. **Add Subscribed Calendar**
4. Paste the address

To have the subscription on all your Apple devices instead of this phone only, add it from the Calendar app on macOS and choose the **iCloud** location.

### Subscribe from Google Calendar or Outlook

In Google Calendar: **Other calendars** → **+** → **From URL**. In Outlook: **Add calendar** → **Subscribe from web**. Google refreshes a subscribed calendar at its own pace, often only every several hours, so a new result can show up late.

### Three points to know

**The address must be reachable from the device.** With a local address, the calendar only synchronizes at home. To follow you everywhere, Home Assistant needs an external URL in Settings → System → Network: Nabu Casa Cloud, or an HTTPS reverse proxy.

**This address works as a password.** The access is not authenticated, and it cannot be: a calendar app cannot present a Home Assistant token. Anyone who has the address can read the calendar, read-only. It holds public games and results, so the stake is small, but treat it as a secret. If you shared it by mistake, tick **Renew the secret** on the same screen: the existing subscriptions stop working at once, and you subscribe again with the new address.

**The times are local.** They are written in the time zone of Home Assistant, with no zone and no "Z", so Apple Calendar shows them as they are, without a "GMT" line. A subscriber in another time zone sees the same time on their watch.

### What the feed contains

One event per game of the season, with the same titles as the Home Assistant calendar: `Team vs Opponent` at home and `Team @ Opponent` away, with the result once the game is final. The location is the arena, and the description holds the broadcast and ticket links. A game lasts 3 hours, and a cancelled game is left out. The events are marked as free, so the games do not make you look busy.

## Troubleshooting

| Symptom | What to do |
|---|---|
| A card is blank, or Home Assistant says "Custom element doesn't exist" | Reload the page with a forced refresh (Ctrl+Shift+R, or Cmd+Shift+R). The browser may still hold an older copy of the cards after an update or a restart |
| "LNAH entity not found" in a card | Set `entity` to any entity of your team |
| The sensors are unavailable and the log mentions "Unexpected page layout" | The league changed its website. Open an issue with the log: the reader refuses to guess instead of showing wrong data |
| The result of a game is late | The integration reads the site every 15 minutes from 1 hour before a game to 4 hours after it starts, and the league may take longer to enter the score |
| Logos or photos are missing | They load from `www.publicationsports.com` in your browser: check that it is not blocked by an ad blocker or a DNS filter |
| Something looks wrong in the data | Turn on **Enable debug logging** on the integration page (**Settings → Devices & services → LNAH**), reproduce the problem, then download the log from the same place and attach it to your issue |

## Data source and limits

The LNAH has no public API. The integration reads two public pages of the league website, `stats/horaire.html` (the whole season: games, scores, arenas) and `stats/classement.html` (the standings). The site belongs to Publication Sports. Neither page is documented as a data source, and a change in their layout can break the integration.

- The site is read once a day. From 1 hour before to 4 hours after the start of any game, it is read every 15 minutes, and the standings and statistics pages only when a game has finished since the last read. The trades and the protected players change rarely and are read once a day.
- Pages read: `horaire.html` (schedule), `classement.html` (standings), `classement_joueur.html` and `classement_gardien.html` (skaters and goalies), `index.html` (weekly stars), `dossier_equipe.html` (the roster of your team), `suspension.html`, `transactions.html` and `joueurs_proteges.html`. That is about 40 KB for the schedule, 29 KB for the standings, 113 KB for the skaters and less than 40 KB for each other page, compressed.
- The pages that the site's `robots.txt` excludes (game sheets, box scores, player profiles) are never read. There are therefore **no goals, penalties or lineups of a game**, and no page of a single player: the player statistics come from the public rankings only.
- The photos of the players are shown by the cards: your browser loads them from `www.publicationsports.com`, the integration only keeps their address. When the league has no photo for a player, the card shows the initials. The ages that some pages show are not kept.
- A statistics page that cannot be read keeps its previous content and does not stop the schedule and the standings from updating.
- There is no live play-by-play. During a game, the cards show the score that the schedule page publishes, if it publishes one. This has not been checked against a real live game yet.
- The reader raises an error on an unexpected page instead of guessing. The sensors then keep their last values.
- Dates and times are those of the schedule page, shown in the time zone of your browser.
- Arena names and cities are written by the league as is, in French.
- Team names and logos belong to the league and its teams.

## Development

Contributions are welcome: the project layout, the commit convention, how releases are made and what to keep in step are in [CONTRIBUTING.md](https://github.com/Simardd77/lnah-ha/blob/HEAD/CONTRIBUTING.md).

```
pip install -r requirements.txt
pytest tests/
```

## Support

Open an [issue](https://github.com/Simardd77/lnah-ha/issues) for:

- A wrong or missing value in the data
- A card that does not display correctly (include a screenshot and the width of your screen)
- A missing translation

Otherwise, check that the topic has not already been covered.

- [Discussions](https://github.com/Simardd77/lnah-ha/discussions)

## License

MIT, see [LICENSE](https://github.com/Simardd77/lnah-ha/blob/HEAD/LICENSE). The league and team logos and names belong to the LNAH and its teams.
