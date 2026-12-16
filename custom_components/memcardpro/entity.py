"""Shared entity helpers for MemCard Pro."""

from typing import Any

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER
from .coordinator import MemCardProCoordinator, MemCardProData


def device_model(data: MemCardProData) -> str:
    """Return the most specific product model supported by the payload."""
    version = str(data.firmware.data.get("version", ""))
    mode = str(
        data.current_state.data.get(
            "currentMode", data.current_state.data.get("mode", "")
        )
    ).upper()
    if version.startswith("1."):
        return "MemCard PRO2"
    if mode in {"GC", "GAMECUBE", "WII"}:
        return "MemCard PRO GC"
    return "MemCard PRO"


def device_info(entry_id: str, data: MemCardProData) -> DeviceInfo:
    """Return common MemCard Pro device metadata."""
    return DeviceInfo(
        identifiers={(DOMAIN, entry_id)},
        manufacturer=MANUFACTURER,
        model=device_model(data),
        name="MemCard Pro",
        sw_version=str(data.firmware.data.get("version", "")) or None,
    )


class MemCardProCoordinatorEntity(CoordinatorEntity[MemCardProCoordinator]):
    """Base coordinator-backed MemCard Pro entity."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: MemCardProCoordinator,
        entry_id: str,
        data: MemCardProData,
        key: str,
        translation_key: str,
    ) -> None:
        """Initialize an entity."""
        super().__init__(coordinator)
        self._data = data
        self._key = key
        self._attr_unique_id = f"{entry_id}-{key}"
        self._attr_translation_key = translation_key
        self._attr_device_info = device_info(entry_id, data)

    @property
    def native_value(self) -> Any:
        """Return an endpoint value for simple sensor entities."""
        return self.coordinator.data.get(self._key)


class MemCardProWriteEntity(MemCardProCoordinatorEntity):
    """Base write coordinator entity."""

    async def _async_refresh_setting(self, key: str, value: Any) -> None:
        """Update one setting and immediately refresh the settings endpoint."""
        result = await self._data.api.async_update_setting(
            self._data.settings.data, key, value
        )
        self._data.settings.async_set_updated_data(result)

    async def _async_refresh_channel(self, channel: int) -> None:
        """Update a channel and immediately refresh current state."""
        await self._data.api.async_set_channel(channel)
        state = await self._data.api.async_get_current_state()
        self._data.current_state.async_set_updated_data(state)
