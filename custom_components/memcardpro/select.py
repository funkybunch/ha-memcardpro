"""Select entities for MemCard Pro."""

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import MemCardProData
from .entity import MemCardProWriteEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry[MemCardProData],
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up display saver mode."""
    if "saverMode" not in entry.runtime_data.settings.data:
        return
    async_add_entities((MemCardProSaverMode(entry.runtime_data, entry.entry_id),))


class MemCardProSaverMode(MemCardProWriteEntity, SelectEntity):
    """Control the OLED display saver mode."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_options = ["dim", "turnOff"]

    def __init__(self, data: MemCardProData, entry_id: str) -> None:
        """Initialize the select."""
        super().__init__(
            data.settings, entry_id, data, "saverMode", "display_saver_mode"
        )

    @property
    def current_option(self) -> str | None:
        """Return the current saver mode."""
        value = self.coordinator.data.get(self._key)
        return str(value) if value in self.options else None

    async def async_select_option(self, option: str) -> None:
        """Set and immediately refresh the saver mode."""
        await self._async_refresh_setting("saverMode", option)
