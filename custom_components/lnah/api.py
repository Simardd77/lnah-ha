"""Reads the public pages of lnah.com."""

from __future__ import annotations

import asyncio
from typing import Any

import aiohttp

from .const import (
    GOALIES_URL,
    PLAYERS_URL,
    PROTECTED_URL,
    SCHEDULE_URL,
    STANDINGS_URL,
    STARS_URL,
    SUSPENSIONS_URL,
    TEAM_PROFILE_URL,
    TRANSACTIONS_URL,
    USER_AGENT,
)
from .helpers import (
    ParseError,
    merge_standings,
    parse_goalies,
    parse_players,
    parse_protected,
    parse_schedule,
    parse_standings,
    parse_stars,
    parse_suspensions,
    parse_team_profile,
    parse_transactions,
)


class LNAHApiError(Exception):
    """The page cannot be reached or does not look as expected."""


class LNAHApi:
    def __init__(self, session: aiohttp.ClientSession, parse_runner=None) -> None:
        self._session = session
        # Parsing a 400 KB page is done off the event loop when a runner is given.
        self._run = parse_runner

    async def _html(self, url: str, params: dict[str, str] | None = None) -> str:
        try:
            async with asyncio.timeout(30):
                resp = await self._session.get(
                    url, params=params, headers={"User-Agent": USER_AGENT}
                )
                resp.raise_for_status()
                return await resp.text()
        except (aiohttp.ClientError, TimeoutError) as err:
            raise LNAHApiError(f"Request to {url} failed: {err}") from err

    async def _parse(self, fn, html: str) -> Any:
        try:
            if self._run is not None:
                return await self._run(fn, html)
            return fn(html)
        except ParseError as err:
            raise LNAHApiError(f"Unexpected page layout: {err}") from err

    async def _read(self, url: str, fn, params: dict[str, str] | None = None) -> Any:
        return await self._parse(fn, await self._html(url, params))

    async def schedule(self) -> dict[str, Any]:
        """{"games": [...], "teams": {...}, "season": {...}} for the current season."""
        return await self._read(SCHEDULE_URL, parse_schedule)

    async def standings(self, teams: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
        rows = await self._read(STANDINGS_URL, parse_standings)
        return merge_standings(rows, teams)

    # The pages below are asked for the season given by the schedule page.

    async def players(self, season: dict[str, str]) -> list[dict[str, Any]]:
        return await self._read(PLAYERS_URL, parse_players, season)

    async def goalies(self, season: dict[str, str]) -> list[dict[str, Any]]:
        return await self._read(GOALIES_URL, parse_goalies, season)

    async def stars(self, season: dict[str, str]) -> list[dict[str, Any]]:
        return await self._read(STARS_URL, parse_stars, season)

    async def suspensions(self, season: dict[str, str]) -> list[dict[str, Any]]:
        return await self._read(SUSPENSIONS_URL, parse_suspensions, season)

    async def transactions(self, season: dict[str, str]) -> list[dict[str, Any]]:
        return await self._read(TRANSACTIONS_URL, parse_transactions, season)

    async def protected(self, season: dict[str, str]) -> list[dict[str, Any]]:
        return await self._read(PROTECTED_URL, parse_protected, season)

    async def team_profile(
        self, season: dict[str, str], team_id: str
    ) -> dict[str, Any]:
        return await self._read(
            TEAM_PROFILE_URL, parse_team_profile, {**season, "team": team_id}
        )
