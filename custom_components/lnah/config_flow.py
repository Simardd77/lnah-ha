"""Config flow for the LNAH integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
)

from . import make_api
from .api import LNAHApiError
from .const import CONF_TEAM_ID, CONF_TEAM_NAME, DOMAIN


class LNAHConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._teams: dict[str, dict[str, Any]] = {}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if not self._teams:
            try:
                self._teams = (await make_api(self.hass).schedule())["teams"]
            except LNAHApiError:
                return self.async_abort(reason="cannot_connect")
        if user_input is not None:
            team = self._teams[user_input[CONF_TEAM_ID]]
            await self.async_set_unique_id(team["id"])
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=team["name"],
                data={CONF_TEAM_ID: team["id"], CONF_TEAM_NAME: team["name"]},
            )
        options = [
            SelectOptionDict(value=tid, label=t["name"] or t.get("abbr") or tid)
            for tid, t in sorted(self._teams.items(), key=lambda kv: kv[1]["name"])
        ]
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_TEAM_ID): SelectSelector(
                        SelectSelectorConfig(options=options)
                    )
                }
            ),
        )
