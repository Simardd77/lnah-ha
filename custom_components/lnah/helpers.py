"""Pure helpers (no Home Assistant imports) that read the lnah.com pages.

The league has no API. Two server-rendered pages are read:

* ``stats/horaire.html`` embeds the whole season (schedule, scores, venues) as
  a JSON object in a script tag.
* ``stats/classement.html`` holds the standings as an HTML table.

Both are public pages that ``robots.txt`` does not exclude. Any change of
layout raises ``ParseError`` instead of returning wrong data.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from typing import Any
from urllib.parse import parse_qs, urlparse


class ParseError(Exception):
    """The page does not have the expected structure."""


def _int(value: Any, default: int | None = None) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


# --------------------------------------------------------------------- schedule


def extract_schedule_json(html: str) -> dict[str, Any]:
    """Return the JSON object the schedule page passes to its script."""
    start = html.find('{"eventsInfo"')
    if start < 0:
        raise ParseError("schedule data not found in the page")
    try:
        data, _ = json.JSONDecoder().raw_decode(html[start:])
    except ValueError as err:
        raise ParseError(f"schedule data is not valid JSON: {err}") from err
    for key in ("eventsInfo", "gamesInfo", "teamsInfo"):
        if not isinstance(data.get(key), dict):
            raise ParseError(f"schedule data has no {key}")
    return data


def _city(link: str | None) -> str | None:
    """The map link carries the address: street, postal code, city, phone."""
    if not link:
        return None
    query = parse_qs(urlparse(link).query).get("q", [""])[0]
    parts = [p.strip() for p in query.split("<br/>") if p.strip()]
    return parts[2] if len(parts) >= 3 else None


def parse_schedule(html: str) -> dict[str, Any]:
    """Return {"games": [...], "teams": {id: {...}}} from the schedule page."""
    data = extract_schedule_json(html)
    infos: dict[str, Any] = data["gamesInfo"]
    locations: dict[str, Any] = data.get("locationsInfo") or {}
    teams: dict[str, dict[str, Any]] = {
        str(tid): {"id": str(tid), "name": (t.get("name") or "").strip(), "abbr": None}
        for tid, t in data["teamsInfo"].items()
    }
    games: list[dict[str, Any]] = []
    for stamp, events in data["eventsInfo"].items():
        start_ts = _int(stamp)
        for event in events or []:
            info = infos.get(str(event.get("gameId")))
            if not info or start_ts is None:
                continue
            home, away = str(info["gameLocalId"]), str(info["gameVisitorId"])
            for tid, abbr in (
                (home, info.get("AbbreviationLoc")),
                (away, info.get("AbbreviationVis")),
            ):
                team = teams.setdefault(tid, {"id": tid, "name": "", "abbr": None})
                team["abbr"] = team["abbr"] or abbr
            team_names = {
                home: info.get("localTeamName"),
                away: info.get("awayTeamName"),
            }
            for tid, name in team_names.items():
                if not teams[tid]["name"] and name:
                    teams[tid]["name"] = name.strip()
            final = (
                str(info.get("gameIsPlayed")) == "1"
                or str(info.get("gameStatus")) == "3"
            )
            live = str(info.get("gameIsLive")) == "1" and not final
            cancelled = bool(info.get("gameCancelledDueTo"))
            end_type = info.get("gameEndType")
            location = locations.get(str(event.get("locationId"))) or {}
            games.append(
                {
                    "game_id": str(info["gameId"]),
                    "start": datetime.fromtimestamp(start_ts, timezone.utc),
                    "home_id": home,
                    "away_id": away,
                    "home_score": (
                        _int(info.get("gameLocalScore")) if final or live else None
                    ),
                    "away_score": (
                        _int(info.get("gameVisitorScore")) if final or live else None
                    ),
                    "final": final,
                    "live": live,
                    "cancelled": cancelled,
                    "overtime": end_type == "OVERTIME",
                    "shootout": end_type == "SHOOTOUT",
                    "venue": (location.get("locationName") or "").strip() or None,
                    "city": _city(location.get("locationLink")),
                    "broadcast": event.get("broadcastLink"),
                    "tickets": event.get("ticketsLink"),
                }
            )
    if not games:
        raise ParseError("schedule page lists no game")
    games.sort(key=lambda g: (g["start"], g["game_id"]))
    return {"games": games, "teams": teams}


# -------------------------------------------------------------------- standings


class _Table(HTMLParser):
    """Collect the first table with the class ``statistic_displayer``."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.headers: list[str] = []
        self.rows: list[list[dict[str, Any]]] = []
        self._depth = 0  # 0 = outside the table, 1 = inside
        self._done = False
        self._in_head = False
        self._cell: dict[str, Any] | None = None
        self._row: list[dict[str, Any]] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: v or "" for k, v in attrs}
        if tag == "table" and not self._done and not self._depth:
            if "statistic_displayer" in a.get("class", ""):
                self._depth = 1
            return
        if not self._depth:
            return
        if tag == "thead":
            self._in_head = True
        elif tag == "tr" and not self._in_head:
            self._row = []
        elif tag in ("td", "th"):
            self._cell = {"text": "", "href": None, "img": None}
        elif tag == "a" and self._cell is not None and not self._cell["href"]:
            self._cell["href"] = a.get("href")
        elif tag == "img" and self._cell is not None and not self._cell["img"]:
            self._cell["img"] = a.get("src")

    def handle_endtag(self, tag: str) -> None:
        if not self._depth:
            return
        if tag == "table":
            self._depth, self._done = 0, True
        elif tag == "thead":
            self._in_head = False
        elif tag in ("td", "th") and self._cell is not None:
            cell, self._cell = self._cell, None
            cell["text"] = re.sub(r"\s+", " ", cell["text"]).strip()
            if self._in_head:
                self.headers.append(cell["text"])
            elif self._row is not None:
                self._row.append(cell)
        elif tag == "tr" and self._row is not None:
            if self._row:
                self.rows.append(self._row)
            self._row = None

    def handle_data(self, data: str) -> None:
        if self._cell is not None:
            self._cell["text"] += data


# Column titles of the table, in French, and the key each one fills.
_COLUMNS = {
    "PJ": "games_played",
    "V": "wins",
    "D": "losses",
    "PTS": "points",
    "DP": "ot_losses",
    "DT": "so_losses",
    "BP": "goals_for",
    "BC": "goals_against",
    "Diff": "goal_diff",
    "%": "percentage",
    "10D": "last10",
    "SÉQ": "streak",
}


def parse_standings(html: str) -> list[dict[str, Any]]:
    """Return one dict per team, in the order of the page."""
    parser = _Table()
    parser.feed(html)
    if not parser.headers or not parser.rows:
        raise ParseError("standings table not found")
    if "Équipe" not in parser.headers:
        raise ParseError("standings table has no team column")
    out: list[dict[str, Any]] = []
    for cells in parser.rows:
        if len(cells) != len(parser.headers):
            raise ParseError("standings row and header have different widths")
        by_header = dict(zip(parser.headers, cells))
        team = by_header["Équipe"]
        team_id = (parse_qs(urlparse(team["href"] or "").query).get("team") or [None])[
            0
        ]
        row: dict[str, Any] = {
            "rank": _int(cells[0]["text"]),
            "team_id": team_id,
            "abbr": team["text"],
            "logo": team["img"],
        }
        for title, key in _COLUMNS.items():
            raw = by_header.get(title, {}).get("text", "")
            if key in ("last10", "streak"):
                row[key] = raw or None
            elif key == "percentage":
                try:
                    row[key] = float(raw)
                except ValueError:
                    row[key] = None
            else:
                row[key] = _int(raw.replace("+", ""))
        if row["rank"] is None or not row["team_id"]:
            raise ParseError("standings row without rank or team")
        out.append(row)
    return out


def merge_standings(
    rows: list[dict[str, Any]], teams: dict[str, dict[str, Any]]
) -> list[dict[str, Any]]:
    """Add the full team name from the schedule, and the logo to each team."""
    for row in rows:
        team = teams.get(str(row["team_id"]))
        row["name"] = (team or {}).get("name") or row["abbr"]
        if team is not None:
            team["logo"] = row.get("logo")
    return rows


# ------------------------------------------------------------------------ views


def in_game_window(
    games: list[dict[str, Any]], now: datetime, before: timedelta, after: timedelta
) -> bool:
    return any(g["start"] - before <= now <= g["start"] + after for g in games)


def _team(teams: dict[str, dict[str, Any]], tid: str) -> dict[str, Any]:
    return teams.get(str(tid)) or {"id": str(tid), "name": "", "abbr": None}


def status_of(game: dict[str, Any]) -> str:
    if game["cancelled"]:
        return "cancelled"
    if game["live"]:
        return "live"
    return "final" if game["final"] else "scheduled"


def venue_text(game: dict[str, Any]) -> str | None:
    city = game.get("city")
    city = city.title() if city and city.isupper() else city  # site writes CAPS
    parts = [p for p in (game.get("venue"), city) if p]
    return ", ".join(parts) or None


def league_view(
    games: list[dict[str, Any]], teams: dict[str, dict[str, Any]]
) -> list[dict[str, Any]]:
    def side(tid: str, score: int | None) -> dict[str, Any]:
        t = _team(teams, tid)
        return {
            "id": t["id"],
            "abbr": t.get("abbr"),
            "name": t.get("name"),
            "logo": t.get("logo"),
            "score": score,
        }

    return [
        {
            "game_id": g["game_id"],
            "date": g["start"].isoformat(),
            "home": side(g["home_id"], g["home_score"]),
            "away": side(g["away_id"], g["away_score"]),
            "final": g["final"],
            "live": g["live"],
            "status": status_of(g),
            "overtime": g["overtime"],
            "shootout": g["shootout"],
            "venue": venue_text(g),
        }
        for g in games
    ]


def result_for(game: dict[str, Any], team_id: str) -> str | None:
    """W, L, OTW, OTL, SOW or SOL for a finished game, from the team's side."""
    if not game["final"] or game["home_score"] is None or game["away_score"] is None:
        return None
    mine, theirs = (
        (game["home_score"], game["away_score"])
        if game["home_id"] == team_id
        else (game["away_score"], game["home_score"])
    )
    if mine == theirs:
        return None
    suffix = "W" if mine > theirs else "L"
    if game["shootout"]:
        return f"SO{suffix}"
    if game["overtime"]:
        return f"OT{suffix}"
    return suffix


def team_view(
    games: list[dict[str, Any]], teams: dict[str, dict[str, Any]], team_id: str
) -> list[dict[str, Any]]:
    """The schedule of one team, each game seen from that team."""
    out = []
    for g in games:
        if team_id not in (g["home_id"], g["away_id"]):
            continue
        home = g["home_id"] == team_id
        opp = _team(teams, g["away_id"] if home else g["home_id"])
        mine, theirs = (
            (g["home_score"], g["away_score"])
            if home
            else (g["away_score"], g["home_score"])
        )
        out.append(
            {
                "game_id": g["game_id"],
                "date": g["start"].isoformat(),
                "home": home,
                "opponent_id": opp["id"],
                "opponent_name": opp.get("name"),
                "opponent_abbr": opp.get("abbr"),
                "opponent_logo": opp.get("logo"),
                "team_score": mine,
                "opponent_score": theirs,
                "result": result_for(g, team_id),
                "final": g["final"],
                "live": g["live"],
                "status": status_of(g),
                "overtime": g["overtime"],
                "shootout": g["shootout"],
                "venue": venue_text(g),
                "broadcast": g["broadcast"],
                "tickets": g["tickets"],
            }
        )
    return out


def next_and_last(
    view: list[dict[str, Any]],
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    """(next game not final and not cancelled, last finished game)."""
    upcoming = next(
        (g for g in view if not g["final"] and g["status"] != "cancelled"), None
    )
    finished = [g for g in view if g["final"]]
    return upcoming, (finished[-1] if finished else None)


def standing_for(rows: list[dict[str, Any]], team_id: str) -> dict[str, Any] | None:
    return next((r for r in rows if str(r["team_id"]) == str(team_id)), None)


def played_count(games: list[dict[str, Any]]) -> int:
    return sum(1 for g in games if g["final"])
