"""Data coordinators for MemCard Pro."""

from collections.abc import Awaitable, Callable
from datetime import timedelta
import logging
from typing import Any

from aiohttp import ClientError

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import MemCardProApi, MemCardProError
from .const import (
    CURRENT_STATE_INTERVAL,
    FIRMWARE_INTERVAL,
    RELEASE_INTERVAL,
    RELEASE_URLS,
    SETTINGS_INTERVAL,
)
from .helpers import release_channel

_LOGGER = logging.getLogger(__name__)

type JsonObject = dict[str, Any]


class MemCardProCoordinator(DataUpdateCoordinator[JsonObject]):
    """Coordinate one MemCard Pro API endpoint."""

    def __init__(
        self,
        hass: HomeAssistant,
        name: str,
        update_method: Callable[[], Awaitable[JsonObject]],
        update_interval: timedelta,
    ) -> None:
        """Initialize a coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=name,
            update_interval=update_interval,
            update_method=self._async_update,
        )
        self._endpoint_update = update_method

    async def _async_update(self) -> JsonObject:
        """Fetch and normalize an endpoint payload."""
        try:
            return await self._endpoint_update()
        except MemCardProError as err:
            raise UpdateFailed(str(err)) from err


class ReleaseCoordinator(DataUpdateCoordinator[JsonObject]):
    """Check the matching firmware release channel."""

    def __init__(
        self,
        hass: HomeAssistant,
        firmware: MemCardProCoordinator,
        current_state: MemCardProCoordinator,
    ) -> None:
        """Initialize the release coordinator."""
        self._firmware = firmware
        self._current_state = current_state
        super().__init__(
            hass,
            _LOGGER,
            name="MemCard Pro firmware releases",
            update_interval=RELEASE_INTERVAL,
            update_method=self._async_update,
        )

    async def _async_update(self) -> JsonObject:
        """Fetch the latest firmware details for this device model."""
        version = self._firmware.data.get("version")
        current_mode = self._current_state.data.get(
            "currentMode", self._current_state.data.get("mode", "")
        )
        channel = release_channel(str(version), str(current_mode))
        if channel is None:
            return {}

        session = async_get_clientsession(self.hass)
        try:
            async with session.get(RELEASE_URLS[channel], timeout=5) as response:
                response.raise_for_status()
                data = await response.json()
        except (ClientError, TimeoutError, ValueError) as err:
            raise UpdateFailed(f"Unable to check MemCard Pro firmware: {err}") from err

        if not isinstance(data, dict):
            raise UpdateFailed("Firmware release service returned invalid data")
        return data


class MemCardProData:
    """Runtime data for a configured MemCard Pro."""

    def __init__(
        self, hass: HomeAssistant, host: str, api: MemCardProApi | None = None
    ) -> None:
        """Initialize coordinators."""
        self.api = api or MemCardProApi(host, async_get_clientsession(hass))
        self.current_state = MemCardProCoordinator(
            hass,
            "MemCard Pro current state",
            self.api.async_get_current_state,
            CURRENT_STATE_INTERVAL,
        )
        self.settings = MemCardProCoordinator(
            hass,
            "MemCard Pro settings",
            self.api.async_get_settings,
            SETTINGS_INTERVAL,
        )
        self.firmware = MemCardProCoordinator(
            hass,
            "MemCard Pro firmware",
            self.api.async_get_firmware,
            FIRMWARE_INTERVAL,
        )
        self.release = ReleaseCoordinator(hass, self.firmware, self.current_state)
