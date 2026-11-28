"""HA coordinator that turns normalized samples into link and room states."""
from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from collectors.simulator import generate_scenario
from processing.algorithm import LinkProcessor, aggregate_links
from .collectors.otbr import OTBRDiagnosticCollector
from .const import CONF_SIMULATOR_SCENARIO, CONF_SOURCE, DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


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

    async def _async_update_data(self):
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
            link = self.processor.add(sample)
            room = aggregate_links([link], {link.link_id: "demo_room"}).get("demo_room")
            return {"source": "simulator", "status": "simulated", "sample": sample,
                    "links": {link.link_id: link}, "rooms": {"demo_room": room},
                    "data_quality": 0.0, "diagnostic": "Synthetic data only; not a real RF motion detector",
                    "simulated": True}
        status = await self.collector.async_status()
        return {"source": "otbr_diagnostic", "status": "source_unavailable", "sample": None,
                "links": {}, "rooms": {}, "data_quality": 0.0,
                "diagnostic": status.message, "collector_available": status.available, "simulated": False}

    async def async_get_config_entry_diagnostics(self):
        return {
            "source": self.entry.data.get(CONF_SOURCE, "simulator"),
            "coordinator_status": self.data.get("status") if self.data else "not_ready",
            "diagnostic": self.data.get("diagnostic") if self.data else None,
            "data_quality": self.data.get("data_quality") if self.data else 0.0,
            "sample_count": sum(s.sample_count for s in self.data.get("links", {}).values()) if self.data else 0,
            "signal_values_included": False,
        }
