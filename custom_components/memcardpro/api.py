"""aiohttp client for the MemCard Pro WebUI."""

import asyncio
from collections.abc import Callable, Mapping
from json import JSONDecodeError
from typing import Any

from aiohttp import ClientError, ClientSession, ClientTimeout, ContentTypeError

from .const import (
    CHANNEL_ENDPOINT,
    CURRENT_STATE_ENDPOINT,
    MAX_TIMEOUTS,
    REQUEST_TIMEOUT,
    SETTINGS_ENDPOINT,
    VERSION_ENDPOINT,
)

type JsonObject = dict[str, Any]
type ConnectivityCallback = Callable[[bool], None]


class MemCardProError(Exception):
    """Base exception for MemCard Pro communication failures."""


class MemCardProTimeoutError(MemCardProError):
    """Raised when a MemCard Pro request times out."""


class MemCardProApi:
    """Communicate with a MemCard Pro using its local WebUI."""

    def __init__(self, host: str, session: ClientSession) -> None:
        """Initialize the API client."""
        url_host = f"[{host}]" if ":" in host else host
        self._base_url = f"http://{url_host}"
        self._session = session
        self._request_lock = asyncio.Lock()
        self._timeout_count = 0
        self._connected = False
        self._connectivity_callbacks: set[ConnectivityCallback] = set()

    @property
    def connected(self) -> bool:
        """Return the most recently reported connection state."""
        return self._connected

    def add_connectivity_callback(
        self, callback: ConnectivityCallback
    ) -> Callable[[], None]:
        """Register a connectivity listener and return its remover."""
        self._connectivity_callbacks.add(callback)

        def remove_callback() -> None:
            self._connectivity_callbacks.discard(callback)

        return remove_callback

    def _set_connected(self, connected: bool) -> None:
        """Publish a connectivity state change."""
        if connected == self._connected:
            return
        self._connected = connected
        for callback in tuple(self._connectivity_callbacks):
            callback(connected)

    async def async_request_json(
        self,
        method: str,
        endpoint: str,
        payload: Mapping[str, Any] | None = None,
    ) -> JsonObject:
        """Send a JSON request, sharing a timeout budget between endpoints."""
        async with self._request_lock:
            if self._timeout_count >= MAX_TIMEOUTS:
                self._timeout_count = 0

            try:
                async with self._session.request(
                    method,
                    f"{self._base_url}{endpoint}",
                    json=payload,
                    timeout=ClientTimeout(total=REQUEST_TIMEOUT),
                ) as response:
                    response.raise_for_status()
                    try:
                        data: Any = await response.json()
                    except ContentTypeError, JSONDecodeError:
                        if method == "POST":
                            data = {}
                        else:
                            raise
            except TimeoutError as err:
                self._timeout_count += 1
                if self._timeout_count >= MAX_TIMEOUTS:
                    self._set_connected(False)
                    raise MemCardProTimeoutError(
                        f"MemCard Pro timed out {MAX_TIMEOUTS} times"
                    ) from err
                raise MemCardProTimeoutError(
                    f"MemCard Pro request timed out "
                    f"({self._timeout_count}/{MAX_TIMEOUTS})"
                ) from err
            except (ClientError, JSONDecodeError) as err:
                self._set_connected(False)
                raise MemCardProError(
                    f"Unable to communicate with MemCard Pro: {err}"
                ) from err

            if not isinstance(data, dict):
                self._set_connected(False)
                raise MemCardProError(
                    f"MemCard Pro returned a non-object response from {endpoint}"
                )

            self._timeout_count = 0
            self._set_connected(True)
            return data

    async def async_get_current_state(self) -> JsonObject:
        """Return current device state."""
        return await self.async_request_json("GET", CURRENT_STATE_ENDPOINT)

    async def async_get_settings(self) -> JsonObject:
        """Return current device settings."""
        return await self.async_request_json("GET", SETTINGS_ENDPOINT)

    async def async_get_firmware(self) -> JsonObject:
        """Return current device firmware."""
        return await self.async_request_json("GET", VERSION_ENDPOINT)

    async def async_set_channel(self, channel: int) -> None:
        """Set the active memory-card channel."""
        if not 1 <= channel <= 8:
            raise ValueError("Channel must be between 1 and 8")
        await self.async_request_json("POST", CHANNEL_ENDPOINT, {"channel": channel})

    async def async_update_setting(
        self, settings: JsonObject, key: str, value: Any
    ) -> JsonObject:
        """Post a complete settings payload with one value changed."""
        updated_settings = {**settings, key: value}
        await self.async_request_json("POST", SETTINGS_ENDPOINT, updated_settings)
        return await self.async_get_settings()
