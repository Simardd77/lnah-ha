"""Sensors for the LNAH integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import MATCH_ALL
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import LNAHConfigEntry
from .entity import LNAHEntity

GAME_KEYS = (
    "game_id",
    "home",
    "opponent_name",
    "opponent_abbr",
    "team_score",
    "opponent_score",
    "result",
    "overtime",
    "shootout",
    "venue",
    "broadcast",
    "tickets",
)


def _game_attrs(game: dict[str, Any] | None) -> dict[str, Any]:
    if not game:
        return {}
    return {"start": game["date"], **{k: game.get(k) for k in GAME_KEYS}}


def _stand(key: str) -> Callable[[dict[str, Any]], Any]:
    def fn(d: dict[str, Any]) -> Any:
        row = d.get("standing")
        return row.get(key) if row else None

    return fn


def _last_state(d: dict[str, Any]) -> str | None:
    g = d.get("last")
    if not g:
        return None
    return f"{g['result']} {g['team_score']}-{g['opponent_score']}"


def _count(d: dict[str, Any], key: str) -> int | None:
    """Number of rows of a list, None while the page has not been read."""
    rows = d.get(key)
    return None if rows is None else len(rows)


def _with_teams(d: dict[str, Any], attrs: dict[str, Any]) -> dict[str, Any]:
    """Add the compact team list the cards use to find logos and names."""
    return {
        **attrs,
        "teams": d.get("teams_view", {}),
        "team_id": d.get("team_id"),
        "team_name": d.get("team_name"),
    }


def _remaining(rows: list[dict[str, Any]]) -> int | None:
    return sum(1 for g in rows if not g["final"]) or None


@dataclass(frozen=True, kw_only=True)
class LNAHSensorDescription(SensorEntityDescription):
    big: bool = False
    value_fn: Callable[[dict[str, Any]], Any]
    attrs_fn: Callable[[dict[str, Any]], dict[str, Any]] | None = None


SENSORS: tuple[LNAHSensorDescription, ...] = (
    LNAHSensorDescription(
        key="next_game",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda d: (
            datetime.fromisoformat(d["next"]["date"]) if d.get("next") else None
        ),
        attrs_fn=lambda d: _game_attrs(d.get("next")),
    ),
    LNAHSensorDescription(
        key="next_opponent",
        value_fn=lambda d: d["next"]["opponent_name"] if d.get("next") else None,
    ),
    LNAHSensorDescription(
        key="last_game",
        value_fn=_last_state,
        attrs_fn=lambda d: _game_attrs(d.get("last")),
    ),
    LNAHSensorDescription(
        key="league_rank",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_stand("rank"),
    ),
    LNAHSensorDescription(
        key="points",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_stand("points"),
    ),
    LNAHSensorDescription(
        key="games_played",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_stand("games_played"),
    ),
    LNAHSensorDescription(
        key="wins",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_stand("wins"),
    ),
    LNAHSensorDescription(
        key="losses",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_stand("losses"),
    ),
    LNAHSensorDescription(
        key="goals_for",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_stand("goals_for"),
    ),
    LNAHSensorDescription(
        key="goals_against",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_stand("goals_against"),
    ),
    LNAHSensorDescription(
        key="streak",
        value_fn=_stand("streak"),
        attrs_fn=lambda d: dict(d.get("standing") or {}),
    ),
    LNAHSensorDescription(
        key="standings",
        big=True,
        value_fn=lambda d: len(d.get("standings", [])) or None,
        attrs_fn=lambda d: {
            "teams": d.get("standings", []),
            "team_id": d.get("team_id"),
        },
    ),
    LNAHSensorDescription(
        key="schedule_list",
        big=True,
        value_fn=lambda d: _remaining(d.get("schedule", [])),
        attrs_fn=lambda d: {
            "games": d.get("schedule", []),
            "team_name": d.get("team_name"),
        },
    ),
    LNAHSensorDescription(
        key="league_leaders",
        big=True,
        value_fn=lambda d: _count(d, "skaters"),
        attrs_fn=lambda d: _with_teams(
            d, {"skaters": d.get("skaters") or [], "goalies": d.get("goalies") or []}
        ),
    ),
    LNAHSensorDescription(
        key="weekly_stars",
        big=True,
        value_fn=lambda d: (d["stars"][0]["week"] if d.get("stars") else None),
        attrs_fn=lambda d: _with_teams(d, {"weeks": d.get("stars") or []}),
    ),
    LNAHSensorDescription(
        key="suspensions",
        big=True,
        value_fn=lambda d: _count(d, "suspensions"),
        attrs_fn=lambda d: _with_teams(d, {"suspensions": d.get("suspensions") or []}),
    ),
    LNAHSensorDescription(
        key="transactions",
        big=True,
        value_fn=lambda d: _count(d, "transactions"),
        attrs_fn=lambda d: _with_teams(
            d, {"transactions": d.get("transactions") or []}
        ),
    ),
    LNAHSensorDescription(
        key="protected_players",
        big=True,
        value_fn=lambda d: _count(d, "protected"),
        attrs_fn=lambda d: _with_teams(d, {"players": d.get("protected") or []}),
    ),
    LNAHSensorDescription(
        key="roster",
        big=True,
        value_fn=lambda d: (
            len(d["profile"]["players"]) + len(d["profile"]["goalies"])
            if d.get("profile")
            else None
        ),
        attrs_fn=lambda d: _with_teams(d, dict(d.get("profile") or {})),
    ),
    LNAHSensorDescription(
        key="league_schedule_list",
        big=True,
        value_fn=lambda d: _remaining(d.get("league_schedule", [])),
        attrs_fn=lambda d: {
            "games": d.get("league_schedule", []),
            "team_id": d.get("team_id"),
        },
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: LNAHConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities(
        (LNAHDataSensor if d.big else LNAHSensor)(entry.runtime_data, entry, d)
        for d in SENSORS
    )


class LNAHSensor(LNAHEntity, SensorEntity):
    entity_description: LNAHSensorDescription

    def __init__(self, coordinator, entry, description: LNAHSensorDescription) -> None:
        super().__init__(coordinator, entry, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        return self.entity_description.value_fn(self.coordinator.data or {})

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        fn = self.entity_description.attrs_fn
        return fn(self.coordinator.data or {}) if fn else None


class LNAHDataSensor(LNAHSensor):
    """Large attributes that must not be stored in the database."""

    _unrecorded_attributes = frozenset({MATCH_ALL})
