"""Reads the public schedule and standings pages of lnah.com."""

from __future__ import annotations

import asyncio
from typing import Any

import aiohttp

from .const import SCHEDULE_URL, STANDINGS_URL, USER_AGENT
from .helpers import ParseError, merge_standings, parse_schedule, parse_standings


class LNAHApiError(Exception):
    """The page cannot be reached or does not look as expected."""


class LNAHApi:
    def __init__(self, session: aiohttp.ClientSession, parse_runner=None) -> None:
        self._session = session
        # Parsing a 400 KB page is done off the event loop when a runner is given.
        self._run = parse_runner

    async def _html(self, url: str) -> str:
        try:
            async with asyncio.timeout(30):
                resp = await self._session.get(url, headers={"User-Agent": USER_AGENT})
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

    async def schedule(self) -> dict[str, Any]:
        """{"games": [...], "teams": {...}} for the current season."""
        return await self._parse(parse_schedule, await self._html(SCHEDULE_URL))

    async def standings(self, teams: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
        rows = await self._parse(parse_standings, await self._html(STANDINGS_URL))
        return merge_standings(rows, teams)
