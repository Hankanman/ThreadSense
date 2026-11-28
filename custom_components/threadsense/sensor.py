"""ThreadSense numeric entities."""
from __future__ import annotations

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .core.rooms import entity_rooms


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    entities = [ThreadSenseQualitySensor(coordinator, entry)]
    entities += [ThreadSenseRoomScoreSensor(coordinator, entry, room)
                 for room in entity_rooms(entry)]
    async_add_entities(entities)


class ThreadSenseBase(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, entry, key, name):
        super().__init__(coordinator)
        self._key = key
        self._attr_name = name
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)}, name=entry.title,
                                            manufacturer="ThreadSense", model="RF shadow sensing (heuristic)")

    @property
    def _data(self):
        return self.coordinator.data or {}


class ThreadSenseQualitySensor(ThreadSenseBase):
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry, "data_quality", "Data quality")

    @property
    def native_value(self):
        return round(self._data.get("data_quality", 0.0) * 100, 1)

    @property
    def extra_state_attributes(self):
        return {"source": self._data.get("source"), "status": self._data.get("status"),
                "diagnostic": self._data.get("diagnostic"), "simulated": self._data.get("simulated", False)}


class ThreadSenseRoomScoreSensor(ThreadSenseBase):
    """Per-room experimental RF change score. Area-level only, never identity."""

    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator, entry, room_id: str):
        super().__init__(coordinator, entry, f"room_{room_id}_score", f"{room_id} score")
        self._room_id = room_id

    @property
    def native_value(self):
        room = self._data.get("rooms", {}).get(self._room_id)
        if not room or room.probability is None:
            return None
        return round(room.probability * 100, 1)

    @property
    def extra_state_attributes(self):
        room = self._data.get("rooms", {}).get(self._room_id)
        return {"room": self._room_id,
                "label": room.label if room else "unknown",
                "confidence": room.confidence if room else "unavailable",
                "link_count": room.link_count if room else 0,
                "basis": "unvalidated heuristic", "simulated": self._data.get("simulated", False),
                "source_status": self._data.get("status")}
