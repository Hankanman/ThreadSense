"""UI setup for ThreadSense."""
from __future__ import annotations

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (CONF_AUTO_BASELINE, CONF_DIAGNOSTICS_URL, CONF_LINK_ROOMS,
                    CONF_OCCUPIED_THRESHOLD, CONF_ROOM_AREAS, CONF_SCAN_INTERVAL,
                    CONF_SIMULATOR_SCENARIO, CONF_SOURCE, DEFAULT_SCAN_INTERVAL,
                    DOMAIN, MAX_SCAN_INTERVAL, MIN_SCAN_INTERVAL)

SCENARIOS = ["empty", "static_presence", "movement", "interference", "drift"]
SOURCES = ["simulator", "thread_neighbor_feed", "thread_diagnostic_preview"]
FEED_SOURCE = "thread_neighbor_feed"

_LINK_ROOMS_HINT = (
    "Optional room-wise setup: one assignment per line. Left side may be a "
    "full link id, an observer/node name (covers all its links) or an "
    "'observer:' prefix; right side is the room id, e.g. 'node-1 = living_room'. "
    "Room ids matching a Home Assistant area name or id place the entities "
    "into that area. Links without a mapping are reported under 'unassigned'. "
    "Room labels describe areas only, never people."
)

_FEED_URL_HINT = (
    "HTTP(S) endpoint returning a JSON array of neighbor-diagnostics nodes "
    "(or an object with a 'nodes' array). Each node needs an observer id and "
    "NeighborTable rows with real fields like LastRssi, AverageRssi, LQI, Age. "
    "No data is invented; feeds without measured values report "
    "insufficient_thread_diagnostics."
)


def _opt(key, default):
    return vol.Optional(key, default=default)


_SCAN_INTERVAL_VALUE = vol.All(vol.Coerce(int), vol.Range(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL))
_OCCUPIED_THRESHOLD_VALUE = vol.All(vol.Coerce(float), vol.Range(min=0.3, max=0.9))


def _scan_interval_key(default):
    return vol.Optional(CONF_SCAN_INTERVAL, default=default)


class ThreadSenseConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            source = user_input[CONF_SOURCE]
            if source == FEED_SOURCE:
                url = (user_input.get(CONF_DIAGNOSTICS_URL) or "").strip()
                if not url:
                    errors["base"] = "missing_feed_url"
                elif not url.startswith(("http://", "https://")):
                    errors["base"] = "invalid_feed_url"
            if not errors:
                await self.async_set_unique_id("threadsense_default")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=user_input[CONF_NAME], data=user_input)
        schema = vol.Schema({
            vol.Required(CONF_NAME, default="ThreadSense"): str,
            vol.Required(CONF_SOURCE, default="simulator"): vol.In(SOURCES),
            vol.Optional(CONF_SIMULATOR_SCENARIO, default="movement"): vol.In(SCENARIOS),
            _opt(CONF_DIAGNOSTICS_URL, default=""): str,
            _opt(CONF_LINK_ROOMS, default=""): str,
            _opt(CONF_ROOM_AREAS, default=[]): selector.AreaSelector(
                selector.AreaSelectorConfig(multiple=True)),
            _scan_interval_key(DEFAULT_SCAN_INTERVAL): _SCAN_INTERVAL_VALUE,
            _opt(CONF_OCCUPIED_THRESHOLD, default=0.55): _OCCUPIED_THRESHOLD_VALUE,
        })
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors,
                                    description_placeholders={
                                        "link_rooms_hint": _LINK_ROOMS_HINT,
                                        "feed_url_hint": _FEED_URL_HINT})

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        # Modern HA sets ``handler``/``hass`` itself; ``config_entry`` is a
        # read-only property resolved from them, so no constructor args.
        return ThreadSenseOptionsFlow()


class ThreadSenseOptionsFlow(config_entries.OptionsFlow):
    def _value(self, key, default=None):
        return (self.config_entry.options.get(key)
                or self.config_entry.data.get(key) or default)

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        return self.async_show_form(step_id="init", data_schema=vol.Schema({
            vol.Optional(CONF_SIMULATOR_SCENARIO,
                         default=self._value(CONF_SIMULATOR_SCENARIO, "movement")):
                vol.In(SCENARIOS),
            _opt(CONF_DIAGNOSTICS_URL, default=self._value(CONF_DIAGNOSTICS_URL, "")): str,
            _opt(CONF_LINK_ROOMS, default=self._value(CONF_LINK_ROOMS, "")): str,
            _opt(CONF_ROOM_AREAS, default=self._value(CONF_ROOM_AREAS, [])): selector.AreaSelector(
                selector.AreaSelectorConfig(multiple=True)),
            _opt(CONF_AUTO_BASELINE, default=bool(self._value(CONF_AUTO_BASELINE, False))): bool,
            _scan_interval_key(self._value(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)): _SCAN_INTERVAL_VALUE,
            _opt(CONF_OCCUPIED_THRESHOLD, default=self._value(CONF_OCCUPIED_THRESHOLD, 0.55)): _OCCUPIED_THRESHOLD_VALUE,
        }), description_placeholders={
            "link_rooms_hint": _LINK_ROOMS_HINT,
            "feed_url_hint": _FEED_URL_HINT})
