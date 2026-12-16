"""The MemCard Pro integration."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import DOMAIN as DOMAIN
from .coordinator import MemCardProData

PLATFORMS = (
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.UPDATE,
)

MemCardProConfigEntry = ConfigEntry[MemCardProData]


async def async_setup_entry(hass: HomeAssistant, entry: MemCardProConfigEntry) -> bool:
    """Set up MemCard Pro from a config entry."""
    data = MemCardProData(hass, entry.data["host"])
    entry.runtime_data = data

    await data.current_state.async_config_entry_first_refresh()
    await data.settings.async_config_entry_first_refresh()
    await data.firmware.async_config_entry_first_refresh()
    await data.release.async_refresh()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: MemCardProConfigEntry) -> bool:
    """Unload a MemCard Pro config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
