"""Redacted diagnostics for ThreadSense."""
from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
TO_REDACT = {"host", "token", "password", "credentials"}


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: ConfigEntry):
    coordinator = hass.data["threadsense"][entry.entry_id]
    payload = await coordinator.async_get_config_entry_diagnostics()
    return async_redact_data(payload, TO_REDACT)
