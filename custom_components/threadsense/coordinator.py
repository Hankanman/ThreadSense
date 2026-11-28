"""HA coordinator that turns normalized samples into link and room states."""
from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .collectors.otbr import OTBRDiagnosticCollector
from .const import CONF_LINK_ROOMS, CONF_SIMULATOR_SCENARIO, CONF_SOURCE, DEFAULT_SCAN_INTERVAL, DOMAIN
from .core.algorithm import LinkProcessor, aggregate_links
from .core.rooms import parse_link_room_map
from .core.simulator import generate_scenario

_LOGGER = logging.getLogger(__name__)

# Links without an explicit room mapping land here so their evidence stays
# visible instead of being silently dropped or merged into a named room.
UNASSIGNED_ROOM = "unassigned"


class ThreadSenseCoordinator(DataUpdateCoordinator):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(hass, _LOGGER, name=DOMAIN, update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL), config_entry=entry)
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

    def _configured_link_rooms(self) -> dict[str, str]:
        text = self.entry.options.get(CONF_LINK_ROOMS) or self.entry.data.get(CONF_LINK_ROOMS)
        return parse_link_room_map(text)

    def _effective_link_rooms(self) -> dict[str, str]:
        """Configured mapping plus a fallback room for every observed link."""
        rooms = dict(self.link_rooms)
        fallback = UNASSIGNED_ROOM if self.link_rooms else "demo_room"
        for link_id in self.links:
            rooms.setdefault(link_id, fallback)
        return rooms

    async def _async_update_data(self):
        # Options may change the room mapping; re-read so reload-free edits apply.
        self.link_rooms = self._configured_link_rooms()
        source = self.entry.data.get(CONF_SOURCE, "simulator")
        if source == "simulator":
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
            rooms = aggregate_links(self.links.values(), link_rooms)
            return {"source": "simulator", "status": "simulated", "sample": sample,
                    "links": dict(self.links), "rooms": rooms, "link_rooms": link_rooms,
                    "data_quality": 0.0, "diagnostic": "Synthetic data only; not a real RF motion detector",
                    "simulated": True}
        status = await self.collector.async_status()
        return {"source": "otbr_diagnostic", "status": "source_unavailable", "sample": None,
                "links": {}, "rooms": {}, "link_rooms": {}, "data_quality": 0.0,
                "diagnostic": status.message, "collector_available": status.available, "simulated": False}

    async def async_get_config_entry_diagnostics(self):
        return {
            "source": self.entry.data.get(CONF_SOURCE, "simulator"),
            "coordinator_status": self.data.get("status") if self.data else "not_ready",
            "diagnostic": self.data.get("diagnostic") if self.data else None,
            "data_quality": self.data.get("data_quality") if self.data else 0.0,
            "sample_count": sum(s.sample_count for s in self.data.get("links", {}).values()) if self.data else 0,
            "link_room_mapping": self.data.get("link_rooms", {}),
            "signal_values_included": False,
        }
