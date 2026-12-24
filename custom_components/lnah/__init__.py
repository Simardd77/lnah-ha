"""LNAH (Ligue nord-américaine de hockey) integration."""

from __future__ import annotations

from pathlib import Path

from aiohttp import web
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import HomeAssistantView
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType

from .api import LNAHApi
from .const import CONF_FEED_SECRET, DOMAIN, FRONTEND_URL, VERSION
from .coordinator import LNAHCoordinator
from .helpers import new_feed_secret
from .http import LNAHIcsView

PLATFORMS = [Platform.SENSOR, Platform.CALENDAR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
WWW = Path(__file__).parent / "www"

type LNAHConfigEntry = ConfigEntry[LNAHCoordinator]


class LNAHStaticView(HomeAssistantView):
    """Serve the card files: scripts are revalidated, images cached for a day."""

    url = FRONTEND_URL + "/{path:.+}"
    name = "lnah:static"
    requires_auth = False

    async def get(self, request: web.Request, path: str) -> web.StreamResponse:
        file = (WWW / path).resolve()
        if not file.is_relative_to(WWW.resolve()) or not file.is_file():
            raise web.HTTPNotFound
        cache = (
            "no-cache" if file.suffix in (".js", ".json") else "public, max-age=86400"
        )
        return web.FileResponse(file, headers={"Cache-Control": cache})


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the LNAH cards and load them in every dashboard."""
    hass.http.register_view(LNAHStaticView())
    hass.http.register_view(LNAHIcsView(hass))
    add_extra_js_url(hass, f"{FRONTEND_URL}/lnah-cards.js?v={VERSION}")
    return True


def make_api(hass: HomeAssistant) -> LNAHApi:
    """Client that parses the pages in the executor, off the event loop."""
    return LNAHApi(
        async_get_clientsession(hass),
        parse_runner=lambda fn, html: hass.async_add_executor_job(fn, html),
    )


async def async_setup_entry(hass: HomeAssistant, entry: LNAHConfigEntry) -> bool:
    if not entry.data.get(CONF_FEED_SECRET):
        # An entry made before the calendar feed existed gets its secret now.
        hass.config_entries.async_update_entry(
            entry, data={**entry.data, CONF_FEED_SECRET: new_feed_secret()}
        )
    coordinator = LNAHCoordinator(hass, entry, make_api(hass))
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: LNAHConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
