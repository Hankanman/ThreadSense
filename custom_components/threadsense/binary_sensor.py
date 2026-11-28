"""ThreadSense occupancy classification entity."""
from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities) -> None:
    async_add_entities([ThreadSenseOccupancyBinary(hass.data[DOMAIN][entry.entry_id], entry)])


class ThreadSenseOccupancyBinary(CoordinatorEntity, BinarySensorEntity):
    _attr_has_entity_name = True
    _attr_name = "Experimental RF motion"
    _attr_device_class = BinarySensorDeviceClass.MOTION

    def __init__(self, coordinator, entry):
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_occupancy"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)}, name=entry.title,
                                            manufacturer="ThreadSense", model="Heuristic RF shadow sensing")

    @property
    def is_on(self):
        room = self.coordinator.data.get("rooms", {}).get("demo_room")
        if self.coordinator.data.get("simulated") or self.coordinator.data.get("status") != "measured":
            return None
        return room.label == "occupied" if room else None

    @property
    def extra_state_attributes(self):
        room = self.coordinator.data.get("rooms", {}).get("demo_room")
        return {"confidence": room.confidence if room else "unavailable",
                "data_quality": room.data_quality if room else 0.0}
