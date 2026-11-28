"""UI setup for ThreadSense."""
from __future__ import annotations

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.core import callback

from .const import CONF_LINK_ROOMS, CONF_SIMULATOR_SCENARIO, CONF_SOURCE, DOMAIN

SCENARIOS = ["empty", "static_presence", "movement", "interference", "drift"]
SOURCES = ["simulator", "thread_diagnostic_preview"]

_LINK_ROOMS_DESCRIPTION = (
    "Optional room-wise testing: one 'link_id = room_id' pair per line, "
    "e.g. 'sim-link-1 = living_room'. Links without a mapping are reported "
    "under 'unassigned'. Room labels describe areas only, never people."
)


def _link_rooms_key(default: str = ""):
    return vol.Optional(CONF_LINK_ROOMS, default=default)


class ThreadSenseConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            await self.async_set_unique_id("threadsense_default")
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=user_input[CONF_NAME], data=user_input)
        schema = vol.Schema({
            vol.Required(CONF_NAME, default="ThreadSense"): str,
            vol.Required(CONF_SOURCE, default="simulator"): vol.In(SOURCES),
            vol.Optional(CONF_SIMULATOR_SCENARIO, default="movement"): vol.In(SCENARIOS),
            _link_rooms_key(): str,
        })
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors,
                                    description_placeholders={"link_rooms_hint": _LINK_ROOMS_DESCRIPTION})

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return ThreadSenseOptionsFlow(config_entry)


class ThreadSenseOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry):
        self.config_entry = config_entry

    def _current_link_rooms(self) -> str:
        return (self.config_entry.options.get(CONF_LINK_ROOMS)
                or self.config_entry.data.get(CONF_LINK_ROOMS) or "")

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        return self.async_show_form(step_id="init", data_schema=vol.Schema({
            vol.Optional(CONF_SIMULATOR_SCENARIO,
                         default=self.config_entry.options.get(CONF_SIMULATOR_SCENARIO,
                             self.config_entry.data.get(CONF_SIMULATOR_SCENARIO, "movement"))):
                vol.In(SCENARIOS),
            _link_rooms_key(self._current_link_rooms()): str,
        }), description_placeholders={"link_rooms_hint": _LINK_ROOMS_DESCRIPTION})
