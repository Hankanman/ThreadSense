"""Per-room baseline control buttons (capture known-empty window / reset model)."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .core.rooms import entity_rooms


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    entities = []
    for room in entity_rooms(entry):
        if room == "unassigned":
            continue
        entities.append(ThreadSenseBaselineButton(coordinator, entry, room, "capture"))
        entities.append(ThreadSenseBaselineButton(coordinator, entry, room, "reset"))
    async_add_entities(entities)


class ThreadSenseBaselineButton(CoordinatorEntity, ButtonEntity):
    """Explicit commissioning control: never automatic, always user-declared."""

    _attr_has_entity_name = True

    def __init__(self, coordinator, entry, room_id: str, kind: str):
        super().__init__(coordinator)
        self._room_id = room_id
        self._kind = kind
        suffix = "capture_baseline" if kind == "capture" else "reset_model"
        label = "Capture baseline" if kind == "capture" else "Reset model"
        self._attr_name = f"{room_id} {label}"
        self._attr_unique_id = f"{entry.entry_id}_room_{room_id}_{suffix}"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)}, name=entry.title,
                                            manufacturer="ThreadSense", model="RF shadow sensing (heuristic)")

    async def async_press(self) -> None:
        if self._kind == "capture":
            self.coordinator.request_baseline_capture(self._room_id)
        else:
            self.coordinator.reset_room_model(self._room_id)

    @property
    def extra_state_attributes(self):
        model = self.coordinator.room_models.get(self._room_id)
        return {"room": self._room_id,
                "model_state": model.state if model else "learning",
                "model_version": "room-presence-v1",
                "basis": "unvalidated heuristic",
                "simulated": (self.coordinator.data or {}).get("simulated", False)}
