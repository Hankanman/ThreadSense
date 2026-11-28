"""HA coordinator that turns normalized samples into link and room states."""
from __future__ import annotations

from datetime import timedelta
import logging

import aiohttp
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .collectors.neighbors import parse_feed_payload
from .collectors.otbr import OTBRDiagnosticCollector
from .const import (CONF_DIAGNOSTICS_URL, CONF_LINK_ROOMS, CONF_OCCUPIED_THRESHOLD,
                    CONF_SCAN_INTERVAL, CONF_SIMULATOR_SCENARIO, CONF_SOURCE,
                    DEFAULT_SCAN_INTERVAL, DOMAIN, MAX_SCAN_INTERVAL, MIN_SCAN_INTERVAL)
from .core.algorithm import LinkProcessor, aggregate_links
from .core.rooms import parse_link_room_map, resolve_link_room
from .core.samples import RoomState
from .core.simulator import generate_scenario

_LOGGER = logging.getLogger(__name__)

# Links without an explicit room mapping land here so their evidence stays
# visible instead of being silently dropped or merged into a named room.
UNASSIGNED_ROOM = "unassigned"
FEED_SOURCE = "thread_neighbor_feed"
FEED_TIMEOUT = aiohttp.ClientTimeout(total=10)


class ThreadSenseCoordinator(DataUpdateCoordinator):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        interval = self._scan_interval(entry)
        super().__init__(hass, _LOGGER, name=DOMAIN, update_interval=timedelta(seconds=interval), config_entry=entry)
        self.entry = entry
        self.processor = LinkProcessor()
        self.collector = OTBRDiagnosticCollector()
        self.counter = 0
        self.latest_sample = None
        self.simulation_index = 0
        self.simulation_stream = []
        self.simulation_scenario = None
        self.links = {}
        self.link_rooms = self._configured_link_rooms()

    @staticmethod
    def _scan_interval(entry: ConfigEntry) -> int:
        raw = entry.options.get(CONF_SCAN_INTERVAL) or entry.data.get(CONF_SCAN_INTERVAL) or DEFAULT_SCAN_INTERVAL
        try:
            return max(MIN_SCAN_INTERVAL, min(MAX_SCAN_INTERVAL, int(raw)))
        except (TypeError, ValueError):
            return DEFAULT_SCAN_INTERVAL

    def _configured_link_rooms(self) -> dict[str, str]:
        text = self.entry.options.get(CONF_LINK_ROOMS) or self.entry.data.get(CONF_LINK_ROOMS)
        return parse_link_room_map(text)

    def _diagnostics_url(self) -> str | None:
        return self.entry.options.get(CONF_DIAGNOSTICS_URL) or self.entry.data.get(CONF_DIAGNOSTICS_URL)

    def _effective_link_rooms(self) -> dict[str, str]:
        """Resolve every observed link to a room (exact, observer or prefix match)."""
        rooms: dict[str, str] = {}
        has_mapping = bool(self.link_rooms)
        for link_id in self.links:
            room = resolve_link_room(link_id, self.link_rooms)
            rooms[link_id] = room or (UNASSIGNED_ROOM if has_mapping else "demo_room")
        return rooms

    def _occupied_threshold(self) -> float:
        raw = self.entry.options.get(CONF_OCCUPIED_THRESHOLD) or self.entry.data.get(CONF_OCCUPIED_THRESHOLD, 0.55)
        try:
            return float(raw)
        except (TypeError, ValueError):
            return 0.55

    def _aggregate_rooms(self, link_rooms: dict[str, str]) -> dict[str, RoomState]:
        """Aggregate links and emit an explicit unknown state per configured room."""
        rooms = aggregate_links(self.links.values(), link_rooms,
                                occupied_threshold=self._occupied_threshold())
        configured = set(link_rooms.values()) | set(self.link_rooms.values())
        for room_id in configured:
            if room_id not in rooms:
                rooms[room_id] = RoomState(room_id, None, "unknown", "unavailable", 0, 0.0,
                                           None, ("no_links_assigned",))
        return rooms

    @staticmethod
    def _unavailable(diagnostic: str, **extra) -> dict:
        return {"source": "otbr_diagnostic", "status": "source_unavailable", "sample": None,
                "links": {}, "rooms": {}, "link_rooms": {}, "data_quality": 0.0,
                "diagnostic": diagnostic, "collector_available": False, "simulated": False, **extra}

    async def _async_update_data(self):
        # Options may change the room mapping or feed URL; re-read each cycle.
        self.link_rooms = self._configured_link_rooms()
        source = self.entry.data.get(CONF_SOURCE, "simulator")
        if source == "simulator":
            return await self._update_simulator()
        if source == FEED_SOURCE:
            return await self._update_feed()
        status = await self.collector.async_status()
        return self._unavailable(status.message, source="otbr_diagnostic",
                                 collector_available=status.available)

    async def _update_simulator(self) -> dict:
        scenario = self.entry.options.get(CONF_SIMULATOR_SCENARIO,
                      self.entry.data.get(CONF_SIMULATOR_SCENARIO, "movement"))
        if not self.simulation_stream or self.simulation_scenario != scenario:
            self.simulation_stream = generate_scenario(scenario, count=600, seed=7)
            self.simulation_index = 0
            self.simulation_scenario = scenario
        # Consume a continuous, deterministic 1 Hz synthetic stream. A real
        # collector must supply source timestamps and its own cadence.
        sample = self.simulation_stream[self.simulation_index % len(self.simulation_stream)]
        self.simulation_index += 5
        self.latest_sample = sample
        state = self.processor.add(sample)
        self.links[state.link_id] = state
        link_rooms = self._effective_link_rooms()
        rooms = self._aggregate_rooms(link_rooms)
        return {"source": "simulator", "status": "simulated", "sample": sample,
                "links": dict(self.links), "rooms": rooms, "link_rooms": link_rooms,
                "data_quality": 0.0, "diagnostic": "Synthetic data only; not a real RF motion detector",
                "simulated": True}

    async def _update_feed(self) -> dict:
        url = self._diagnostics_url()
        if not url:
            return self._unavailable("No diagnostics URL configured", source=FEED_SOURCE)
        try:
            session = async_get_clientsession(self.hass)
            async with session.get(url, timeout=FEED_TIMEOUT) as response:
                response.raise_for_status()
                payload = await response.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            _LOGGER.debug("neighbor feed request failed: %s", err)
            return self._unavailable(f"Diagnostics feed request failed ({type(err).__name__})",
                                     source=FEED_SOURCE)
        samples = parse_feed_payload(payload)
        if not samples:
            return self._unavailable("Feed contained no measured neighbor diagnostics",
                                     source=FEED_SOURCE, status="insufficient_thread_diagnostics")
        for sample in samples:
            state = self.processor.add(sample)
            self.links[state.link_id] = state
        link_rooms = self._effective_link_rooms()
        rooms = self._aggregate_rooms(link_rooms)
        quality = sum(s.quality for s in self.links.values()) / max(len(self.links), 1)
        return {"source": FEED_SOURCE, "status": "measured", "sample": samples[-1],
                "links": dict(self.links), "rooms": rooms, "link_rooms": link_rooms,
                "data_quality": round(quality, 4),
                "diagnostic": f"{len(samples)} measured neighbor diagnostics parsed",
                "feed_url": url, "simulated": False}

    async def async_get_config_entry_diagnostics(self):
        data = self.data or {}
        return {
            "source": self.entry.data.get(CONF_SOURCE, "simulator"),
            "coordinator_status": data.get("status", "not_ready"),
            "diagnostic": data.get("diagnostic"),
            "data_quality": data.get("data_quality", 0.0),
            "sample_count": sum(s.sample_count for s in data.get("links", {}).values()),
            "link_room_mapping": data.get("link_rooms", {}),
            "feed_configured": bool(self._diagnostics_url()),
            "signal_values_included": False,
        }
