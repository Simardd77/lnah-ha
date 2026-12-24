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

**English** · [Français](https://github.com/Simardd77/lnah-ha/blob/HEAD/README.fr.md)

Home Assistant integration that follows one team of the Ligue nord-américaine de hockey (LNAH): next game, results, standings, the team and league schedules, and three dashboard cards. It is an unofficial project with no tie to the league.

## Contents

- [Features](#features)
- [Requirements](#requirements)
- [Compatibility](#compatibility)
- [Installation](#installation)
- [Configuration](#configuration)
- [Entities](#entities)
- [Cards](#cards)
- [Troubleshooting](#troubleshooting)
- [Data source and limits](#data-source-and-limits)
- [Development](#development)
- [Support](#support)
- [License](#license)

## Features

- **Next game** (a timestamp, usable in automations) with the opponent, the arena, the broadcast link and the ticket link
- **Last result** (for example `W 4-3`, `OTL 2-3`) and the team's rank, points, record, goals and streak
- The **standings**, and the **schedule and results** of your team and of the whole league
- **Three dashboard cards**, loaded automatically, in English and French, that fit any width
- One entry per team: follow as many teams as you like

There is no live play-by-play: see [Data source and limits](#data-source-and-limits).

## Requirements

- Home Assistant **2026.3.0** or newer, the version from which Home Assistant reads the logo and icon that an integration ships
- To install it: the **Marketplace** of Home Assistant (2026.11 or newer) or [HACS](https://hacs.xyz) (earlier versions)

The integration has no Python dependency to install.

## Compatibility

It is an **integration**, not an add-on: it runs inside the Home Assistant process, on every installation method (Home Assistant OS, Container, Core, Supervised). Home Assistant needs to reach `www.lnah.com`, and your browser loads the team logos from `www.publicationsports.com`.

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

Entity IDs are built from your team name and from the language of your instance when you add the integration, for example `sensor.bataillon_st_hyacinthe_standings` on an English instance. Look yours up in **Settings → Devices & services → Entities**. The examples below use that one: replace it with yours.

## Entities

| Platform | Entities |
|---|---|
| Sensor | Next game (timestamp, with the opponent, arena, broadcast and ticket links in its attributes), next opponent, last game (e.g. `W 4-3`, `OTL 2-3`), league rank, points, games played, wins, losses, goals for, goals against, streak (with the whole standings row in its attributes), standings, schedule, league schedule |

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
entity: sensor.bataillon_st_hyacinthe_standings
columns: [gp, w, l, otl, sol, pts, gf, ga, diff, strk]
```

Options: `columns` (`gp`, `w`, `l`, `otl`, `sol`, `pts`, `gf`, `ga`, `diff`, `pct`, `last10`, `strk`), `highlight` (a team id, to highlight another team), `show_name` (`true`; `false` shows abbreviations), `card_title`.

### Team schedule card

`custom:lnah-schedule-card`: upcoming games and results of your team, with the opponent, the arena and the time or the score. The next game is highlighted.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/en/schedule.png" width="440" alt="Team schedule card">

```yaml
type: custom:lnah-schedule-card
entity: sensor.bataillon_st_hyacinthe_standings
limit: 8
```

Options: `mode` (`tabs`, `upcoming`, `past` or `all`), `limit` (8), `card_title`.

### League schedule card

`custom:lnah-league-schedule-card`: the games of every team, grouped by day. Your team's games are highlighted. Below 420 px only the logos are shown.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/en/league-schedule.png" width="440" alt="League schedule card">

```yaml
type: custom:lnah-league-schedule-card
entity: sensor.bataillon_st_hyacinthe_standings
limit: 12
```

Options: `mode` (`tabs`, `upcoming`, `past` or `all`), `limit` (12), `team` (a team abbreviation such as `QUÉBEC`, to only show its games), `highlight` (a team id), `show_names` (`false`: use abbreviations), `group_by_date` (`true`), `card_title`.

## Troubleshooting

| Symptom | What to do |
|---|---|
| A card is blank, or Home Assistant says "Custom element doesn't exist" | Reload the page with a forced refresh (Ctrl+Shift+R, or Cmd+Shift+R). The browser may still hold an older copy of the cards after an update or a restart |
| "LNAH entity not found" in a card | Set `entity` to any entity of your team |
| The sensors are unavailable and the log mentions "Unexpected page layout" | The league changed its website. Open an issue with the log: the reader refuses to guess instead of showing wrong data |
| The result of a game is late | The integration reads the site every 15 minutes from 1 hour before a game to 4 hours after it starts, and the league may take longer to enter the score |
| Logos are missing | They load from `www.publicationsports.com` in your browser: check that it is not blocked by an ad blocker or a DNS filter |
| Something looks wrong in the data | Turn on **Enable debug logging** on the integration page (**Settings → Devices & services → LNAH**), reproduce the problem, then download the log from the same place and attach it to your issue |

## Data source and limits

The LNAH has no public API. The integration reads two public pages of the league website, `stats/horaire.html` (the whole season: games, scores, arenas) and `stats/classement.html` (the standings). The site belongs to Publication Sports. Neither page is documented as a data source, and a change in their layout can break the integration.

- The site is read once a day. From 1 hour before to 4 hours after the start of any game, it is read every 15 minutes, and the standings page only when a game has finished since the last read. That is about 40 KB for the schedule and 30 KB for the standings.
- The pages that the site's `robots.txt` excludes (game sheets, box scores, player profiles) are never read. There are therefore **no goals, penalties, lineups or player statistics**.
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
