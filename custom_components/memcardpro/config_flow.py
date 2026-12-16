"""Config flow for MemCard Pro."""

import ipaddress
from typing import Any

from aiohttp import ClientError
import probatio

from homeassistant.config_entries import ConfigFlow
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import MemCardProApi, MemCardProError
from .const import DEFAULT_NAME, DOMAIN


class MemCardProConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a MemCard Pro config flow."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        """Prompt for and validate a device IP address."""
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            try:
                ipaddress.ip_address(host)
            except ValueError:
                errors["base"] = "invalid_host"
            else:
                try:
                    await _async_validate_host(self.hass, host)
                except MemCardProError, ClientError:
                    errors["base"] = "cannot_connect"
                else:
                    await self.async_set_unique_id(host)
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(
                        title=f"{DEFAULT_NAME} ({host})",
                        data={CONF_HOST: host},
                    )

        return self.async_show_form(
            step_id="user",
            data_schema=probatio.Schema({probatio.Required(CONF_HOST): str}),
            errors=errors,
            description_placeholders={
                "example": "192.168.1.50",
            },
        )


async def _async_validate_host(hass: HomeAssistant, host: str) -> None:
    """Verify that a host exposes the MemCard Pro API."""
    api = MemCardProApi(host, async_get_clientsession(hass))
    await api.async_get_firmware()
