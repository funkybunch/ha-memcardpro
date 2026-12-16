"""Firmware update entity for MemCard Pro."""

from typing import Any

from homeassistant.components.update import UpdateEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import MemCardProData, ReleaseCoordinator
from .entity import device_info


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry[MemCardProData],
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the non-installable firmware update entity."""
    data = entry.runtime_data
    if not data.firmware.data.get("version"):
        return
    async_add_entities((MemCardProFirmwareUpdate(data, entry.entry_id),))


class MemCardProFirmwareUpdate(CoordinatorEntity[ReleaseCoordinator], UpdateEntity):
    """Report when newer MemCard Pro firmware is available."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_has_entity_name = True
    _attr_translation_key = "firmware_update"

    def __init__(self, data: MemCardProData, entry_id: str) -> None:
        """Initialize the update entity."""
        super().__init__(data.release)
        self._data = data
        self._attr_unique_id = f"{entry_id}-firmware-update"
        self._attr_device_info = device_info(entry_id, data)

    @property
    def installed_version(self) -> str | None:
        """Return installed firmware."""
        value = self._data.firmware.data.get("version")
        return str(value) if value is not None else None

    @property
    def latest_version(self) -> str | None:
        """Return the latest release version."""
        artifact = self._latest_artifact()
        value = artifact.get("versionName2") if artifact else None
        return str(value) if value is not None else None

    @property
    def release_summary(self) -> str | None:
        """Return release notes supplied by the release service."""
        artifact = self._latest_artifact()
        return artifact.get("releaseNotes") if artifact else None

    @property
    def update_percentage(self) -> None:
        """Return no progress because installation is not supported."""
        return None

    def _latest_artifact(self) -> dict[str, Any] | None:
        """Safely extract the newest release artifact."""
        artifacts = (self.coordinator.data or {}).get("artifacts")
        if not isinstance(artifacts, list) or not artifacts:
            return None
        wrapper = artifacts[0]
        if not isinstance(wrapper, dict):
            return None
        artifact = wrapper.get("artifacts")
        return artifact if isinstance(artifact, dict) else None
