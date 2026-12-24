"""Tests of the page readers. They load helpers.py without Home Assistant."""

import importlib.util
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
spec = importlib.util.spec_from_file_location(
    "lnah_helpers", ROOT / "custom_components" / "lnah" / "helpers.py"
)
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)

FIX = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="module")
def schedule():
    return h.parse_schedule((FIX / "horaire.html").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def standings(schedule):
    rows = h.parse_standings((FIX / "classement.html").read_text(encoding="utf-8"))
    return h.merge_standings(rows, schedule["teams"])


def test_schedule_games_are_sorted_and_aware(schedule):
    games = schedule["games"]
    assert len(games) == 9
    assert [g["start"] for g in games] == sorted(g["start"] for g in games)
    assert all(g["start"].tzinfo is not None for g in games)


def test_schedule_scores_only_for_played_games(schedule):
    for g in schedule["games"]:
        if g["final"]:
            assert isinstance(g["home_score"], int)
        else:
            assert g["home_score"] is None and g["away_score"] is None


def test_overtime_and_shootout_are_flagged(schedule):
    assert any(g["overtime"] for g in schedule["games"])
    assert any(g["shootout"] for g in schedule["games"])


def test_venue_and_city(schedule):
    g = schedule["games"][0]
    assert g["venue"] == "Complexe sportif l'Ancienne-Lorette"
    assert g["city"] == "L'ANCIENNE-LORETTE"


def test_standings_rows(standings):
    assert len(standings) == 8
    first = standings[0]
    assert first["rank"] == 1
    assert (
        first["games_played"]
        == first["wins"] + first["losses"] + first["ot_losses"] + first["so_losses"]
    )
    assert first["goal_diff"] == first["goals_for"] - first["goals_against"]
    assert first["name"] == "Bataillon St-Hyacinthe"
    assert first["logo"].startswith("https://")


def test_standings_team_ids_match_the_schedule(schedule, standings):
    assert {r["team_id"] for r in standings} <= set(schedule["teams"])


def test_logo_is_added_to_teams(schedule, standings):
    assert schedule["teams"][standings[0]["team_id"]]["logo"] == standings[0]["logo"]


def test_unexpected_pages_raise():
    with pytest.raises(h.ParseError):
        h.parse_schedule("<html>nothing</html>")
    with pytest.raises(h.ParseError):
        h.parse_standings("<html><table class='statistic_displayer'></table></html>")


def test_standings_width_mismatch_raises():
    page = (FIX / "classement.html").read_text(encoding="utf-8")
    broken = page.replace('<td class="col_rank">', '<td class="col_rank"></td><td>', 1)
    with pytest.raises(h.ParseError):
        h.parse_standings(broken)


def _game(**kw):
    base = {
        "home_id": "1", "away_id": "2", "home_score": 3, "away_score": 2,
        "final": True, "overtime": False, "shootout": False,
    }  # fmt: skip
    return {**base, **kw}


@pytest.mark.parametrize(
    "game,team,expected",
    [
        (_game(), "1", "W"),
        (_game(), "2", "L"),
        (_game(overtime=True), "1", "OTW"),
        (_game(overtime=True), "2", "OTL"),
        (_game(shootout=True), "2", "SOL"),
        (_game(final=False), "1", None),
        (_game(home_score=None, away_score=None), "1", None),
    ],
)
def test_result_for(game, team, expected):
    assert h.result_for(game, team) == expected


def test_team_view_next_and_last(schedule):
    team_id = schedule["games"][0]["home_id"]
    view = h.team_view(schedule["games"], schedule["teams"], team_id)
    assert view and all(g["opponent_id"] != team_id for g in view)
    nxt, last = h.next_and_last(view)
    assert last is None or last["final"]
    assert nxt is None or not nxt["final"]


def test_next_game_skips_cancelled():
    view = [
        {"final": False, "status": "cancelled", "game_id": "a"},
        {"final": False, "status": "scheduled", "game_id": "b"},
    ]
    assert h.next_and_last(view)[0]["game_id"] == "b"


def test_game_window():
    start = datetime(2026, 12, 27, 20, tzinfo=timezone.utc)
    games = [{"start": start}]
    before, after = timedelta(hours=1), timedelta(hours=4)
    assert h.in_game_window(games, start - timedelta(minutes=30), before, after)
    assert not h.in_game_window(games, start - timedelta(hours=2), before, after)
    assert not h.in_game_window(games, start + timedelta(hours=5), before, after)


def _page(name):
    return (FIX / f"{name}.html").read_text(encoding="utf-8")


def test_schedule_gives_the_season_identifiers(schedule):
    assert set(schedule["season"]) == {"season", "subSeason", "category"}
    assert all(schedule["season"].values())


def test_tables_survive_rows_that_are_never_closed():
    html = (
        '<table class="statistic_displayer"><thead><tr><th>A</th><th>B</th></tr>'
        "</thead><tbody><tr><td>1</td><td>2</td><tr><td>3</td><td>4</td></tbody></table>"
    )
    table = h.read_tables(html)[0]
    assert table["headers"] == ["A", "B"]
    assert [[c["text"] for c in r] for r in table["rows"]] == [["1", "2"], ["3", "4"]]


def test_players():
    rows = h.parse_players(_page("joueurs"))
    assert len(rows) == 6
    first = rows[0]
    assert first["rank"] == 1 and first["pts"] == first["g"] + first["a"]
    assert first["name"] and "," not in first["name"]
    assert first["team_id"] and first["abbr"]
    assert isinstance(first["avg"], float)
    assert isinstance(first["rookie"], bool)
    assert [r["pts"] for r in rows] == sorted((r["pts"] for r in rows), reverse=True)


def test_goalies():
    rows = h.parse_goalies(_page("gardiens"))
    assert len(rows) == 4
    first = rows[0]
    assert 0 < first["sv_pct"] < 1
    assert first["gaa"] > 0
    assert first["gp"] >= first["wins"] + first["losses"]
    assert first["team_id"]


def test_stars_newest_week_first():
    weeks = h.parse_stars(_page("etoiles"))
    assert len(weeks) == 2
    assert weeks[0]["id"] > weeks[1]["id"]
    assert weeks[0]["week"] == weeks[1]["week"] + 1
    for week in weeks:
        assert [s["rank"] for s in week["stars"]] == [1, 2, 3]
        assert all(s["name"] and s["team_id"] for s in week["stars"])
    assert weeks[0]["stars"][0]["title"] == "Première étoile"


def test_suspensions_and_team_ids(schedule):
    rows = h.parse_suspensions(_page("suspensions"))
    assert rows and all(r["games"] >= r["served"] for r in rows)
    named = h.with_team_ids(rows, schedule["teams"])
    assert all(r["team_id"] in schedule["teams"] for r in named)


def test_transactions_map_logos_to_teams(schedule, standings):
    rows = h.parse_transactions(_page("transactions"))
    assert len(rows) == 6
    assert rows[0]["number"] > rows[-1]["number"]
    assert rows[0]["date"] and rows[0]["date"].startswith("20")
    trades = h.trades_view(rows, schedule["teams"])
    assert all(t["a"]["team_id"] in schedule["teams"] for t in trades)
    assert all(t["b"]["team_id"] in schedule["teams"] for t in trades)
    assert all(t["a"]["items"] and t["b"]["items"] for t in trades)


def test_french_dates():
    assert h._fr_date("21 décembre 2026") == "2026-12-21"
    assert h._fr_date("1 août 2026") == "2026-08-01"
    assert h._fr_date("31 février 2026") is None
    assert h._fr_date("bientôt") is None


def test_protected_players_have_no_age():
    rows = h.parse_protected(_page("proteges"))
    assert len(rows) == 8
    assert set(rows[0]) == {"name", "photo", "team_id", "team_name", "pos"}
    assert all(r["team_id"] for r in rows)


def test_team_profile_reads_the_figures_of_the_team_only():
    profile = h.parse_team_profile(_page("equipe"))
    stats = profile["team_stats"]
    assert (
        stats["gp"]
        == stats["wins"] + stats["losses"] + stats["ot_losses"] + stats["so_losses"]
    )
    assert 0 < stats["pp_pct"] < 100
    first = profile["players"][0]
    # The first player moved between teams: the row shows the figures of this team.
    assert first["name"] == "Louis-Philippe Denis"
    assert first["gp"] == 4 and first["pts"] == 4
    assert all("-->" not in p["name"] for p in profile["players"])
    assert profile["goalies"] and profile["staff"]
    assert any(s["role"] == "Entraîneur-Chef" for s in profile["staff"])


@pytest.mark.parametrize(
    "parser",
    [
        "parse_players",
        "parse_goalies",
        "parse_stars",
        "parse_suspensions",
        "parse_transactions",
        "parse_protected",
        "parse_team_profile",
    ],
)
def test_unexpected_pages_raise_for_every_reader(parser):
    with pytest.raises(h.ParseError):
        getattr(h, parser)("<html><body>nothing</body></html>")


def test_photos_are_urls_and_the_generic_picture_is_dropped():
    assert h.photo_url(None) is None
    assert h.photo_url("https://x/img/default_face_20_20.png") is None
    assert h.photo_url("https://x/img/a.jpg") == "https://x/img/a.jpg"


def test_photos_of_players_goalies_stars_and_staff_pages():
    players = h.parse_players(_page("joueurs"))
    assert players[0]["photo"].startswith("https://")
    assert h.parse_goalies(_page("gardiens"))[0]["photo"].startswith("https://")
    star = h.parse_stars(_page("etoiles"))[0]["stars"][0]
    assert star["photo"].startswith("https://")
    profile = h.parse_team_profile(_page("equipe"))
    # The profile page shows a tiny placeholder in src: the real one is data-image-src.
    assert profile["players"][0]["photo"].startswith("https://")
    assert h.parse_suspensions(_page("suspensions"))[0]["photo"].startswith("https://")
    assert h.parse_protected(_page("proteges"))[0]["photo"].startswith("https://")


def test_calendar_events(schedule, standings):
    team_id = schedule["games"][0]["home_id"]
    view = h.team_view(schedule["games"], schedule["teams"], team_id)
    events = h.calendar_events(view, "Team")
    assert len(events) == len(view)
    assert all(e["end"] - e["start"] == h.GAME_LENGTH for e in events)
    assert [e["start"] for e in events] == sorted(e["start"] for e in events)
    first = events[0]
    assert first["summary"].startswith("Team vs ")  # first game: at home
    assert "(" in first["summary"]  # a final game shows its result
    assert first["location"]


def test_calendar_leaves_cancelled_games_out_and_lists_links():
    base = {
        "game_id": "77", "date": "2026-12-27T20:00:00+00:00", "home": False, "opponent_name": "Rival",
        "final": False, "result": None, "team_score": None, "opponent_score": None,
        "venue": "Arena", "status": "scheduled", "broadcast": "https://tv", "tickets": None,
    }  # fmt: skip
    cancelled = {**base, "status": "cancelled"}
    events = h.calendar_events([base, cancelled], "Team")
    assert len(events) == 1
    assert events[0]["summary"] == "Team @ Rival"
    assert events[0]["description"] == "https://tv"


def test_calendar_events_have_a_stable_unique_id(schedule):
    team_id = schedule["games"][0]["home_id"]
    view = h.team_view(schedule["games"], schedule["teams"], team_id)
    events = h.calendar_events(view, "Team", team_id)
    uids = [e["uid"] for e in events]
    assert len(set(uids)) == len(uids)
    assert all(u.endswith(f"-{team_id}") for u in uids)


def test_feed_secrets_are_long_and_different():
    a, b = h.new_feed_secret(), h.new_feed_secret()
    assert a != b and len(a) >= 40
    assert all(c.isalnum() or c in "-_" for c in a)
