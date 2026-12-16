"""Switch entities for MemCard Pro."""

from homeassistant.components.switch import SwitchEntity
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
    """Set up MemCard Pro switches."""
    data = entry.runtime_data
    entities: list[Entity] = []
    if "loadLastCard" in data.settings.data:
        entities.append(
            MemCardProSettingSwitch(
                data, entry.entry_id, "loadLastCard", "load_last_card"
            )
        )
    if "flipScreen" in data.settings.data:
        entities.append(
            MemCardProSettingSwitch(
                data, entry.entry_id, "flipScreen", "flip_oled_display"
            )
        )
    async_add_entities(entities)


class MemCardProSettingSwitch(MemCardProWriteEntity, SwitchEntity):
    """Control a boolean setting."""

    def __init__(
        self, data: MemCardProData, entry_id: str, key: str, translation_key: str
    ) -> None:
        """Initialize a switch."""
        super().__init__(data.settings, entry_id, data, key, translation_key)
        if key == "flipScreen":
            self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def is_on(self) -> bool | None:
        """Return the current setting."""
        value = self.coordinator.data.get(self._key)
        return bool(value) if value is not None else None

    async def async_turn_on(self, **kwargs) -> None:
        """Enable the setting."""
        await self._async_refresh_setting(self._key, True)

    async def async_turn_off(self, **kwargs) -> None:
        """Disable the setting."""
        await self._async_refresh_setting(self._key, False)
