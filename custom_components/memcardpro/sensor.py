"""Sensors for MemCard Pro."""

from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory, UnitOfInformation, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import MemCardProData
from .entity import MemCardProCoordinatorEntity
from .helpers import capacity_kilobytes


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry[MemCardProData],
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up MemCard Pro sensors."""
    data = entry.runtime_data
    entities: list[Entity] = []

    for key, translation_key in (
        ("gameName", "active_game_name"),
        ("gameID", "active_game_id"),
    ):
        if key in data.current_state.data:
            entities.append(
                MemCardProStringSensor(
                    data.current_state, entry.entry_id, data, key, translation_key
                )
            )

    if "cardName" in data.current_state.data:
        entities.append(MemCardProCardNameSensor(data, entry.entry_id))

    if "rssi" in data.settings.data:
        entities.append(MemCardProRssiSensor(data, entry.entry_id))
    if "chipTempC" in data.settings.data:
        entities.append(MemCardProTemperatureSensor(data, entry.entry_id))
    for key, translation_key in (
        ("sdTotal", "sd_card_total"),
        ("sdFree", "sd_card_available"),
    ):
        if key in data.current_state.data:
            entities.append(
                MemCardProDataSizeSensor(data, entry.entry_id, key, translation_key)
            )
    if "bootCardId" in data.settings.data:
        entities.append(
            MemCardProDiagnosticStringSensor(
                data.settings, entry.entry_id, data, "bootCardId", "startup_card"
            )
        )
    if "version" in data.firmware.data:
        entities.append(
            MemCardProFirmwareSensor(
                data.firmware, entry.entry_id, data, "version", "firmware"
            )
        )
    entities.append(MemCardProRawStateSensor(data, entry.entry_id))
    async_add_entities(entities)


class MemCardProStringSensor(MemCardProCoordinatorEntity, SensorEntity):
    """Represent a string current-state value."""

    @property
    def native_value(self) -> str | None:
        """Return a non-empty string, preserving the meaningful None state."""
        value = self.coordinator.data.get(self._key)
        if value is None:
            return None
        return str(value) or "None"


class MemCardProCardNameSensor(MemCardProStringSensor):
    """Represent the active memory card."""

    def __init__(self, data: MemCardProData, entry_id: str) -> None:
        """Initialize the card name sensor."""
        super().__init__(data.current_state, entry_id, data, "cardName", "card_name")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return normalized card capacity."""
        raw_size = self.coordinator.data.get(
            "currentSize", self.coordinator.data.get("cardSize")
        )
        mode = str(
            self.coordinator.data.get(
                "currentMode", self.coordinator.data.get("mode", "")
            )
        )
        capacity = capacity_kilobytes(raw_size, mode)
        if capacity is None:
            return {}
        return {"card_capacity_kb": capacity}


class MemCardProRssiSensor(MemCardProCoordinatorEntity, SensorEntity):
    """Represent Wi-Fi signal strength."""

    _attr_device_class = SensorDeviceClass.SIGNAL_STRENGTH
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_entity_registry_enabled_default = False
    _attr_native_unit_of_measurement = "dBm"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, data: MemCardProData, entry_id: str) -> None:
        """Initialize RSSI."""
        super().__init__(data.settings, entry_id, data, "rssi", "rssi")


class MemCardProTemperatureSensor(MemCardProCoordinatorEntity, SensorEntity):
    """Represent the controller temperature."""

    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_entity_registry_enabled_default = False
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, data: MemCardProData, entry_id: str) -> None:
        """Initialize temperature."""
        super().__init__(data.settings, entry_id, data, "chipTempC", "temperature")

    @property
    def native_value(self) -> float | None:
        """Round before recording to prevent excess precision."""
        value = self.coordinator.data.get(self._key)
        return round(float(value), 1) if isinstance(value, (int, float)) else None


class MemCardProDataSizeSensor(MemCardProCoordinatorEntity, SensorEntity):
    """Represent SD card capacity or free space."""

    _attr_device_class = SensorDeviceClass.DATA_SIZE
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_entity_registry_enabled_default = False
    _attr_native_unit_of_measurement = UnitOfInformation.KILOBYTES

    def __init__(
        self, data: MemCardProData, entry_id: str, key: str, translation_key: str
    ) -> None:
        """Initialize an SD card data sensor."""
        super().__init__(data.current_state, entry_id, data, key, translation_key)
        if key == "sdFree":
            self._attr_state_class = SensorStateClass.MEASUREMENT


class MemCardProDiagnosticStringSensor(MemCardProCoordinatorEntity, SensorEntity):
    """Represent a diagnostic string."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC


class MemCardProFirmwareSensor(MemCardProDiagnosticStringSensor):
    """Represent installed firmware."""

    if hasattr(SensorDeviceClass, "FIRMWARE"):
        _attr_device_class = SensorDeviceClass.FIRMWARE


class MemCardProRawStateSensor(MemCardProCoordinatorEntity, SensorEntity):
    """Expose the raw current-state payload for diagnostics."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_entity_registry_enabled_default = False

    def __init__(self, data: MemCardProData, entry_id: str) -> None:
        """Initialize the raw payload sensor."""
        super().__init__(
            data.current_state,
            entry_id,
            data,
            "rawPayload",
            "raw_current_state",
        )

    @property
    def native_value(self) -> str:
        """Indicate that a diagnostic payload was received."""
        return "available"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the complete current-state response."""
        return {"raw_payload": self.coordinator.data}
