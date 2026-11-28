"""ThreadSense numeric entities."""
from __future__ import annotations

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([ThreadSenseQualitySensor(coordinator, entry), ThreadSenseScoreSensor(coordinator, entry)])


class ThreadSenseBase(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, entry, key, name):
        super().__init__(coordinator)
        self._key = key
        self._attr_name = name
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)}, name=entry.title,
                                            manufacturer="ThreadSense", model="RF shadow sensing (heuristic)")


class ThreadSenseQualitySensor(ThreadSenseBase):
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry, "data_quality", "Data quality")

    @property
    def native_value(self):
        return round(self.coordinator.data.get("data_quality", 0.0) * 100, 1)

    @property
    def extra_state_attributes(self):
        return {"source": self.coordinator.data.get("source"), "status": self.coordinator.data.get("status"),
                "diagnostic": self.coordinator.data.get("diagnostic")}


class ThreadSenseScoreSensor(ThreadSenseBase):
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry, "experimental_score", "Experimental RF change score")

    @property
    def native_value(self):
        room = self.coordinator.data.get("rooms", {}).get("demo_room")
        if self.coordinator.data.get("simulated") or not room or room.probability is None:
            return None
        return round(room.probability * 100, 1)

    @property
    def extra_state_attributes(self):
        room = self.coordinator.data.get("rooms", {}).get("demo_room")
        return {"room": "demo_room", "label": room.label if room else "unknown",
                "confidence": room.confidence if room else "unavailable",
                "basis": "unvalidated heuristic", "source_status": self.coordinator.data.get("status")}
