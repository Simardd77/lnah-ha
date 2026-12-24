# LNAH for Home Assistant

[Version française](README.fr.md)

Standings, schedule and results of the Ligue nord-américaine de hockey (LNAH), with dashboard cards. This is an unofficial project and has no tie to the league.

## How it gets its data

The league has no public API. The integration reads two public pages of lnah.com, `stats/horaire.html` (whole season: games, scores, arenas) and `stats/classement.html` (standings). It does not read the pages that the site's `robots.txt` excludes (game sheets, box scores, player profiles), so there are no goals, penalties, lineups or player statistics.

* The site is read once a day. From 1 hour before to 4 hours after a game it is read every 15 minutes, and the standings page only when a game has finished.
* A change in the layout of the site can break the integration. The reader raises an error instead of showing wrong data, and the sensors keep their last values.
* Live play-by-play is not supported. During a game the cards show whatever score the schedule page publishes. This has not been checked against a real live game yet.

## Install

Copy `custom_components/lnah` to your Home Assistant `custom_components` folder, restart, then add the **LNAH** integration and choose a team. Add it again to follow another team.

## Entities (per team)

Next game, next opponent, last game, league rank, points, games played, wins, losses, goals for, goals against, streak, and three sensors that carry the lists used by the cards (standings, team schedule, league schedule).

## Cards

The cards are loaded automatically. Set `entity` to any entity of your team.

```yaml
type: custom:lnah-standings-card
entity: sensor.bataillon_st_hyacinthe_standings
```

| Card | Type | Options |
|---|---|---|
| Standings | `custom:lnah-standings-card` | `columns`, `show_name`, `highlight` (team id) |
| Team schedule and results | `custom:lnah-schedule-card` | `mode` (`tabs`, `upcoming`, `past`, `all`), `limit` |
| League schedule and results | `custom:lnah-league-schedule-card` | `mode`, `limit`, `show_names`, `team` (abbreviation) |

All cards accept `card_title`. Texts follow the Home Assistant language (English and French).

## Development

`python -m pytest tests` (needs only pytest). The page readers are in `custom_components/lnah/helpers.py` and are tested on trimmed copies of the pages in `tests/fixtures`.

## License

MIT. Team names and logos belong to the league and its teams.
