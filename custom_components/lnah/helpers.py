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
    """Return {"games": [...], "teams": {id: {...}}, "season": {...}}."""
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
    first = next(iter(infos.values()))
    season = {
        "season": str(first.get("gameSeasonId") or ""),
        "subSeason": str(first.get("gameSubSeasonId") or ""),
        "category": str(first.get("gameCategoryId") or ""),
    }
    return {"games": games, "teams": teams, "season": season}


# ----------------------------------------------------------------------- tables


def _lines(text: str) -> str:
    """Squeeze the spaces of each line and drop the empty lines."""
    parts = (re.sub(r"\s+", " ", p).strip() for p in text.split("\n"))
    return "\n".join(p for p in parts if p)


class _Tables(HTMLParser):
    """Collect every table with the class ``statistic_displayer``.

    A cell keeps its text (``<br>`` becomes a line break), the first link, the
    first image that is not a player photo, and the URL of the player photo. Blocks with the class
    ``other_teams`` (the split of a player's statistics between teams) are
    ignored: the cell then holds the figures of the team of the page.
    """

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tables: list[dict[str, Any]] = []
        self._table: dict[str, Any] | None = None
        self._caption: list[str] | None = None
        self._row: list[dict[str, Any]] | None = None
        self._cell: dict[str, Any] | None = None
        self._cell_tag = ""
        self._skip = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: v or "" for k, v in attrs}
        if tag == "table":
            if self._table is None and "statistic_displayer" in a.get("class", ""):
                self._table = {"caption": "", "headers": [], "rows": []}
            return
        if self._table is None:
            return
        if tag == "div":
            if self._skip:
                self._skip += 1
            elif "other_teams" in a.get("class", ""):
                self._skip = 1
            return
        if self._skip:
            return
        if self._caption is not None and tag != "caption":
            # The standings page never closes its <caption>.
            self._table["caption"] = _lines("".join(self._caption))
            self._caption = None
        if tag == "caption":
            self._caption = []
        elif tag == "tr":
            self._flush_row()  # some pages never close their <tr>
            self._row = []
        elif tag in ("td", "th"):
            self._cell = {"text": "", "href": None, "img": None, "photo": None}
            self._cell_tag = tag
        elif self._cell is not None:
            if tag == "br":
                self._cell["text"] += "\n"
            elif tag == "a" and not self._cell["href"]:
                self._cell["href"] = a.get("href")
            elif tag == "img":
                css = a.get("class", "")
                if (
                    "image_player" in css
                    or "player_image" in css
                    or a.get("alt") == "suspensionImg"
                ):
                    if not self._cell["photo"]:
                        self._cell["photo"] = photo_url(
                            a.get("data-image-src") or a.get("src")
                        )
                elif not self._cell["img"]:
                    self._cell["img"] = a.get("src")

    def handle_endtag(self, tag: str) -> None:
        if self._table is None:
            return
        if tag == "div":
            if self._skip:
                self._skip -= 1
            return
        if self._skip:
            return
        if tag == "table":
            self._flush_row()
            self.tables.append(self._table)
            self._table = None
        elif tag == "caption" and self._caption is not None:
            self._table["caption"] = _lines("".join(self._caption))
            self._caption = None
        elif tag in ("td", "th") and self._cell is not None:
            cell, self._cell = self._cell, None
            cell["text"] = _lines(cell["text"])
            if self._cell_tag == "th":
                self._table["headers"].append(cell["text"])
            elif self._row is not None:
                self._row.append(cell)
        elif tag == "tr":
            self._flush_row()

    def _flush_row(self) -> None:
        if self._row and self._table is not None:
            self._table["rows"].append(self._row)
        self._row = None

    def handle_data(self, data: str) -> None:
        if self._skip:
            return
        if self._caption is not None:
            self._caption.append(data)
        elif self._cell is not None:
            self._cell["text"] += data


def read_tables(html: str) -> list[dict[str, Any]]:
    parser = _Tables()
    parser.feed(html)
    parser.close()
    return parser.tables


def photo_url(url: str | None) -> str | None:
    """A player photo, or None for the generic picture used when there is none."""
    if not url or "default_face" in url:
        return None
    return url


def _find_table(
    tables: list[dict[str, Any]], need: tuple[str, ...], caption: str | None = None
) -> dict[str, Any]:
    """The first table that has all the given column titles (and caption)."""
    for table in tables:
        if caption is not None and table["caption"] != caption:
            continue
        if all(h in table["headers"] for h in need):
            return table
    raise ParseError(f"no table with the columns {', '.join(need)}")


def _align(headers: list[str], cells: list[dict[str, Any]]) -> dict[str, dict]:
    if len(cells) == len(headers) - 1 and "No." in headers:
        # The site comments out the jersey number cell but keeps its title.
        headers = [h for h in headers if h != "No."]
    if len(cells) != len(headers):
        raise ParseError("a table row and its header have different widths")
    return dict(zip(headers, cells))


def _data_rows(table: dict[str, Any]) -> list[dict[str, dict]]:
    """Rows of a table as {title: cell}. Placeholder rows ("Aucun...") are dropped."""
    return [
        _align(table["headers"], cells) for cells in table["rows"] if len(cells) > 1
    ]


def _float(value: Any) -> float | None:
    try:
        return float(str(value).replace("%", "").replace("+", "").strip())
    except ValueError:
        return None


def _num(row: dict[str, dict], title: str, kind: type = int) -> Any:
    """A figure of a row, None when the column is missing or empty."""
    cell = row.get(title)
    if cell is None:
        return None
    first = cell["text"].split("\n")[0]
    return _int(first.replace("+", "")) if kind is int else _float(first)


def _query(href: str | None, key: str) -> str | None:
    values = parse_qs(urlparse(href or "").query).get(key)
    return values[0] if values else None


def _person(text: str) -> tuple[str, bool]:
    """("First Last", is_rookie) from "Last, First (R)"."""
    text = re.sub(r"\s+", " ", text or "").strip()
    rookie = text.endswith("(R)")
    if rookie:
        text = text[:-3].strip()
    if "," in text:
        last, first = (p.strip() for p in text.split(",", 1))
        text = f"{first} {last}".strip()
    return text, rookie


# -------------------------------------------------------------------- standings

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
    tables = read_tables(html)
    if not tables or not tables[0]["headers"] or not tables[0]["rows"]:
        raise ParseError("standings table not found")
    table = tables[0]
    if "Équipe" not in table["headers"]:
        raise ParseError("standings table has no team column")
    out: list[dict[str, Any]] = []
    for cells in table["rows"]:
        if len(cells) != len(table["headers"]):
            raise ParseError("standings row and header have different widths")
        by_header = dict(zip(table["headers"], cells))
        team = by_header["Équipe"]
        row: dict[str, Any] = {
            "rank": _int(cells[0]["text"]),
            "team_id": _query(team["href"], "team"),
            "abbr": team["text"],
            "logo": team["img"],
        }
        for title, key in _COLUMNS.items():
            raw = by_header.get(title, {}).get("text", "")
            if key in ("last10", "streak"):
                row[key] = raw or None
            elif key == "percentage":
                row[key] = _float(raw)
            else:
                row[key] = _int(raw.replace("+", ""))
        if row["rank"] is None or not row["team_id"]:
            raise ParseError("standings row without rank or team")
        out.append(row)
    return out


# ---------------------------------------------------------------------- leaders


def parse_players(html: str) -> list[dict[str, Any]]:
    """The skaters of the league, from stats/classement_joueur.html."""
    table = _find_table(read_tables(html), ("Nom", "Équipe", "Pos", "PJ", "PTS"))
    out = []
    for row in _data_rows(table):
        name, rookie = _person(row["Nom"]["text"])
        out.append(
            {
                "rank": _num(row, "#"),
                "name": name,
                "photo": row["Nom"]["photo"],
                "rookie": rookie,
                "team_id": _query(row["Équipe"]["href"], "team"),
                "abbr": row["Équipe"]["text"],
                "pos": row["Pos"]["text"],
                "gp": _num(row, "PJ"),
                "g": _num(row, "B"),
                "a": _num(row, "A"),
                "pts": _num(row, "PTS"),
                "avg": _num(row, "Moy", float),
                "pm": _num(row, "+ / -"),
                "ppg": _num(row, "BAN"),
                "shg": _num(row, "BDN"),
                "gwg": _num(row, "BG"),
                "shots": _num(row, "Tirs"),
                "pim": _num(row, "MPUN"),
            }
        )
    return out


def parse_goalies(html: str) -> list[dict[str, Any]]:
    """The goalies of the league, from stats/classement_gardien.html."""
    table = _find_table(read_tables(html), ("Nom", "Équipe", "PJ", "% ARR", "MIN"))
    out = []
    for row in _data_rows(table):
        name, _ = _person(row["Nom"]["text"])
        out.append(
            {
                "rank": _num(row, "#"),
                "name": name,
                "photo": row["Nom"]["photo"],
                "team_id": _query(row["Équipe"]["href"], "team"),
                "abbr": row["Équipe"]["text"],
                "gp": _num(row, "PJ"),
                "sv_pct": _num(row, "% ARR", float),
                "minutes": _num(row, "MIN"),
                "shots_against": _num(row, "LC"),
                "goals_against": _num(row, "BC"),
                "wins": _num(row, "V"),
                "losses": _num(row, "D"),
                "ot_losses": _num(row, "DP"),
                "so_losses": _num(row, "DT"),
                "shutouts": _num(row, "Bl"),
                "gaa": _num(row, "Moy", float),
                "pim": _num(row, "MPUN"),
            }
        )
    return out


# ------------------------------------------------------------------------ stars


def _clean(text: str | None) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def parse_stars(html: str) -> list[dict[str, Any]]:
    """The three stars of each week, newest week first, from stats/index.html."""
    if "statistic_stars_sd" not in html:
        raise ParseError("stars component not found")
    marks = list(re.finditer(r'<div class="[^"]*stars_container_(\d+)[^"]*"', html))
    weeks = []
    for i, mark in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else mark.end() + 16000
        block = html[mark.end() : end]
        title = re.search(r'class="[^"]*stars_title">([^<]*)<', block)
        label = _clean(title.group(1)) if title else ""
        number = re.search(r"(\d+)\s*$", label)
        stars: list[dict[str, Any]] = []
        for card in block.split('class="stars_card"')[1:]:
            first = re.search(r'class="first_name">([^<]*)<', card)
            last = re.search(r'class="last_name">([^<]*)<', card)
            if not (first and last):
                continue
            num = re.search(r'class="player_number">\s*#?(\d+)', card)
            pos = re.search(r'class="player_pos">([^<]*)<', card)
            team = re.search(r"team=(\d+)", card)
            photo = re.search(r'<img[^>]*class="[^"]*player_image[^"]*"[^>]*>', card)
            photo_src = (
                re.search(r'data-image-src="([^"]*)"', photo.group(0))
                or re.search(r'(?<![-\w])src="([^"]*)"', photo.group(0))
                if photo
                else None
            )
            abbr = re.search(r'class="team_name"[^>]*>\s*([^<]*?)\s*<', card)
            title_ = re.search(r'class="card_title">\s*([^<]*?)\s*<', card)
            stars.append(
                {
                    "rank": len(stars) + 1,
                    "title": _clean(title_.group(1)) if title_ else None,
                    "number": _int(num.group(1)) if num else None,
                    "name": f"{_clean(first.group(1))} {_clean(last.group(1))}",
                    "photo": photo_url(photo_src.group(1)) if photo_src else None,
                    "pos": _clean(pos.group(1)) if pos else None,
                    "team_id": team.group(1) if team else None,
                    "abbr": _clean(abbr.group(1)) if abbr else None,
                }
            )
        weeks.append(
            {
                "id": _int(mark.group(1)),
                "week": _int(number.group(1)) if number else None,
                "label": label,
                "stars": stars,
            }
        )
    weeks.sort(key=lambda w: w["id"] or 0, reverse=True)
    return weeks


# ---------------------------------------------------------- suspensions, trades


def parse_suspensions(html: str) -> list[dict[str, Any]]:
    """Current suspensions, from stats/suspension.html."""
    table = _find_table(read_tables(html), ("Nom", "Équipe", "Nbr match", "Purgé"))
    out = []
    for row in _data_rows(table):
        name, _ = _person(row["Nom"]["text"])
        out.append(
            {
                "name": name,
                "photo": row["Nom"]["photo"],
                "team_name": row["Équipe"]["text"],
                "origin": row.get("Match origine", {}).get("text") or None,
                "games": _num(row, "Nbr match"),
                "served": _num(row, "Purgé"),
                "served_games": row.get("Matchs purgés", {}).get("text") or None,
            }
        )
    return out


_MONTHS = {
    "janvier": 1, "février": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6,
    "juillet": 7, "août": 8, "septembre": 9, "octobre": 10, "novembre": 11,
    "décembre": 12,
}  # fmt: skip


def _fr_date(text: str) -> str | None:
    match = re.match(r"^(\d{1,2})\s+(\S+)\s+(\d{4})$", _clean(text))
    month = _MONTHS.get(match.group(2).lower()) if match else None
    if not (match and month):
        return None
    try:
        return (
            datetime(int(match.group(3)), month, int(match.group(1))).date().isoformat()
        )
    except ValueError:
        return None


def logo_key(url: str | None) -> str | None:
    """The file name of a logo: the folders of the cache differ between pages."""
    return url.rsplit("/", 1)[-1] if url else None


def parse_transactions(html: str) -> list[dict[str, Any]]:
    """Trades, newest first, from stats/transactions.html.

    Each side is a team (known by its logo) and what that team gives.
    """
    tables = read_tables(html)
    table = next((t for t in tables if t["headers"][:2] == ["#", "Date"]), None)
    if table is None:
        raise ParseError("transactions table not found")
    out = []
    for cells in table["rows"]:
        if len(cells) == 1:
            continue
        if len(cells) != 7:
            raise ParseError("a transaction row does not have 7 cells")
        out.append(
            {
                "number": _int(cells[0]["text"]),
                "date": _fr_date(cells[1]["text"]),
                "date_text": cells[1]["text"],
                "a": {
                    "logo": logo_key(cells[2]["img"]),
                    "items": cells[3]["text"].split("\n"),
                },
                "b": {
                    "logo": logo_key(cells[5]["img"]),
                    "items": cells[6]["text"].split("\n"),
                },
            }
        )
    return out


def parse_protected(html: str) -> list[dict[str, Any]]:
    """Protected players (name, team, position), from stats/joueurs_proteges.html."""
    table = _find_table(read_tables(html), ("Nom", "Équipe", "Position"))
    out = []
    for row in _data_rows(table):
        name, _ = _person(row["Nom"]["text"])
        out.append(
            {
                "name": name,
                "photo": row["Nom"]["photo"],
                "team_id": _query(row["Équipe"]["href"], "team"),
                "team_name": row["Équipe"]["text"],
                "pos": row["Position"]["text"],
            }
        )
    return out


# ------------------------------------------------------------------ team profile


def parse_team_profile(html: str) -> dict[str, Any]:
    """Statistics, players, goalies and staff, from stats/dossier_equipe.html."""
    tables = read_tables(html)
    stats = _find_table(tables, ("PJ", "AN%", "DN%"))
    if "Nom" in stats["headers"]:
        raise ParseError("team statistics table not found")
    skaters = _find_table(tables, ("Nom", "POS", "PTS"), caption="Joueurs")
    goalies = _find_table(tables, ("Nom", "% ARR"), caption="Gardiens de but")
    staff_rows = []
    staff = next((t for t in tables if t["caption"] == "Personnel"), None)
    if staff is not None:
        staff_rows = [
            {"name": _person(r["Nom"]["text"])[0], "role": r["POS"]["text"]}
            for r in _data_rows(staff)
        ]
    totals = _data_rows(stats)
    team_stats = {}
    if totals:
        t = totals[0]
        team_stats = {
            "gp": _num(t, "PJ"),
            "wins": _num(t, "V"),
            "losses": _num(t, "D"),
            "ot_losses": _num(t, "DP"),
            "so_losses": _num(t, "DT"),
            "points": _num(t, "PTS"),
            "goals_for": _num(t, "BP"),
            "goals_against": _num(t, "BC"),
            "shots_per_game": _num(t, "T/PJ", float),
            "shooting_pct": _num(t, "T%", float),
            "shots_against_per_game": _num(t, "TC/PJ", float),
            "pp_pct": _num(t, "AN%", float),
            "pk_pct": _num(t, "DN%", float),
            "pim": _num(t, "MPUN"),
        }
    return {
        "team_stats": team_stats,
        "players": [
            {
                "number": _num(r, "##"),
                "name": _person(r["Nom"]["text"])[0],
                "photo": r["Nom"]["photo"],
                "pos": r["POS"]["text"],
                "gp": _num(r, "PJ"),
                "g": _num(r, "B"),
                "a": _num(r, "A"),
                "pts": _num(r, "PTS"),
                "pm": _num(r, "+ / -"),
                "pim": _num(r, "MPUN"),
            }
            for r in _data_rows(skaters)
        ],
        "goalies": [
            {
                "number": _num(r, "##"),
                "name": _person(r["Nom"]["text"])[0],
                "photo": r["Nom"]["photo"],
                "gp": _num(r, "PJ"),
                "minutes": _num(r, "MIN"),
                "goals_against": _num(r, "BC"),
                "wins": _num(r, "V"),
                "losses": _num(r, "D"),
                "ot_losses": _num(r, "DP"),
                "so_losses": _num(r, "DT"),
                "shutouts": _num(r, "Bl"),
                "sv_pct": _num(r, "% ARR", float),
                "gaa": _num(r, "Moy", float),
            }
            for r in _data_rows(goalies)
        ],
        "staff": staff_rows,
    }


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


def teams_view(teams: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """The teams in the compact form the cards read: name, abbreviation, logo."""
    return {
        str(tid): {"name": t.get("name"), "abbr": t.get("abbr"), "logo": t.get("logo")}
        for tid, t in teams.items()
    }


def with_team_ids(
    rows: list[dict[str, Any]], teams: dict[str, dict[str, Any]], key: str = "team_name"
) -> list[dict[str, Any]]:
    """Add team_id to rows that only give the full name of the team."""
    by_name = {_clean(t.get("name")).casefold(): str(tid) for tid, t in teams.items()}
    return [{**r, "team_id": by_name.get(_clean(r.get(key)).casefold())} for r in rows]


def trades_view(
    rows: list[dict[str, Any]], teams: dict[str, dict[str, Any]]
) -> list[dict[str, Any]]:
    """Give each side of a trade its team id, found from the logo."""
    by_logo = {
        logo_key(t.get("logo")): str(tid) for tid, t in teams.items() if t.get("logo")
    }

    def side(raw: dict[str, Any]) -> dict[str, Any]:
        return {"team_id": by_logo.get(raw["logo"]), "items": raw["items"]}

    return [
        {
            "number": r["number"],
            "date": r["date"],
            "date_text": r["date_text"],
            "a": side(r["a"]),
            "b": side(r["b"]),
        }
        for r in rows
    ]


GAME_LENGTH = timedelta(hours=3)


def calendar_events(
    view: list[dict[str, Any]], team_name: str, team_id: str = ""
) -> list[dict[str, Any]]:
    """Calendar events of a team schedule (see team_view). A game lasts 3 hours.

    The site gives no end time. Cancelled games are left out.
    """
    events = []
    for g in view:
        if g.get("status") == "cancelled":
            continue
        start = datetime.fromisoformat(g["date"])
        sep = "vs" if g["home"] else "@"
        summary = f"{team_name} {sep} {g['opponent_name']}"
        if g["final"] and g.get("result"):
            summary += f" ({g['result']} {g['team_score']}-{g['opponent_score']})"
        links = [u for u in (g.get("broadcast"), g.get("tickets")) if u]
        events.append(
            {
                "uid": f"{g['game_id']}-{team_id}" if team_id else g["game_id"],
                "start": start,
                "end": start + GAME_LENGTH,
                "summary": summary,
                "location": g.get("venue"),
                "description": "\n".join(links) or None,
            }
        )
    return events


def new_feed_secret(length: int = 32) -> str:
    """The secret in the address of the calendar feed, safe to put in a URL.

    A calendar app cannot present a Home Assistant token, so the secret travels
    in the address, which must be treated as a password.
    """
    from secrets import token_urlsafe

    return token_urlsafe(length)
