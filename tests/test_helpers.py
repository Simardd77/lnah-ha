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
