"""Number entities for MemCard Pro."""

from homeassistant.components.number import NumberEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import MemCardProData
from .entity import MemCardProWriteEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry[MemCardProData],
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up MemCard Pro number entities."""
    data = entry.runtime_data
    entities: list[Entity] = []
    if "currentChannel" in data.current_state.data:
        entities.append(MemCardProChannel(data, entry.entry_id))
    if "brightness" in data.settings.data:
        entities.append(MemCardProBrightness(data, entry.entry_id))
    async_add_entities(entities)


class MemCardProChannel(MemCardProWriteEntity, NumberEntity):
    """Select the current channel."""

    _attr_native_min_value = 1
    _attr_native_max_value = 8
    _attr_native_step = 1

    def __init__(self, data: MemCardProData, entry_id: str) -> None:
        """Initialize the channel control."""
        super().__init__(
            data.current_state, entry_id, data, "currentChannel", "channel"
        )

    async def async_set_native_value(self, value: float) -> None:
        """Set and immediately refresh the channel."""
        await self._async_refresh_channel(int(value))


class MemCardProBrightness(MemCardProWriteEntity, NumberEntity):
    """Control display brightness."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_native_min_value = 1
    _attr_native_max_value = 10
    _attr_native_step = 1

    def __init__(self, data: MemCardProData, entry_id: str) -> None:
        """Initialize brightness control."""
        super().__init__(data.settings, entry_id, data, "brightness", "brightness")

    async def async_set_native_value(self, value: float) -> None:
        """Set and immediately refresh brightness."""
        await self._async_refresh_setting("brightness", int(value))
