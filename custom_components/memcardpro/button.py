"""Channel buttons for MemCard Pro."""

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import MemCardProData
from .entity import MemCardProWriteEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry[MemCardProData],
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up channel cycling buttons."""
    if "currentChannel" not in entry.runtime_data.current_state.data:
        return
    async_add_entities(
        (
            MemCardProChannelButton(entry.runtime_data, entry.entry_id, 1),
            MemCardProChannelButton(entry.runtime_data, entry.entry_id, -1),
        )
    )


class MemCardProChannelButton(MemCardProWriteEntity, ButtonEntity):
    """Increment or decrement the current channel."""

    def __init__(self, data: MemCardProData, entry_id: str, direction: int) -> None:
        """Initialize a channel button."""
        key = "next_channel" if direction > 0 else "previous_channel"
        super().__init__(data.current_state, entry_id, data, key, key)
        self._direction = direction

    async def async_press(self) -> None:
        """Move to the next channel, rejecting boundary values."""
        current = self.coordinator.data.get("currentChannel")
        if not isinstance(current, int):
            raise HomeAssistantError("Current channel is unavailable")
        target = current + self._direction
        if not 1 <= target <= 8:
            raise HomeAssistantError(
                f"Channel {target} is out of bounds; permissible values are 1-8"
            )
        await self._async_refresh_channel(target)
