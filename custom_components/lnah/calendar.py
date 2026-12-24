"""Calendar of the games of the team."""

from __future__ import annotations

from datetime import datetime

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from . import LNAHConfigEntry
from .const import CONF_TEAM_ID, CONF_TEAM_NAME
from .entity import LNAHEntity
from .helpers import calendar_events


async def async_setup_entry(
    hass: HomeAssistant, entry: LNAHConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([LNAHCalendar(entry.runtime_data, entry)])


class LNAHCalendar(LNAHEntity, CalendarEntity):
    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry, "schedule")
        self._team_name = entry.data[CONF_TEAM_NAME]
        self._team_id = str(entry.data[CONF_TEAM_ID])

    def _events(self) -> list[CalendarEvent]:
        view = (self.coordinator.data or {}).get("schedule", [])
        return [
            CalendarEvent(**e)
            for e in calendar_events(view, self._team_name, self._team_id)
        ]

    @property
    def event(self) -> CalendarEvent | None:
        now = dt_util.now()
        return next((e for e in self._events() if e.end > now), None)

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        return [e for e in self._events() if e.end > start_date and e.start < end_date]
