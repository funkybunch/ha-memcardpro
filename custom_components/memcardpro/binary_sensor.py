"""Binary sensors for MemCard Pro."""

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import MemCardProData
from .entity import MemCardProCoordinatorEntity, device_info


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry[MemCardProData],
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up MemCard Pro binary sensors."""
    data = entry.runtime_data
    entities: list[Entity] = [MemCardProStatus(entry.entry_id, data)]

    for key, translation_key in (
        ("isFTPEnabled", "ftp_enabled"),
        ("cloudAutoSync", "auto_cloud_backup"),
    ):
        if key in data.settings.data:
            entities.append(
                MemCardProSettingsBinarySensor(
                    data, entry.entry_id, key, translation_key
                )
            )

    if "sdMounted" in data.current_state.data:
        entities.append(
            MemCardProCurrentBinarySensor(
                data, entry.entry_id, "sdMounted", "sd_card_mounted"
            )
        )

    async_add_entities(entities)


class MemCardProStatus(BinarySensorEntity):
    """Represent whether the device connection is healthy."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_has_entity_name = True
    _attr_translation_key = "status"

    def __init__(self, entry_id: str, data: MemCardProData) -> None:
        """Initialize status."""
        self._data = data
        self._attr_unique_id = f"{entry_id}-status"
        self._attr_device_info = device_info(entry_id, data)

    @property
    def is_on(self) -> bool:
        """Return true when an API call has succeeded."""
        return self._data.api.connected

    async def async_added_to_hass(self) -> None:
        """Listen for connectivity changes."""
        await super().async_added_to_hass()
        self.async_on_remove(
            self._data.api.add_connectivity_callback(self._handle_connectivity_change)
        )

    @callback
    def _handle_connectivity_change(self, connected: bool) -> None:
        """Write a connectivity update."""
        self.async_write_ha_state()


class MemCardProSettingsBinarySensor(MemCardProCoordinatorEntity, BinarySensorEntity):
    """Represent a boolean settings value."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(
        self, data: MemCardProData, entry_id: str, key: str, translation_key: str
    ) -> None:
        """Initialize a settings binary sensor."""
        super().__init__(data.settings, entry_id, data, key, translation_key)

    @property
    def is_on(self) -> bool | None:
        """Return the setting state."""
        value = self.coordinator.data.get(self._key)
        return bool(value) if value is not None else None


class MemCardProCurrentBinarySensor(MemCardProCoordinatorEntity, BinarySensorEntity):
    """Represent a boolean current-state value."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(
        self, data: MemCardProData, entry_id: str, key: str, translation_key: str
    ) -> None:
        """Initialize a current-state binary sensor."""
        super().__init__(data.current_state, entry_id, data, key, translation_key)

    @property
    def is_on(self) -> bool | None:
        """Return the state value."""
        value = self.coordinator.data.get(self._key)
        return bool(value) if value is not None else None
