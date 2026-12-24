"""Data coordinator for the LNAH integration."""

from __future__ import annotations

import logging
import time
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import LNAHApi, LNAHApiError
from .const import (
    ACTIVE_AFTER,
    ACTIVE_BEFORE,
    CONF_TEAM_ID,
    DAILY_INTERVAL,
    DOMAIN,
    WAKE_INTERVAL,
)
from .helpers import (
    in_game_window,
    league_view,
    next_and_last,
    played_count,
    standing_for,
    team_view,
)

_LOGGER = logging.getLogger(__name__)


class LNAHCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Schedule, results and standings of the league.

    The coordinator wakes up every 15 minutes but only reads the site once a
    day, and at every wake-up from 1 h before to 4 h after a game. The
    standings page is read again only when a game has finished since the last
    read, or after a day.
    """

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, api: LNAHApi) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN}_{entry.data[CONF_TEAM_ID]}",
            update_interval=timedelta(seconds=WAKE_INTERVAL),
        )
        self.api = api
        self.team_id: str = str(entry.data[CONF_TEAM_ID])
        self._schedule_at = 0.0
        self._standings_at = 0.0
        self._played = -1
        self._was_active = False
        self._games: list[dict[str, Any]] = []
        self._standings: list[dict[str, Any]] = []

    def _active(self) -> bool:
        return in_game_window(
            self._games,
            dt_util.utcnow(),
            timedelta(seconds=ACTIVE_BEFORE),
            timedelta(seconds=ACTIVE_AFTER),
        ) or any(g["live"] for g in self._games)

    async def _async_update_data(self) -> dict[str, Any]:
        active = self._active()
        leaving = self._was_active and not active
        fresh = time.monotonic() - self._schedule_at < DAILY_INTERVAL
        if self.data is not None and fresh and not active and not leaving:
            return self.data
        self._was_active = active
        try:
            schedule = await self.api.schedule()
            games, teams = schedule["games"], schedule["teams"]
            played = played_count(games)
            stale = time.monotonic() - self._standings_at >= DAILY_INTERVAL
            if stale or played != self._played or not self._standings:
                self._standings = await self.api.standings(teams)
                self._standings_at = time.monotonic()
                self._played = played
            else:
                # The logos come with the standings page: keep the ones known.
                known = {str(r["team_id"]): r for r in self._standings}
                for tid, team in teams.items():
                    team["logo"] = (known.get(tid) or {}).get("logo")
        except LNAHApiError as err:
            raise UpdateFailed(str(err)) from err
        self._schedule_at = time.monotonic()
        self._games = games
        view = team_view(games, teams, self.team_id)
        upcoming, last = next_and_last(view)
        return {
            "team_id": self.team_id,
            "teams": teams,
            "games": games,
            "schedule": view,
            "league_schedule": league_view(games, teams),
            "next": upcoming,
            "last": last,
            "standing": standing_for(self._standings, self.team_id),
            "standings": self._standings,
        }
